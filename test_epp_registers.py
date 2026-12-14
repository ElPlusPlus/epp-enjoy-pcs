"""Read every register the epp Enjoy client (apps/raspberry/clients/enjoy.py) reads.

Read-only: nothing is written to the PCS. Each value is printed next to the epp
field it fills (InverterMetricsRaw, the BatteryData entry, or metadata), with the
unit conversion epp applies (kW -> W, kWh -> Wh), so a live reading can be checked against
what epp would report.

A second section reads registers epp doesn't use yet but that could fill empty
InverterMetricsRaw fields or the metadata.

Usage:
    python test_epp_registers.py <ip> [--port 502] [--unit-id 1]
"""
import argparse
import asyncio
import sys

from pyenjoy import AsyncPcsClient
from pyenjoy.definition import modbus_map
from pyenjoy.definition.register_names import (
    module_sn_n,
    # AC side
    ac_total_active_power_n,
    ac_total_reactive_power_n,
    ac_power_factor_n,
    grid_frequency_n,
    output_voltage_a_n,
    output_voltage_b_n,
    output_voltage_c_n,
    output_current_a_n,
    output_current_b_n,
    output_current_c_n,
    # DC side
    dc_power_n,
    battery_voltage_n,
    battery_current_n,
    dc_history_charge_n,
    dc_history_discharge_n,
    # BMS (over CAN)
    bms_soc_n,
    bms_soh_n,
    bms_voltage_n,
    bms_current_n,
    bms_temperature_n,
    # Settings and state
    max_charge_power_n,
    max_discharge_power_n,
    set_active_power_n,
    grid_offgrid_state_n,
    working_condition_n,
    igbt_temperature_n,
    ambient_temperature_n,
    # Not read by epp
    ac_history_charge_n,
    ac_history_discharge_n,
    ac_total_apparent_power_n,
    total_dc_current_n,
    bms_charge_current_limit_n,
    bms_discharge_current_limit_n,
    bms_charge_voltage_limit_n,
    bms_discharge_voltage_limit_n,
    bms_max_charging_power_n,
    bms_max_discharging_power_n,
    bms_charged_energy_n,
    bms_discharged_energy_n,
    bms_status_n,
    bms_cell_max_voltage_n,
    bms_cell_min_voltage_n,
    bms_cell_max_temperature_n,
    bms_cell_min_temperature_n,
    bms_sop_n,
    bms_soe_n,
    bms_dc_history_charge_n,
    bms_dc_history_discharge_n,
    charge_discharge_mode_n,
    operation_mode_n,
    pcs_derating_coefficient_n,
    dsp_version_v_n,
    dsp_version_b_n,
    dsp_version_d_n,
)


# (register, epp field, unit epp converts the pyenjoy kW/kWh value to), in the order
# epp's get_report_data reads them.
EPP_REGISTERS = [
    (module_sn_n,               "serial_number", None),
    (ac_total_active_power_n,   "active_power (W)", "W"),
    (dc_power_n,                "battery_power, batteries[0].power (W)", "W"),
    (battery_voltage_n,         "battery_voltage", None),
    (battery_current_n,         "battery_current", None),
    (bms_soc_n,                 "state_of_charge, batteries[0].state_of_charge", None),
    (bms_soh_n,                 "batteries[0].state_of_health", None),
    (bms_voltage_n,             "batteries[0].voltage", None),
    (bms_current_n,             "batteries[0].current", None),
    (bms_cell_max_temperature_n, "battery_temperature, batteries[0].temperature", None),
    (bms_cell_min_temperature_n, "meta_data", None),
    (bms_charged_energy_n,      "energy left to charge (Wh), part of storage_rated_capacity", "Wh"),
    (bms_discharged_energy_n,   "state_of_charge_capacity (Wh), part of storage_rated_capacity", "Wh"),
    (max_charge_power_n,        "max_charge_power, max_charging_power (W)", "W"),
    (max_discharge_power_n,     "max_discharge_power, max_discharging_power (W)", "W"),
    (ac_history_charge_n,       "total_battery_charging_energy", None),
    (ac_history_discharge_n,    "total_battery_discharging_energy", None),
    (grid_offgrid_state_n,      "meta_data", None),
    (working_condition_n,       "meta_data", None),
    (set_active_power_n,        "meta_data", None),
    (ac_total_reactive_power_n, "meta_data", None),
    (igbt_temperature_n,        "meta_data", None),
    (ambient_temperature_n,     "meta_data", None),
    (dc_history_charge_n,       "meta_data", None),
    (dc_history_discharge_n,    "meta_data", None),
    (grid_frequency_n,          "active_grid_frequency", None),
    (output_current_a_n,        "phase_1_current", None),
    (output_voltage_a_n,        "phase_1_voltage", None),
    (output_current_b_n,        "phase_2_current", None),
    (output_voltage_b_n,        "phase_2_voltage", None),
    (output_current_c_n,        "phase_3_current", None),
    (output_voltage_c_n,        "phase_3_voltage", None),
    (ac_power_factor_n,         "power_factor", None),
]

