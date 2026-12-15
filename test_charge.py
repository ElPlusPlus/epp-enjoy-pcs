"""Charge the battery at 5 kW for 30 seconds, then set the PCS back to 0 kW.

What epp does for CHARGE, per the protocol (5.2.2): power on (0x0291 = 1, the PCS starts
after ~10 s), then write a negative active power setpoint (0x500E, < 0 charge; 0x0D57 before protocol V1.6).

Whether the PCS is ready is checked with three registers, printed every second while it
starts:
  0x0291  power on/off command, read back (1 = on)
  0x605C  grid/off-grid state (only filled by newer PCS software)
  0x6057  working condition: all zeros stop, bits 0+1 starting, 0+2 standby,
          0+3 or 0+8 running, bit 6 fault
The PCS is ready for a setpoint once it is in standby or running (0x605C STANDBY or later,
or 0x6057 bits 0+2 / 0+3 / 0+8). On site it took ~31 s to start and ~36 s to reach standby,
so the script waits up to 120 s. A setpoint written while it is still starting is lost.

While charging it prints the AC and DC power, battery current and BMS values every few
seconds, and at the end how far the energy counters and the BMS energy left moved.

EMS heartbeat: from connecting until the end, the script writes an incrementing value (0-255)
to 0x508E every second (protocol V1.9: with no heartbeat within the 0x1648 timeout the PCS
raises an alert). It sends heartbeats for HEARTBEAT_WARMUP_S before writing the setpoint.
--no-heartbeat turns this off, to compare.

--set-5060 1 (asked for by Enjoy): writes 1 to 0x5060 (grid-connected single-phase power
independent control) before the PCS is powered on, and reads it back. With 0x5060 = 1 the PCS
takes a setpoint per phase, so the script also writes power/3 to each of 0x02A6/0x02A8/0x02AA
(A/B/C, kW x10, negative = charge) next to 0x500E, and sets them back to 0 at the end.
0x5060 is NOT restored at the end: run with --set-5060 0 to set it back (0 = total power
control, the default, which is what epp uses).

The setpoint is always set back to 0 kW, also on an error or Ctrl+C. The PCS is never
powered off: it is left on (standby at 0 kW), as epp does. A faulted PCS is not touched.

Usage:
    python test_charge.py <ip> [--port 502] [--unit-id 1] [--power 5] [--seconds 30] [--no-heartbeat]
                          [--set-5060 {0,1}]
"""
import argparse
import asyncio
import sys
import time
from typing import Optional

from pyenjoy import AsyncPcsClient
from pyenjoy.definition.models import GridState
from pyenjoy.definition.register_names import (
    module_sn_n,
    power_on_off_n,
    ems_heartbeat_n,
    ems_comm_timeout_n,
    single_phase_power_control_n,
    set_phase_a_active_power_n,
    set_phase_b_active_power_n,
    set_phase_c_active_power_n,
    grid_offgrid_state_n,
    working_condition_n,
    set_active_power_n,
    max_charge_power_n,
    ac_total_active_power_n,
    dc_power_n,
    battery_voltage_n,
    battery_current_n,
    bms_soc_n,
    bms_current_n,
    bms_charge_current_limit_n,
    bms_charged_energy_n,
    bms_discharged_energy_n,
    bms_cell_max_temperature_n,
    ac_history_charge_n,
    dc_history_charge_n,
)

SAMPLE_INTERVAL_S = 5
BOOT_TIMEOUT_S = 120
HEARTBEAT_INTERVAL_S = 1
HEARTBEAT_WARMUP_S = 5

# Registers printed while charging: (register, column header).
SAMPLES = [
    (power_on_off_n,             "0x0291"),
    (ems_heartbeat_n,            "HB"),
    (set_active_power_n,         "Set kW"),
    (grid_offgrid_state_n,       "0x605C        "),
    (working_condition_n,        "0x6057          "),
    (ac_total_active_power_n,    "AC kW"),
    (dc_power_n,                 "DC kW"),
    (battery_voltage_n,          "Batt V"),
    (battery_current_n,          "Batt A"),
    (bms_current_n,              "BMS A"),
    (bms_soc_n,                  "SoC %"),
    (bms_charged_energy_n,       "Left chg kWh"),
    (bms_discharged_energy_n,    "Left dis kWh"),
    (bms_cell_max_temperature_n, "Cell max C"),
]

