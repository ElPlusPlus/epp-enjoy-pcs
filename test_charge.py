"""Charge the battery at 10 kW for 30 seconds, then set the PCS back to 0 kW.

What epp does for CHARGE: boot the PCS if it is stopped (0x0291 = 1), then write a
negative active power setpoint (0x0D57, < 0 charge). While charging it prints the AC
and DC power, the battery current and the BMS values every few seconds, and at the
end how far the energy counters and the BMS energy left moved.

The setpoint is always set back to 0 kW, also on an error or Ctrl+C. A PCS this
script booted is shut down again afterwards; one that was already running is left on.
A faulted PCS is not touched.

Usage:
    python test_charge.py <ip> [--port 502] [--unit-id 1] [--power 10] [--seconds 30]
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
    grid_offgrid_state_n,
    set_active_power_n,
    max_charge_power_n,
    ac_total_active_power_n,
    dc_power_n,
    battery_voltage_n,
    battery_current_n,
    bms_soc_n,
    bms_current_n,
    bms_charged_energy_n,
    bms_discharged_energy_n,
    bms_cell_max_temperature_n,
    ac_history_charge_n,
    dc_history_charge_n,
)

SAMPLE_INTERVAL_S = 5
BOOT_TIMEOUT_S = 30

# Registers printed while charging: (register, column header).
SAMPLES = [
    (grid_offgrid_state_n,       "State         "),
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


async def print_sample(client: AsyncPcsClient, elapsed: float):
    values = [await read(client, name) for name, _ in SAMPLES]
    values[0] = grid_state_name(values[0]) if values[0] is not None else None
    print(f"  {elapsed:>5.0f}s  " + "  ".join(f"{fmt(v):>{len(h)}}" for v, (_, h) in zip(values, SAMPLES)))


async def wait_for_state(client: AsyncPcsClient, timeout_s: float) -> Optional[int]:
    """Wait until the PCS leaves STOP/POWER_ON (it takes ~10 s to start)."""
    deadline = time.monotonic() + timeout_s
    state = None
    while time.monotonic() < deadline:
        state = await read(client, grid_offgrid_state_n)
        if state not in (None, GridState.STOP.value, GridState.POWER_ON.value):
            return state
        await asyncio.sleep(1)
    return state


async def charge(host: str, port: int, unit_id: int, power_kw: float, seconds: float) -> int:
    client = AsyncPcsClient(host=host, port=port, unit_id=unit_id)
    booted = False
    setpoint_written = False
    try:
        if not await client.connect():
            print(f"ERROR: failed to connect to PCS at {host}:{port}")
            return 1

        print(f"PCS {fmt(await read(client, module_sn_n)).strip(chr(0) + ' ')} at {host}:{port}")

        state = await read(client, grid_offgrid_state_n)
        if state is None:
            print("ERROR: failed to read the grid/off-grid state")
            return 1
        print(f"State: {grid_state_name(state)}")
        if state == GridState.FAULT.value:
            print(f"ERROR: PCS is in fault, not charging: {await client.get_faults()}")
            return 1

        max_charge = await read(client, max_charge_power_n)
        print(f"Max charge power (0x5078): {fmt(max_charge)} kW")
        if max_charge is not None and max_charge < power_kw:
            print(f"WARNING: the PCS limits charging to {max_charge} kW, below {power_kw} kW")

        before = {name: await read(client, name) for name, _ in COUNTERS}

        if state == GridState.STOP.value:
            print("PCS is stopped: powering on (0x0291 = 1)")
            if not await client.power_on():
                print("ERROR: failed to power on the PCS")
                return 1
            booted = True
            state = await wait_for_state(client, BOOT_TIMEOUT_S)
            print(f"State after boot: {grid_state_name(state)}")
            if state in (None, GridState.STOP.value, GridState.POWER_ON.value, GridState.FAULT.value):
                print("ERROR: the PCS did not start")
                return 1

        print(f"\nCharging at {power_kw} kW for {seconds:.0f} s (0x0D57 = {-power_kw})")
        setpoint_written = True
        if not await client.set_charge_power_kw(power_kw):
            print("ERROR: failed to write the active power setpoint")
            return 1

        print("  " + " " * 6 + "  ".join(h for _, h in SAMPLES))
        start = time.monotonic()
        while True:
            elapsed = time.monotonic() - start
            await print_sample(client, elapsed)
            if elapsed >= seconds:
                break
            await asyncio.sleep(min(SAMPLE_INTERVAL_S, max(0.0, seconds - elapsed)))

        return 0
    finally:
        try:
            if setpoint_written:
                ok = await client.set(set_active_power_n, 0.0)
                print(f"\nSetpoint back to 0 kW: {'OK' if ok else 'FAILED'}")
                await asyncio.sleep(2)
                await print_sample(client, 0)
            if booted:
                ok = await client.power_off()
                print(f"PCS was stopped before the test: shut down again: {'OK' if ok else 'FAILED'}")
            if setpoint_written:
                print("\nBefore -> after")
                for name, label in COUNTERS:
                    after = await read(client, name)
                    b = before.get(name)
                    delta = (f"{after - b:+.2f}" if isinstance(after, (int, float)) and isinstance(b, (int, float))
                             else "?")
                    print(f"  {label:<32} {fmt(b):>8} -> {fmt(after):>8}  ({delta})")
                expected = power_kw * seconds / 3600
                print(f"  Expected energy: about {expected:.3f} kWh")
        finally:
            await client.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Charge the battery for a short time and print the readings")
    parser.add_argument("ip", help="IP address of the PCS")
    parser.add_argument("--port", type=int, default=502, help="Modbus TCP port (default: 502)")
    parser.add_argument("--unit-id", type=int, default=1, help="Modbus unit id (default: 1)")
    parser.add_argument("--power", type=float, default=10.0, help="Charge power in kW (default: 10)")
    parser.add_argument("--seconds", type=float, default=30.0, help="Charge duration in seconds (default: 30)")
    args = parser.parse_args()
    if args.power <= 0:
        parser.error("--power must be > 0 (kW of charge)")
    try:
        return asyncio.run(charge(args.ip, args.port, args.unit_id, args.power, args.seconds))
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
