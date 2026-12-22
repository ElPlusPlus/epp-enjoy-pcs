"""Read the essential PCS status registers, including the power on/off command (0x0291).

Read-only: nothing is written to the PCS. Shows whether the PCS is on, what it is doing,
the mode settings (operation mode 0x501B, single-phase control 0x5060, off-grid 0x5066,
STS enable 0x506C) and STS status, the EMS/BMS communication timeout (0x1648),
the grid voltages and frequency at the PCS's AC terminals (near 0 V = AC side not connected),
the power setpoint and actual power, and the limits that can stop it from charging or
discharging: the PCS's power and DC current limits, and the BMS current limits and
prohibit flags.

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
    operation_mode_n,
    single_phase_power_control_n,
    offgrid_mode_n,
    sts_enable_n,
    sts_conduction_status_n,
    sts_grid_status_n,
    ems_comm_timeout_n,
    grid_offgrid_state_n,
    working_condition_n,
    output_voltage_ab_n,
    output_voltage_bc_n,
    output_voltage_ca_n,
    output_voltage_a_n,
    output_voltage_b_n,
    output_voltage_c_n,
    grid_frequency_n,
    set_active_power_n,
    set_active_power_0d57_n,
    ac_total_active_power_n,
    dc_power_n,
    battery_voltage_n,
    battery_current_n,
    max_charge_power_n,
    max_discharge_power_n,
    max_charge_current_battery_n,
    max_discharge_current_battery_n,
    bms_soc_n,
    bms_status_n,
    bms_charge_current_limit_n,
    bms_discharge_current_limit_n,
    bms_prohibit_charging_info_n,
    bms_prohibit_discharging_info_n,
)

POWER_ON_OFF = {0: "off", 1: "on"}

# Mode settings that decide whether the PCS follows the total setpoint (0x500E) on the grid.
# Expected for charging/discharging from the grid: 1, 0, 0.
MODES = {
    operation_mode_n:             {1: "current source mode, expected", 0: "DC voltage source mode"},
    single_phase_power_control_n: {0: "total power control (0x500E), expected",
                                   1: "single-phase control: 0x500E ignored, per-phase setpoints used"},
    offgrid_mode_n:               {0: "grid-connected, expected", 1: "off-grid enabled"},
    sts_enable_n:                 {0: "not enabled, expected without an STS",
                                   1: "enabled: only for PCS+STS systems"},
    sts_conduction_status_n:      {0: "STS off", 1: "STS on"},
}


def decode_sts_grid_status(value: int) -> str:
    """0x021A per protocol V1.9."""
    if value == 0:
        return "0 (no STS data)"
    bypass = {1: "bypass grid normal", 3: "bypass grid abnormal"}.get(value & 0b11, f"bits 0-1 = {value & 0b11}")
    parts = [bypass, "synchronized" if value & 0b100 else "not synchronized"]
    if value & 0b1000:
        parts.append("non-standard mode")
    if value & 0b10000:
        parts.append("bypass SCR failure")
    return f"{value} ({', '.join(parts)})"

# (register, label)
REGISTERS = [
    (module_sn_n,                   "Module SN"),
    (power_on_off_n,                "Power on/off command"),
    (operation_mode_n,              "Operation mode"),
    (single_phase_power_control_n,  "Single-phase power control"),
    (offgrid_mode_n,                "Off-grid mode"),
    (sts_enable_n,                  "STS enable"),
    (sts_conduction_status_n,       "STS conduction status"),
    (sts_grid_status_n,             "STS grid status"),
    (ems_comm_timeout_n,            "EMS/BMS comm. timeout"),
    (grid_offgrid_state_n,          "Grid/off-grid state"),
    (working_condition_n,           "Working condition"),
    (output_voltage_ab_n,           "Grid voltage AB"),
    (output_voltage_bc_n,           "Grid voltage BC"),
    (output_voltage_ca_n,           "Grid voltage CA"),
    (output_voltage_a_n,            "Grid voltage A"),
    (output_voltage_b_n,            "Grid voltage B"),
    (output_voltage_c_n,            "Grid voltage C"),
    (grid_frequency_n,              "Grid frequency"),
    (set_active_power_n,            "Active power setpoint"),
    (set_active_power_0d57_n,       "Old setpoint (pre-V1.6)"),
    (ac_total_active_power_n,       "AC active power"),
    (dc_power_n,                    "DC power"),
    (battery_voltage_n,             "Battery voltage"),
    (battery_current_n,             "Battery current"),
    (max_charge_power_n,            "Max charge power"),
    (max_discharge_power_n,         "Max discharge power"),
    (max_charge_current_battery_n,  "Max charge current (DC)"),
    (max_discharge_current_battery_n, "Max discharge current (DC)"),
    (bms_soc_n,                     "BMS SoC"),
    (bms_status_n,                  "BMS status"),
    (bms_charge_current_limit_n,    "BMS charge current limit"),
    (bms_discharge_current_limit_n, "BMS discharge current limit"),
    (bms_prohibit_charging_info_n,  "BMS prohibit charging"),
    (bms_prohibit_discharging_info_n, "BMS prohibit discharging"),
]

# 0x0C67/0x0C68: in the Pylon CAN protocol (frame 0x4280) 0xAA marks charging/discharging as
# forbidden. How the PCS stores it isn't documented, so the raw value is shown in hex too.
PROHIBIT = (bms_prohibit_charging_info_n, bms_prohibit_discharging_info_n)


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
    if name == sts_grid_status_n:
        return decode_sts_grid_status(value)
    if name == ems_comm_timeout_n:
        return f"{value} ({value} s on domestic modules, {value / 100:g} s on export modules)"
    if name in MODES:
        return f"{value} ({MODES[name].get(value, 'unknown')})"
    if name == grid_offgrid_state_n:
        try:
            return f"{value} ({GridState(value).name})"
        except ValueError:
            return str(value)
    if name == working_condition_n:
        return f"{value} ({decode_working_condition(value)})"
    if name in PROHIBIT:
        forbidden = (value & 0xFF) == 0xAA or (value >> 8) == 0xAA
        return f"{value} (0x{value:04X}{', forbidden' if forbidden else ''})"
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