# Registers compared before and after the charge.
COUNTERS = [
    (ac_history_charge_n,     "AC charge counter (kWh)"),
    (dc_history_charge_n,     "DC charge counter (kWh)"),
    (bms_charged_energy_n,    "Energy left to charge (kWh)"),
    (bms_discharged_energy_n, "Energy left to discharge (kWh)"),
    (bms_soc_n,               "SoC (%)"),
]


class Heartbeat:
    """Writes an incrementing value (0-255) to 0x508E, at most once per HEARTBEAT_INTERVAL_S.
    Called from the script's loops, so it never runs concurrently with other Modbus requests."""

    def __init__(self, client: AsyncPcsClient, enabled: bool):
        self.client = client
        self.enabled = enabled
        self.value = 0
        self.sent = 0
        self.failed = 0
        self.last = None

    async def beat(self):
        if not self.enabled:
            return
        now = time.monotonic()
        if self.last is not None and now - self.last < HEARTBEAT_INTERVAL_S:
            return
        self.last = now
        self.value = (self.value + 1) % 256
        if await self.client.heartbeat(self.value):
            self.sent += 1
        else:
            self.failed += 1

    async def sleep(self, seconds: float):
        """Sleep, beating every HEARTBEAT_INTERVAL_S."""
        end = time.monotonic() + seconds
        while True:
            await self.beat()
            left = end - time.monotonic()
            if left <= 0:
                return
            await asyncio.sleep(min(HEARTBEAT_INTERVAL_S, left))


async def read(client: AsyncPcsClient, name: str):
    result = await client.get(name)
    return result.value if result is not None else None


def grid_state_name(value) -> str:
    try:
        return GridState(value).name
    except ValueError:
        return str(value)


def fmt(value) -> str:
    if value is None:
        return "ERR"
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value)


def bit(bits, n: int) -> bool:
    """Bit n of a B16 value (pyenjoy returns 16 binary digits, bit 15 first)."""
    return isinstance(bits, str) and len(bits) == 16 and bits[-1 - n] == "1"


def working_condition_name(bits) -> str:
    if not isinstance(bits, str):
        return "?"
    if bit(bits, 6):
        return "fault"
    if "1" not in bits:
        return "stop"
    if bit(bits, 0) and (bit(bits, 8) or bit(bits, 3)):
        return "running"
    if bit(bits, 0) and bit(bits, 2):
        return "standby"
    if bit(bits, 0) and bit(bits, 1):
        return "starting"
    return "unknown"


def is_on(state, working_condition) -> bool:
    """Standby or running: ready for a power setpoint. Starting (POWER_ON, 0x6057 bits 0+1)
    is not ready yet."""
    if state not in (None, GridState.STOP.value, GridState.POWER_ON.value, GridState.FAULT.value):
        return True
    return working_condition_name(working_condition) in ("standby", "running")


def is_fault(state, working_condition) -> bool:
    return state == GridState.FAULT.value or bit(working_condition, 6)


async def read_power_state(client: AsyncPcsClient):
    """(0x0291, 0x605C, 0x6057)"""
    return (await read(client, power_on_off_n),
            await read(client, grid_offgrid_state_n),
            await read(client, working_condition_n))


def describe_power_state(command, state, working_condition) -> str:
    state_name = grid_state_name(state) if state is not None else "ERR"
    return (f"0x0291={fmt(command)}  0x605C={state_name}  "
            f"0x6057={fmt(working_condition)} ({working_condition_name(working_condition)})")


async def print_sample(client: AsyncPcsClient, elapsed: float):
    values = [await read(client, name) for name, _ in SAMPLES]
    values = [grid_state_name(v) if name == grid_offgrid_state_n and v is not None else v
              for (name, _), v in zip(SAMPLES, values)]
    print(f"  {elapsed:>5.0f}s  " + "  ".join(f"{fmt(v):>{len(h)}}" for v, (_, h) in zip(values, SAMPLES)))