# Registers epp doesn't read, with the field or use they could have.
CANDIDATE_REGISTERS = [
    (bms_temperature_n,             "reads 0 on Pylon: epp uses the hottest cell"),
    (ac_total_apparent_power_n,     "meta_data"),
    (total_dc_current_n,            "meta_data"),
    (pcs_derating_coefficient_n,    "meta_data (derating)"),
    (charge_discharge_mode_n,       "meta_data"),
    (operation_mode_n,              "meta_data"),
    (bms_charge_current_limit_n,    "BMS limit (A)"),
    (bms_discharge_current_limit_n, "BMS limit (A)"),
    (bms_charge_voltage_limit_n,    "BMS limit (V)"),
    (bms_discharge_voltage_limit_n, "BMS limit (V)"),
    (bms_max_charging_power_n,      "max_charge_power? (BMS limit)"),
    (bms_max_discharging_power_n,   "max_discharge_power? (BMS limit)"),
    (bms_dc_history_charge_n,       "same as DcHistoryCharge"),
    (bms_dc_history_discharge_n,    "same as DcHistoryDischarge"),
    (bms_status_n,                  "meta_data"),
    (bms_sop_n,                     "state of power (reads 0 on Pylon)"),
    (bms_soe_n,                     "state of energy (reads 0 on Pylon)"),
    (bms_cell_max_voltage_n,        "meta_data"),
    (bms_cell_min_voltage_n,        "meta_data"),
    (dsp_version_v_n,               "firmware version"),
    (dsp_version_b_n,               "firmware version"),
    (dsp_version_d_n,               "firmware version"),
]


def fmt(name: str, value) -> str:
    if isinstance(value, float):
        value = round(value, 3)
    unit = modbus_map[name].modbus_unit.value
    return f"{value} {unit}".strip()


async def read_section(client: AsyncPcsClient, title: str, rows: list, values: dict) -> int:
    print(title)
    failures = 0
    for name, field, *rest in rows:
        unit = rest[0] if rest else None
        address = modbus_map[name].register
        result = await client.get(name)
        if result is None:
            print(f"  0x{address:04X}  {name:<28} ERROR: read failed{'':<12} {field}")
            failures += 1
            continue
        values[name] = result.value
        value = fmt(name, result.value)
        if unit is not None:
            value += f" -> {round(float(result.value) * 1000, 1)} {unit}"
        print(f"  0x{address:04X}  {name:<28} {value:<30} {field}")
    return failures


async def read_registers(host: str, port: int, unit_id: int) -> int:
    client = AsyncPcsClient(host=host, port=port, unit_id=unit_id)
    try:
        if not await client.connect():
            print(f"ERROR: failed to connect to PCS at {host}:{port}")
            return 1

        values = {}
        failures = await read_section(client, "Registers read by epp", EPP_REGISTERS, values)

        # storage_rated_capacity: energy left to charge + energy left to discharge.
        left = [values.get(bms_charged_energy_n), values.get(bms_discharged_energy_n)]
        if None not in left:
            capacity_kwh = round(float(left[0]) + float(left[1]), 1)
            print(f"  storage_rated_capacity: {capacity_kwh} kWh -> {round(capacity_kwh * 1000, 1)} Wh")

        faults = await client.get_faults()
        unreadable = [name for name, active in faults.items() if active is None]
        print(f"  Faults (0x1700-0x1707, meta_data): {faults or 'none'}")
        failures += len(unreadable)

        # Informational only: these don't count as failures.
        await read_section(client, "\nRegisters not read by epp", CANDIDATE_REGISTERS, {})

        print(f"\n{failures} of the registers epp reads failed" if failures
              else "\nAll registers epp reads were read")
        return 1 if failures else 0
    finally:
        await client.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Read the PCS registers the epp Enjoy client reads")
    parser.add_argument("ip", help="IP address of the PCS")
    parser.add_argument("--port", type=int, default=502, help="Modbus TCP port (default: 502)")
    parser.add_argument("--unit-id", type=int, default=1, help="Modbus unit id (default: 1)")
    args = parser.parse_args()
    return asyncio.run(read_registers(args.ip, args.port, args.unit_id))


if __name__ == "__main__":
    sys.exit(main())
