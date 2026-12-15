"""Read the essential PCS status registers, including the power on/off command (0x0291).

Read-only: nothing is written to the PCS. Shows whether the PCS is on, what it is doing,
the power setpoint and actual power, and the BMS values that can stop it from running.

Usage:
    python test_status.py <ip> [--port 502] [--unit-id 1]
"""
import argparse
import asyncio
import sys

from pyenjoy import AsyncPcsClient
from pyenjoy.definition import modbus_map
from pyenjoy.definition.models import GridState
from pyenjoy.definition.register_names import (
    module_sn_n,
    power_on_off_n,
    grid_offgrid_state_n,
    working_condition_n,
    set_active_power_n,
    ac_total_active_power_n,
    dc_power_n,
    battery_voltage_n,
    battery_current_n,
    max_charge_power_n,
    max_discharge_power_n,
    bms_soc_n,
    bms_status_n,
    bms_charge_current_limit_n,
    bms_discharge_current_limit_n,
)

POWER_ON_OFF = {0: "off", 1: "on"}

# (register, label)
REGISTERS = [
    (module_sn_n,                   "Module SN"),
    (power_on_off_n,                "Power on/off command"),
    (grid_offgrid_state_n,          "Grid/off-grid state"),
    (working_condition_n,           "Working condition"),
    (set_active_power_n,            "Active power setpoint"),
    (ac_total_active_power_n,       "AC active power"),
    (dc_power_n,                    "DC power"),
    (battery_voltage_n,             "Battery voltage"),
    (battery_current_n,             "Battery current"),
    (max_charge_power_n,            "Max charge power"),
    (max_discharge_power_n,         "Max discharge power"),
    (bms_soc_n,                     "BMS SoC"),
    (bms_status_n,                  "BMS status"),
    (bms_charge_current_limit_n,    "BMS charge current limit"),
    (bms_discharge_current_limit_n, "BMS discharge current limit"),
]


def bit(bits: str, n: int) -> bool:
    """Bit n of a B16 value (pyenjoy returns 16 binary digits, bit 15 first)."""
    return bits[-1 - n] == "1"


def decode_working_condition(bits: str) -> str:
    """0x6057 per the protocol: all zeros stop, bits 0+1 starting, 0+2 standby,
    0+3 running off-grid / DC source, 0+8 running grid-connected, bit 6 fault."""
    if bit(bits, 6):
        return "fault"
    if "1" not in bits:
        return "stop"
    if bit(bits, 0) and bit(bits, 8):
        return "running (grid-connected)"
    if bit(bits, 0) and bit(bits, 3):
        return "running (off-grid / DC source)"
    if bit(bits, 0) and bit(bits, 2):
        return "standby"
    if bit(bits, 0) and bit(bits, 1):
        return "starting"
    return "unknown"


def describe(name: str, value) -> str:
    if name == module_sn_n:
        return str(value).strip("\x00 ")
    if name == power_on_off_n:
        return f"{value} ({POWER_ON_OFF.get(value, 'unknown')})"
    if name == grid_offgrid_state_n:
        try:
            return f"{value} ({GridState(value).name})"
        except ValueError:
            return str(value)
    if name == working_condition_n:
        return f"{value} ({decode_working_condition(value)})"
    if isinstance(value, float):
        value = round(value, 3)
    return f"{value} {modbus_map[name].modbus_unit.value}".strip()


async def read_status(host: str, port: int, unit_id: int) -> int:
    client = AsyncPcsClient(host=host, port=port, unit_id=unit_id)
    try:
        if not await client.connect():
            print(f"ERROR: failed to connect to PCS at {host}:{port}")
            return 1

        failures = 0
        for name, label in REGISTERS:
            address = modbus_map[name].register
            result = await client.get(name)
            if result is None:
                print(f"  0x{address:04X}  {label:<28} ERROR: read failed")
                failures += 1
            else:
                print(f"  0x{address:04X}  {label:<28} {describe(name, result.value)}")

        faults = await client.get_faults()
        print(f"  0x1700  {'Faults':<28} {faults or 'none'}")
        return 1 if failures else 0
    finally:
        await client.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Read the essential PCS status registers")
    parser.add_argument("ip", help="IP address of the PCS")
    parser.add_argument("--port", type=int, default=502, help="Modbus TCP port (default: 502)")
    parser.add_argument("--unit-id", type=int, default=1, help="Modbus unit id (default: 1)")
    args = parser.parse_args()
    return asyncio.run(read_status(args.ip, args.port, args.unit_id))


if __name__ == "__main__":
    sys.exit(main())