async def power_on_and_wait(client: AsyncPcsClient, heartbeat: Heartbeat, timeout_s: float) -> bool:
    """Write 0x0291 = 1 and print the three power-on registers every second until the PCS is
    in standby or running."""
    print("Writing 0x0291 = 1 (power on)")
    if not await client.power_on():
        print("ERROR: the write to 0x0291 failed")
        return False
    start = time.monotonic()
    command = state = working_condition = None
    while time.monotonic() - start < timeout_s:
        command, state, working_condition = await read_power_state(client)
        print(f"  {time.monotonic() - start:>3.0f}s  {describe_power_state(command, state, working_condition)}")
        if is_on(state, working_condition):
            print("PCS is ready (standby or running)")
            return True
        if is_fault(state, working_condition):
            print(f"ERROR: the PCS went into fault: {await client.get_faults()}")
            return False
        await heartbeat.sleep(1)

    print(f"\nERROR: the PCS did not reach standby within {timeout_s} s")
    if command == 1:
        print("  0x0291 reads 1: the PCS kept the power-on command but did not start.")
    elif command == 0:
        print("  0x0291 reads 0: the PCS did not keep the power-on command (or doesn't read it back).")
    print(f"  BMS charge current limit (0x0C05): {fmt(await read(client, bms_charge_current_limit_n))} A")
    print(f"  Faults: {await client.get_faults() or 'none'}")
    print("  The PCS is left as it is: no power-off is sent.")
    return False


PHASE_SETPOINTS = [
    (set_phase_a_active_power_n, "0x02A6 (A)"),
    (set_phase_b_active_power_n, "0x02A8 (B)"),
    (set_phase_c_active_power_n, "0x02AA (C)"),
]


async def write_phase_setpoints(client: AsyncPcsClient, kw_per_phase: float) -> bool:
    ok = True
    for name, label in PHASE_SETPOINTS:
        written = await client.set(name, kw_per_phase)
        ok = ok and written
        print(f"  {label} = {kw_per_phase:+.2f} kW: {'OK' if written else 'FAILED'}, "
              f"read back {fmt(await read(client, name))} kW")
    return ok


async def charge(host: str, port: int, unit_id: int, power_kw: float, seconds: float,
                 use_heartbeat: bool = True, set_5060: Optional[int] = None) -> int:
    client = AsyncPcsClient(host=host, port=port, unit_id=unit_id)
    heartbeat = Heartbeat(client, use_heartbeat)
    setpoint_written = False
    single_phase = False
    before = {}
    try:
        if not await client.connect():
            print(f"ERROR: failed to connect to PCS at {host}:{port}")
            return 1

        print(f"PCS {fmt(await read(client, module_sn_n)).strip(chr(0) + ' ')} at {host}:{port}")
        print(f"EMS heartbeat (0x508E): {'every ' + str(HEARTBEAT_INTERVAL_S) + ' s' if use_heartbeat else 'off'}, "
              f"timeout (0x1648): {fmt(await read(client, ems_comm_timeout_n))}")
        await heartbeat.beat()

        command, state, working_condition = await read_power_state(client)
        print(f"Before: {describe_power_state(command, state, working_condition)}")
        if state is None and working_condition is None:
            print("ERROR: failed to read the PCS state")
            return 1
        if is_fault(state, working_condition):
            print(f"ERROR: PCS is in fault, not charging: {await client.get_faults()}")
            return 1

        mode_5060 = await read(client, single_phase_power_control_n)
        print(f"Single-phase power control (0x5060): {fmt(mode_5060)}")
        if set_5060 is not None:
            if is_on(state, working_condition) or command == 1:
                print("  NOTE: the PCS is already on. Enjoy's sequences change modes while it is off; "
                      "this script doesn't power it off, so the new value may only apply after a restart.")
            ok = await client.set(single_phase_power_control_n, set_5060)
            mode_5060 = await read(client, single_phase_power_control_n)
            print(f"  Writing 0x5060 = {set_5060}: {'OK' if ok else 'FAILED'}, read back {fmt(mode_5060)}")
            if not ok:
                return 1
        single_phase = mode_5060 == 1

        max_charge = await read(client, max_charge_power_n)
        print(f"Max charge power (0x5078): {fmt(max_charge)} kW")
        if max_charge is not None and max_charge < power_kw:
            print(f"WARNING: the PCS limits charging to {max_charge} kW, below {power_kw} kW")

        before = {name: await read(client, name) for name, _ in COUNTERS}

        if is_on(state, working_condition):
            print("PCS is already in standby or running: no power-on needed")
        elif not await power_on_and_wait(client, heartbeat, BOOT_TIMEOUT_S):
            return 1

        if use_heartbeat:
            print(f"Sending heartbeats for {HEARTBEAT_WARMUP_S} s before the setpoint")
            await heartbeat.sleep(HEARTBEAT_WARMUP_S)
            print(f"  0x508E read back: {fmt(await read(client, ems_heartbeat_n))} "
                  f"({heartbeat.sent} sent, {heartbeat.failed} failed)")

        print(f"\nCharging at {power_kw} kW for {seconds:.0f} s (0x500E = {-power_kw})")
        setpoint_written = True
        if not await client.set_charge_power_kw(power_kw):
            print("ERROR: failed to write the active power setpoint")
            return 1
        print(f"0x500E read back: {fmt(await read(client, set_active_power_n))} kW")
        if single_phase:
            print(f"0x5060 = 1: also writing {power_kw / 3:.2f} kW charge per phase")
            if not await write_phase_setpoints(client, -power_kw / 3):
                print("ERROR: failed to write the per-phase setpoints")
                return 1

        print("  " + " " * 6 + "  ".join(h for _, h in SAMPLES))
        start = time.monotonic()
        while True:
            elapsed = time.monotonic() - start
            await print_sample(client, elapsed)
            if elapsed >= seconds:
                break
            await heartbeat.sleep(min(SAMPLE_INTERVAL_S, max(0.0, seconds - elapsed)))

        return 0
    finally:
        try:
            if setpoint_written:
                ok = await client.set(set_active_power_n, 0.0)
                print(f"\nSetpoint back to 0 kW: {'OK' if ok else 'FAILED'} (the PCS stays on)")
                if single_phase:
                    await write_phase_setpoints(client, 0.0)
                await heartbeat.sleep(2)
                await print_sample(client, 0)
                print("\nBefore -> after")
                for name, label in COUNTERS:
                    after = await read(client, name)
                    b = before.get(name)
                    delta = (f"{after - b:+.2f}" if isinstance(after, (int, float)) and isinstance(b, (int, float))
                             else "?")
                    print(f"  {label:<32} {fmt(b):>8} -> {fmt(after):>8}  ({delta})")
                expected = power_kw * seconds / 3600
                print(f"  Expected energy: about {expected:.3f} kWh")
            if use_heartbeat:
                print(f"\nHeartbeats: {heartbeat.sent} sent, {heartbeat.failed} failed. They stop now: with "
                      f"no EMS writing 0x508E the PCS may raise an EMS communication alert after the "
                      f"0x1648 timeout.")
            if single_phase:
                print("\n0x5060 is still 1 (single-phase power control). Run with --set-5060 0 to set it "
                      "back to total power control (what epp uses).")
        finally:
            await client.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Charge the battery for a short time and print the readings")
    parser.add_argument("ip", help="IP address of the PCS")
    parser.add_argument("--port", type=int, default=502, help="Modbus TCP port (default: 502)")
    parser.add_argument("--unit-id", type=int, default=1, help="Modbus unit id (default: 1)")
    parser.add_argument("--power", type=float, default=5.0, help="Charge power in kW (default: 5)")
    parser.add_argument("--seconds", type=float, default=30.0, help="Charge duration in seconds (default: 30)")
    parser.add_argument("--no-heartbeat", action="store_true", help="Don't write the EMS heartbeat (0x508E)")
    parser.add_argument("--set-5060", type=int, choices=[0, 1], default=None,
                        help="Write 0x5060 (single-phase power control) before power-on: 1 = enable, "
                             "0 = total power control (default setting). Not restored at the end.")
    args = parser.parse_args()
    if args.power <= 0:
        parser.error("--power must be > 0 (kW of charge)")
    try:
        return asyncio.run(charge(args.ip, args.port, args.unit_id, args.power, args.seconds,
                                  use_heartbeat=not args.no_heartbeat, set_5060=args.set_5060))
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
