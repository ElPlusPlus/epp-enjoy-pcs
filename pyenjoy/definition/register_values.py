from pyenjoy.definition.models import ModbusRegister, ModbusType, ModbusUnit, ModbusAccess

RO = ModbusAccess.RO
RW = ModbusAccess.RW
WO = ModbusAccess.WO

# ─── Read-Only: AC Output Voltages & Currents ────────────────────────────────
# 0x6020-0x602B  I16, FC3
output_voltage_ab   = ModbusRegister(0x6020, 1, 3, ModbusType.I16, ModbusUnit.VOLT,   RO, gain=0.1)
output_voltage_bc   = ModbusRegister(0x6021, 1, 3, ModbusType.I16, ModbusUnit.VOLT,   RO, gain=0.1)
output_voltage_ca   = ModbusRegister(0x6022, 1, 3, ModbusType.I16, ModbusUnit.VOLT,   RO, gain=0.1)
output_voltage_a    = ModbusRegister(0x6023, 1, 3, ModbusType.I16, ModbusUnit.VOLT,   RO, gain=0.1)
output_voltage_b    = ModbusRegister(0x6024, 1, 3, ModbusType.I16, ModbusUnit.VOLT,   RO, gain=0.1)
output_voltage_c    = ModbusRegister(0x6025, 1, 3, ModbusType.I16, ModbusUnit.VOLT,   RO, gain=0.1)
output_current_a    = ModbusRegister(0x6026, 1, 3, ModbusType.I16, ModbusUnit.AMPERE, RO, gain=0.1)
output_current_b    = ModbusRegister(0x6027, 1, 3, ModbusType.I16, ModbusUnit.AMPERE, RO, gain=0.1)
output_current_c    = ModbusRegister(0x6028, 1, 3, ModbusType.I16, ModbusUnit.AMPERE, RO, gain=0.1)
inductance_current_a = ModbusRegister(0x6029, 1, 3, ModbusType.I16, ModbusUnit.AMPERE, RO, gain=0.1)
inductance_current_b = ModbusRegister(0x602A, 1, 3, ModbusType.I16, ModbusUnit.AMPERE, RO, gain=0.1)
inductance_current_c = ModbusRegister(0x602B, 1, 3, ModbusType.I16, ModbusUnit.AMPERE, RO, gain=0.1)

# Grid frequency & phase
grid_frequency       = ModbusRegister(0x602C, 1, 3, ModbusType.I16, ModbusUnit.HERTZ, RO, gain=0.01)
grid_phase_sequence  = ModbusRegister(0x602D, 1, 3, ModbusType.I16, ModbusUnit.NONE,  RO, gain=1)

# PCS derating (software ≥5.13.0)
pcs_derating_coefficient = ModbusRegister(0x602E, 1, 3, ModbusType.I16, ModbusUnit.NONE, RO, gain=1)
pcs_derating_mark        = ModbusRegister(0x602F, 1, 3, ModbusType.I16, ModbusUnit.NONE, RO, gain=1)

# ─── Read-Only: AC Power ─────────────────────────────────────────────────────
# 0x6030-0x603C  I16, FC3
# positive = discharge, negative = charge
ac_active_power_a    = ModbusRegister(0x6030, 1, 3, ModbusType.I16, ModbusUnit.KW,   RO, gain=0.1)
ac_active_power_b    = ModbusRegister(0x6031, 1, 3, ModbusType.I16, ModbusUnit.KW,   RO, gain=0.1)
ac_active_power_c    = ModbusRegister(0x6032, 1, 3, ModbusType.I16, ModbusUnit.KW,   RO, gain=0.1)
ac_apparent_power_a  = ModbusRegister(0x6033, 1, 3, ModbusType.I16, ModbusUnit.KVA,  RO, gain=0.1)
ac_apparent_power_b  = ModbusRegister(0x6034, 1, 3, ModbusType.I16, ModbusUnit.KVA,  RO, gain=0.1)
ac_apparent_power_c  = ModbusRegister(0x6035, 1, 3, ModbusType.I16, ModbusUnit.KVA,  RO, gain=0.1)
# positive = inductive, negative = capacitive
ac_reactive_power_a  = ModbusRegister(0x6036, 1, 3, ModbusType.I16, ModbusUnit.KVAR, RO, gain=0.1)
ac_reactive_power_b  = ModbusRegister(0x6037, 1, 3, ModbusType.I16, ModbusUnit.KVAR, RO, gain=0.1)
ac_reactive_power_c  = ModbusRegister(0x6038, 1, 3, ModbusType.I16, ModbusUnit.KVAR, RO, gain=0.1)
ac_total_active_power  = ModbusRegister(0x6039, 1, 3, ModbusType.I16, ModbusUnit.KW,   RO, gain=0.1)
ac_total_reactive_power = ModbusRegister(0x603A, 1, 3, ModbusType.I16, ModbusUnit.KVAR, RO, gain=0.1)
ac_total_apparent_power = ModbusRegister(0x603B, 1, 3, ModbusType.I16, ModbusUnit.KVA,  RO, gain=0.1)
ac_power_factor        = ModbusRegister(0x603C, 1, 3, ModbusType.I16, ModbusUnit.NONE,  RO, gain=0.01)

# Per-phase power factor (different address range)
power_factor_a = ModbusRegister(0x0189, 1, 3, ModbusType.I16, ModbusUnit.NONE, RO, gain=0.01)
power_factor_b = ModbusRegister(0x018A, 1, 3, ModbusType.I16, ModbusUnit.NONE, RO, gain=0.01)
power_factor_c = ModbusRegister(0x018B, 1, 3, ModbusType.I16, ModbusUnit.NONE, RO, gain=0.01)

# ─── Read-Only: DC / Bus ─────────────────────────────────────────────────────
total_bus_voltage   = ModbusRegister(0x6050, 1, 3, ModbusType.I16, ModbusUnit.VOLT,   RO, gain=0.1)
positive_bus_voltage = ModbusRegister(0x6051, 1, 3, ModbusType.I16, ModbusUnit.VOLT,   RO, gain=0.1)
negative_bus_voltage = ModbusRegister(0x6052, 1, 3, ModbusType.I16, ModbusUnit.VOLT,   RO, gain=0.1)
battery_voltage     = ModbusRegister(0x6053, 1, 3, ModbusType.I16, ModbusUnit.VOLT,   RO, gain=0.1)
# 0x6054-0x6056: positive = discharge, negative = charge (protocol V1.6+)
battery_current     = ModbusRegister(0x6054, 1, 3, ModbusType.I16, ModbusUnit.AMPERE, RO, gain=0.1)
dc_power            = ModbusRegister(0x6055, 1, 3, ModbusType.I16, ModbusUnit.KW,     RO, gain=0.1)
total_dc_current    = ModbusRegister(0x6056, 1, 3, ModbusType.I16, ModbusUnit.AMPERE, RO, gain=0.1)

# ─── Read-Only: Status ───────────────────────────────────────────────────────
# Bit flags – returned as raw U16 (use B16 for binary display)
working_condition       = ModbusRegister(0x6057, 1, 3, ModbusType.B16,  ModbusUnit.NONE, RO, gain=1)
igbt_temperature        = ModbusRegister(0x6058, 1, 3, ModbusType.I16,  ModbusUnit.CELSIUS, RO, gain=0.1)
ambient_temperature     = ModbusRegister(0x6059, 1, 3, ModbusType.I16,  ModbusUnit.CELSIUS, RO, gain=0.1)
inductance_temperature  = ModbusRegister(0x605A, 1, 3, ModbusType.I16,  ModbusUnit.CELSIUS, RO, gain=0.1)
charge_discharge_mode   = ModbusRegister(0x605B, 1, 3, ModbusType.U16,  ModbusUnit.NONE, RO, gain=1)
# 0=Stop 1=PowerOn 2=Standby 3=OffGrid 4=GridConnected 5=Fault 6=Debug
grid_offgrid_state      = ModbusRegister(0x605C, 1, 3, ModbusType.U16,  ModbusUnit.NONE, RO, gain=1)

# ─── Read-Only: Software Versions ────────────────────────────────────────────
dsp_version_v  = ModbusRegister(0x6000, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
dsp_version_b  = ModbusRegister(0x6001, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
dsp_version_d  = ModbusRegister(0x6002, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
cpld_version_v = ModbusRegister(0x6003, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
cpld_version_b = ModbusRegister(0x6004, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
cpld_version_d = ModbusRegister(0x6005, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)

# ─── Read-Only: Energy Counters (32-bit, high + low word) ───────────────────
# Each entry uses 2 consecutive registers; read with count=2 → U32 in kWh
dc_history_charge    = ModbusRegister(0x6010, 2, 3, ModbusType.U32, ModbusUnit.KWH, RO, gain=1)
dc_daily_charge      = ModbusRegister(0x6012, 2, 3, ModbusType.U32, ModbusUnit.KWH, RO, gain=1)
dc_history_discharge = ModbusRegister(0x6014, 2, 3, ModbusType.U32, ModbusUnit.KWH, RO, gain=1)
dc_daily_discharge   = ModbusRegister(0x6016, 2, 3, ModbusType.U32, ModbusUnit.KWH, RO, gain=1)
ac_history_charge    = ModbusRegister(0x6018, 2, 3, ModbusType.U32, ModbusUnit.KWH, RO, gain=1)
ac_daily_charge      = ModbusRegister(0x601A, 2, 3, ModbusType.U32, ModbusUnit.KWH, RO, gain=1)
ac_history_discharge = ModbusRegister(0x601C, 2, 3, ModbusType.U32, ModbusUnit.KWH, RO, gain=1)
ac_daily_discharge   = ModbusRegister(0x601E, 2, 3, ModbusType.U32, ModbusUnit.KWH, RO, gain=1)

# ─── Read-Only: Insulation ────────────────────────────────────────────────────
insulation_rx = ModbusRegister(0x0913, 1, 3, ModbusType.U16, ModbusUnit.KOHM, RO, gain=1)
insulation_ry = ModbusRegister(0x0914, 1, 3, ModbusType.U16, ModbusUnit.KOHM, RO, gain=1)

# ─── Read-Only: Module SN (16 registers = 32 ASCII chars) ────────────────────
module_sn = ModbusRegister(0x6070, 16, 3, ModbusType.STRING, ModbusUnit.NONE, RO, gain=1)

# ─── Read-Only: Fault Words ──────────────────────────────────────────────────
hw_fault_word1   = ModbusRegister(0x1700, 1, 3, ModbusType.B16, ModbusUnit.NONE, RO, gain=1)
hw_fault_word2   = ModbusRegister(0x1701, 1, 3, ModbusType.B16, ModbusUnit.NONE, RO, gain=1)
grid_fault_word  = ModbusRegister(0x1702, 1, 3, ModbusType.B16, ModbusUnit.NONE, RO, gain=1)
bus_fault_word   = ModbusRegister(0x1703, 1, 3, ModbusType.B16, ModbusUnit.NONE, RO, gain=1)
ac_cap_fault_word   = ModbusRegister(0x1704, 1, 3, ModbusType.B16, ModbusUnit.NONE, RO, gain=1)
system_fault_word   = ModbusRegister(0x1705, 1, 3, ModbusType.B16, ModbusUnit.NONE, RO, gain=1)
switch_fault_word   = ModbusRegister(0x1706, 1, 3, ModbusType.B16, ModbusUnit.NONE, RO, gain=1)
other_fault_word    = ModbusRegister(0x1707, 1, 3, ModbusType.B16, ModbusUnit.NONE, RO, gain=1)

# ─── Read-Only: BMS Parameters ───────────────────────────────────────────────
# 0x0C00-0x0C1C, 0x0C50  FC3. Values reported by the BMS to the PCS.
# The PCS protocol doesn't document this block. Unit and gain for voltage, current,
# temperature, SOC/SOH, the charge/discharge limits and cell voltage/temperature follow the
# resolutions in the Pylon high-voltage CAN protocol V1.21 (frames 0x4210-0x4240, see
# docs/). Assumes the PCS stores the decoded value (CAN offsets removed, hence signed).
# Verified on hardware (Pylon, 240 LFP cells): SoC/SoH are 0.1 %, the pack
# voltage limits 1 V (raw 864 = 3.6 V/cell), the max charging/discharging power 0.1 kW
# (raw 1625 = 162.5 kW, inferred from the pack size). The rest is NOT yet verified.
# The other registers have no Pylon counterpart: raw (gain=1).
bms_voltage                         = ModbusRegister(0x0C00, 1, 3, ModbusType.I16, ModbusUnit.VOLT, RO, gain=0.1)
bms_current                         = ModbusRegister(0x0C01, 1, 3, ModbusType.I16, ModbusUnit.AMPERE, RO, gain=0.1)
bms_temperature                     = ModbusRegister(0x0C02, 1, 3, ModbusType.I16, ModbusUnit.CELSIUS, RO, gain=0.1)
bms_soc                             = ModbusRegister(0x0C03, 1, 3, ModbusType.I16, ModbusUnit.PERCENTAGE, RO, gain=0.1)
bms_soh                             = ModbusRegister(0x0C04, 1, 3, ModbusType.I16, ModbusUnit.PERCENTAGE, RO, gain=0.1)
# 0x0C05/0x0C06 are writable (Enjoy, 2026-12-15): while they are 0 the PCS applies no power.
# Defaults and unit (A or 0.1 A) not confirmed yet; see test_bms_limits.py.
bms_charge_current_limit            = ModbusRegister(0x0C05, 1, 3, ModbusType.I16, ModbusUnit.AMPERE, RW, gain=0.1)
bms_discharge_current_limit         = ModbusRegister(0x0C06, 1, 3, ModbusType.I16, ModbusUnit.AMPERE, RW, gain=0.1)
bms_charge_voltage_limit            = ModbusRegister(0x0C07, 1, 3, ModbusType.I16, ModbusUnit.VOLT, RO, gain=1)
bms_discharge_voltage_limit         = ModbusRegister(0x0C08, 1, 3, ModbusType.I16, ModbusUnit.VOLT, RO, gain=1)
bms_max_charging_power              = ModbusRegister(0x0C09, 1, 3, ModbusType.I16, ModbusUnit.KW, RO, gain=0.1)
bms_max_discharging_power           = ModbusRegister(0x0C0A, 1, 3, ModbusType.I16, ModbusUnit.KW, RO, gain=0.1)
# 0x0C0B/0x0C0C are not lifetime counters despite their names: the energy the battery can
# still charge / still discharge, 0.1 kWh. They fall while idle, and on hardware
# 0x0C0C / (0x0C0B + 0x0C0C) matched the SoC (840 / 2090 = 40.2 % at SoC 41 %).
# Their sum is the usable capacity (~209 kWh on a 240-cell 280 Ah pack). Inferred, not documented.
bms_charged_energy                  = ModbusRegister(0x0C0B, 1, 3, ModbusType.I16, ModbusUnit.KWH, RO, gain=0.1)
bms_discharged_energy               = ModbusRegister(0x0C0C, 1, 3, ModbusType.I16, ModbusUnit.KWH, RO, gain=0.1)
bms_status                          = ModbusRegister(0x0C0D, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_fault_status1                   = ModbusRegister(0x0C0E, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_fault_status2                   = ModbusRegister(0x0C0F, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_fault_status3                   = ModbusRegister(0x0C10, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_cell_max_voltage                = ModbusRegister(0x0C11, 1, 3, ModbusType.I16, ModbusUnit.VOLT, RO, gain=0.001)
bms_cell_min_voltage                = ModbusRegister(0x0C12, 1, 3, ModbusType.I16, ModbusUnit.VOLT, RO, gain=0.001)
bms_cell_max_temperature            = ModbusRegister(0x0C13, 1, 3, ModbusType.I16, ModbusUnit.CELSIUS, RO, gain=0.1)
bms_cell_min_temperature            = ModbusRegister(0x0C14, 1, 3, ModbusType.I16, ModbusUnit.CELSIUS, RO, gain=0.1)
bms_cell_max_soc                    = ModbusRegister(0x0C15, 1, 3, ModbusType.I16, ModbusUnit.NONE, RO, gain=1)
bms_cell_min_soc                    = ModbusRegister(0x0C16, 1, 3, ModbusType.I16, ModbusUnit.NONE, RO, gain=1)
bms_battery_status_info             = ModbusRegister(0x0C17, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_comm_status_info                = ModbusRegister(0x0C18, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_cell_charge_voltage_limit       = ModbusRegister(0x0C19, 1, 3, ModbusType.I16, ModbusUnit.NONE, RO, gain=1)
bms_cell_discharge_voltage_limit    = ModbusRegister(0x0C1A, 1, 3, ModbusType.I16, ModbusUnit.NONE, RO, gain=1)
bms_cell_charge_voltage_recovery    = ModbusRegister(0x0C1B, 1, 3, ModbusType.I16, ModbusUnit.NONE, RO, gain=1)
bms_cell_discharge_voltage_recovery = ModbusRegister(0x0C1C, 1, 3, ModbusType.I16, ModbusUnit.NONE, RO, gain=1)
bms_charge_current_limit_0c50       = ModbusRegister(0x0C50, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)

# ─── Read/Write: BMS / CAN Settings ──────────────────────────────────────────
# 0x0C52-0x0C56  U16, FC3
bms_manufacturer_info = ModbusRegister(0x0C52, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
can_baud_rate_non_std = ModbusRegister(0x0C56, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
# Bitfield. Bit14 is labelled "Reserved" in the host tool; the vendor's
# BMS/CAN setup procedure sets it (see configure_bms_can.py).
harmonic_control_config4 = ModbusRegister(0x0206, 1, 3, ModbusType.B16, ModbusUnit.NONE, RW, gain=1)

# ─── BMS Parameters (extended) ──────────────────────────────────────────────
# 0x0C51-0x0C89, from the vendor's BMS register list (docs/bms-registers.csv). That list gives
# no units or gains, so these are raw values (gain=1). Registers it marks W are RW here.
bms_discharge_current_limit_0c51    = ModbusRegister(0x0C51, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_manufacturer_info_bak           = ModbusRegister(0x0C53, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
bms_original_status_info            = ModbusRegister(0x0C54, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_heartbeat                       = ModbusRegister(0x0C55, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_fault_info                      = ModbusRegister(0x0C57, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_cell_max_voltage_id             = ModbusRegister(0x0C60, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_cell_min_voltage_id             = ModbusRegister(0x0C61, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_cell_max_temperature_id         = ModbusRegister(0x0C62, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_cell_min_temperature_id         = ModbusRegister(0x0C63, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_fault_info_0c64                 = ModbusRegister(0x0C64, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_alarm_info                      = ModbusRegister(0x0C65, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_protection_info                 = ModbusRegister(0x0C66, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_prohibit_charging_info          = ModbusRegister(0x0C67, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_prohibit_discharging_info       = ModbusRegister(0x0C68, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_sop                             = ModbusRegister(0x0C69, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_heartbeat_bak                   = ModbusRegister(0x0C6A, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_cycle_period                    = ModbusRegister(0x0C6B, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_soe                             = ModbusRegister(0x0C6C, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_fault_extension1                = ModbusRegister(0x0C6D, 1, 3, ModbusType.B16, ModbusUnit.NONE, RO, gain=1)
bms_fault_extension2                = ModbusRegister(0x0C6E, 1, 3, ModbusType.B16, ModbusUnit.NONE, RO, gain=1)
bms_fault_extension3                = ModbusRegister(0x0C6F, 1, 3, ModbusType.B16, ModbusUnit.NONE, RO, gain=1)
bms_alarm_status_extension1         = ModbusRegister(0x0C70, 1, 3, ModbusType.B16, ModbusUnit.NONE, RO, gain=1)
bms_module_max_voltage              = ModbusRegister(0x0C71, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_module_min_voltage              = ModbusRegister(0x0C72, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_module_max_voltage_number       = ModbusRegister(0x0C73, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_module_min_voltage_number       = ModbusRegister(0x0C74, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_module_max_temperature          = ModbusRegister(0x0C75, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_module_min_temperature          = ModbusRegister(0x0C76, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_module_max_temperature_number   = ModbusRegister(0x0C77, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_module_min_temperature_number   = ModbusRegister(0x0C78, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_terminal_max_temperature        = ModbusRegister(0x0C79, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_terminal_min_temperature        = ModbusRegister(0x0C7A, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_terminal_max_temperature_number = ModbusRegister(0x0C7B, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_terminal_min_temperature_number = ModbusRegister(0x0C7C, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_system_operating_status         = ModbusRegister(0x0C7D, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
bms_cell_alarm_max_power            = ModbusRegister(0x0C80, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
bms_address                         = ModbusRegister(0x0C81, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
bms_power_after_voltage_limit       = ModbusRegister(0x0C82, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
pylon_average_charge_power          = ModbusRegister(0x0C88, 1, 3, ModbusType.I16, ModbusUnit.NONE, RW, gain=1)
pylon_boost_charge_power            = ModbusRegister(0x0C89, 1, 3, ModbusType.I16, ModbusUnit.NONE, RW, gain=1)

# 0x0C90-0x0C9F: energy counters, High word first → U32. The vendor list marks them W, but they
# are read-only here: set() writes single registers only. Unit not documented (0x6010-0x601E,
# the PCS's own counters with the same names, are kWh).
bms_dc_history_charge               = ModbusRegister(0x0C90, 2, 3, ModbusType.U32, ModbusUnit.NONE, RO, gain=1)
bms_dc_daily_charge                 = ModbusRegister(0x0C92, 2, 3, ModbusType.U32, ModbusUnit.NONE, RO, gain=1)
bms_dc_history_discharge            = ModbusRegister(0x0C94, 2, 3, ModbusType.U32, ModbusUnit.NONE, RO, gain=1)
bms_dc_daily_discharge              = ModbusRegister(0x0C96, 2, 3, ModbusType.U32, ModbusUnit.NONE, RO, gain=1)
bms_ac_history_charge               = ModbusRegister(0x0C98, 2, 3, ModbusType.U32, ModbusUnit.NONE, RO, gain=1)
bms_ac_daily_charge                 = ModbusRegister(0x0C9A, 2, 3, ModbusType.U32, ModbusUnit.NONE, RO, gain=1)
bms_ac_history_discharge            = ModbusRegister(0x0C9C, 2, 3, ModbusType.U32, ModbusUnit.NONE, RO, gain=1)
bms_ac_daily_discharge              = ModbusRegister(0x0C9E, 2, 3, ModbusType.U32, ModbusUnit.NONE, RO, gain=1)

# 0x0CA0-0x0CA5: EEPROM bookkeeping and status words for other vendors' BMS/PCS.
energy_save_flag                    = ModbusRegister(0x0CA0, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
eeprom_save_count                   = ModbusRegister(0x0CA1, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
eeprom_save_time_counter            = ModbusRegister(0x0CA2, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
hengying_shutdown_command           = ModbusRegister(0x0CA3, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
chint_pcs_status_to_bms             = ModbusRegister(0x0CA4, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
power_association_pcs_status        = ModbusRegister(0x0CA5, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)

# ─── Main Contactor ──────────────────────────────────────────────────────────
# 0x0E00-0x0E04  FC3
main_contactor_command_status = ModbusRegister(0x0E00, 1, 3, ModbusType.B16, ModbusUnit.NONE, RO, gain=1)
main_contactor_state_machine  = ModbusRegister(0x0E01, 1, 3, ModbusType.I16, ModbusUnit.NONE, RO, gain=1)
main_contactor_status         = ModbusRegister(0x0E02, 1, 3, ModbusType.I16, ModbusUnit.NONE, RO, gain=1)
main_contactor_closing_time   = ModbusRegister(0x0E03, 1, 3, ModbusType.I16, ModbusUnit.NONE, RW, gain=1)
main_contactor_opening_time   = ModbusRegister(0x0E04, 1, 3, ModbusType.I16, ModbusUnit.NONE, RW, gain=1)

# ─── Read/Write: Power Setpoints ─────────────────────────────────────────────
# positive = discharge, negative = charge
# Protocol V1.6 (2025-09-30) moved the setpoints from 0x0D57/0x0D58 to 0x500E/0x500F. On a PCS
# with DSP 7.0.24 a -5 kW setpoint written to 0x0D57 read back but the PCS stayed in standby.
set_active_power   = ModbusRegister(0x500E, 1, 3, ModbusType.I16, ModbusUnit.KW,   RW, gain=0.1)
set_reactive_power = ModbusRegister(0x500F, 1, 3, ModbusType.I16, ModbusUnit.KVAR, RW, gain=0.1)
# The pre-V1.6 addresses, for older PCS software and for comparison.
set_active_power_0d57   = ModbusRegister(0x0D57, 1, 3, ModbusType.I16, ModbusUnit.KW,   RW, gain=0.1)
set_reactive_power_0d58 = ModbusRegister(0x0D58, 1, 3, ModbusType.I16, ModbusUnit.KVAR, RW, gain=0.1)

# Single-phase power control (enabled via 0x5060)
set_phase_a_active_power   = ModbusRegister(0x02A6, 1, 3, ModbusType.I16, ModbusUnit.KW,   RW, gain=0.1)
set_phase_a_reactive_power = ModbusRegister(0x02A7, 1, 3, ModbusType.I16, ModbusUnit.KVAR, RW, gain=0.1)
set_phase_b_active_power   = ModbusRegister(0x02A8, 1, 3, ModbusType.I16, ModbusUnit.KW,   RW, gain=0.1)
set_phase_b_reactive_power = ModbusRegister(0x02A9, 1, 3, ModbusType.I16, ModbusUnit.KVAR, RW, gain=0.1)
set_phase_c_active_power   = ModbusRegister(0x02AA, 1, 3, ModbusType.I16, ModbusUnit.KW,   RW, gain=0.1)
set_phase_c_reactive_power = ModbusRegister(0x02AB, 1, 3, ModbusType.I16, ModbusUnit.KVAR, RW, gain=0.1)

# ─── Read/Write: Mode & Configuration ────────────────────────────────────────
offgrid_mode              = ModbusRegister(0x5066, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
operation_mode            = ModbusRegister(0x501B, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
single_phase_power_control = ModbusRegister(0x5060, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
module_host               = ModbusRegister(0x5068, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
current_source_parallel_enable = ModbusRegister(0x5054, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
dehumidification_enable   = ModbusRegister(0x506A, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
parallel_module_count     = ModbusRegister(0x5021, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
# default 4096 = 400 V, 3891 = 380 V
offgrid_voltage           = ModbusRegister(0x2227, 1, 3, ModbusType.I16, ModbusUnit.NONE, RW, gain=1)
# unit Hz, ×100 (e.g. 5000 = 50 Hz)
offgrid_frequency         = ModbusRegister(0x0103, 1, 3, ModbusType.I16, ModbusUnit.HERTZ, RW, gain=0.01)
insulation_detection_enable = ModbusRegister(0x0900, 1, 3, ModbusType.I16, ModbusUnit.NONE, RW, gain=1)
max_charge_power          = ModbusRegister(0x5078, 1, 3, ModbusType.I16, ModbusUnit.KW,   RW, gain=0.1)
max_discharge_power       = ModbusRegister(0x5079, 1, 3, ModbusType.I16, ModbusUnit.KW,   RW, gain=0.1)
max_charge_current_battery    = ModbusRegister(0x163F, 1, 3, ModbusType.I16, ModbusUnit.AMPERE, RW, gain=0.1)
max_discharge_current_battery = ModbusRegister(0x1640, 1, 3, ModbusType.I16, ModbusUnit.AMPERE, RW, gain=0.1)
# Bus voltage (DC voltage source mode, parallel)
dc_source_bus_voltage     = ModbusRegister(0x0D16, 1, 3, ModbusType.U16, ModbusUnit.VOLT, RW, gain=0.1)
# Bus voltage (DC voltage source mode, single module)
bus_voltage               = ModbusRegister(0x0D10, 1, 3, ModbusType.U16, ModbusUnit.VOLT, RW, gain=0.1)

# ─── Read/Write: Protection Parameters ───────────────────────────────────────
grid_overfreq_protection      = ModbusRegister(0x1604, 1, 3, ModbusType.U16, ModbusUnit.HERTZ,   RW, gain=0.01)
grid_underfreq_protection     = ModbusRegister(0x1605, 1, 3, ModbusType.U16, ModbusUnit.HERTZ,   RW, gain=0.01)
island_overfreq_protection    = ModbusRegister(0x1631, 1, 3, ModbusType.U16, ModbusUnit.HERTZ,   RW, gain=0.01)
island_underfreq_protection   = ModbusRegister(0x1632, 1, 3, ModbusType.U16, ModbusUnit.HERTZ,   RW, gain=0.01)
battery_overvoltage_protection  = ModbusRegister(0x1633, 1, 3, ModbusType.U16, ModbusUnit.VOLT,  RW, gain=0.1)
battery_undervoltage_protection = ModbusRegister(0x1634, 1, 3, ModbusType.U16, ModbusUnit.VOLT,  RW, gain=0.1)
busbar_overvoltage_protection   = ModbusRegister(0x1611, 1, 3, ModbusType.U16, ModbusUnit.VOLT,  RW, gain=0.1)
busbar_undervoltage_protection  = ModbusRegister(0x1612, 1, 3, ModbusType.U16, ModbusUnit.VOLT,  RW, gain=0.1)
dc_overcurrent_protection       = ModbusRegister(0x1641, 1, 3, ModbusType.U16, ModbusUnit.AMPERE, RW, gain=0.1)
ac_overvoltage_protection       = ModbusRegister(0x1600, 1, 3, ModbusType.U16, ModbusUnit.VOLT,  RW, gain=0.1)
ac_undervoltage_protection      = ModbusRegister(0x1601, 1, 3, ModbusType.U16, ModbusUnit.VOLT,  RW, gain=0.1)
ac_overcurrent_protection       = ModbusRegister(0x1603, 1, 3, ModbusType.U16, ModbusUnit.AMPERE, RW, gain=0.1)
overtemperature_protection      = ModbusRegister(0x1620, 1, 3, ModbusType.U16, ModbusUnit.CELSIUS, RW, gain=0.1)

# ─── Read/Write: Battery Charging Parameters ─────────────────────────────────
cc_cv_battery_voltage = ModbusRegister(0x1643, 1, 3, ModbusType.U16, ModbusUnit.VOLT,   RW, gain=0.1)
constant_voltage_charging = ModbusRegister(0x1644, 1, 3, ModbusType.U16, ModbusUnit.VOLT,   RW, gain=0.1)
max_cv_time           = ModbusRegister(0x1650, 1, 3, ModbusType.U16, ModbusUnit.MINUTE, RW, gain=0.1)
cv_to_float_current   = ModbusRegister(0x1651, 1, 3, ModbusType.U16, ModbusUnit.AMPERE, RW, gain=0.1)
float_charge_voltage  = ModbusRegister(0x1653, 1, 3, ModbusType.U16, ModbusUnit.VOLT,   RW, gain=0.1)
float_to_cc_current   = ModbusRegister(0x1654, 1, 3, ModbusType.U16, ModbusUnit.AMPERE, RW, gain=0.1)

# ─── Read/Write: Control Commands ────────────────────────────────────────────
# write 1 = on, write 0 = off
power_on_off    = ModbusRegister(0x0291, 1, 3, ModbusType.I16, ModbusUnit.NONE, RW, gain=1)
# set Bit15 to 1 to reset (in off state)
fault_reset     = ModbusRegister(0x1400, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
# write 1 to reset (protocol V1.6+, preferred over 0x1400 Bit15)
fault_reset_command = ModbusRegister(0x5064, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
# write 0x0100 to cure; auto-clears; one-time only
cure_parameter  = ModbusRegister(0x1405, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
# write 1 to save (cure) the parameters (protocol V1.6+, preferred over 0x1405 Bit8); off state, once
cure_parameter_command = ModbusRegister(0x5065, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
# write 1 to clear charge history (off state only)
charge_reset    = ModbusRegister(0x508C, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
safety_one_key  = ModbusRegister(0x508D, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)

# ─── Read/Write: Communication ───────────────────────────────────────────────
remodbus_address  = ModbusRegister(0x1010, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
remodbus_baud_rate = ModbusRegister(0x1007, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
hmi_modbus_address = ModbusRegister(0x1011, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
hmi_modbus_baud_rate = ModbusRegister(0x1004, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
# Protocol V1.9: 1 s per unit on domestic modules, 0.01 s on export modules (12000 = 120.00 s).
ems_comm_timeout  = ModbusRegister(0x1648, 1, 3, ModbusType.U16, ModbusUnit.SECOND, RW, gain=1)
# EMS heartbeat, 0-255 (protocol V1.9): the EMS writes a changing value; if none arrives within
# the 0x1648 timeout the PCS raises an alert (EMS communication failure, 0x1705 bit 15).
ems_heartbeat     = ModbusRegister(0x508E, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)

# ─── STS (PCS+STS systems, protocol V1.6+) ───────────────────────────────────
# 1: enabled, 0: not enabled (PCS+STS systems only)
sts_enable            = ModbusRegister(0x506C, 1, 3, ModbusType.U16, ModbusUnit.NONE, RW, gain=1)
# 1: STS on (grid supplies the load), 0: STS off. Modules shipped after 2025-11-06.
sts_conduction_status = ModbusRegister(0x0219, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)
# Bits 0-1: 1 bypass grid normal, 3 abnormal; bit 2: 1 synchronized; bit 3: 1 non-standard
# mode; bit 4: 1 bypass SCR failure. Modules shipped after 2025-11-06.
sts_grid_status       = ModbusRegister(0x021A, 1, 3, ModbusType.U16, ModbusUnit.NONE, RO, gain=1)

# ─── Write-Only: Timing ──────────────────────────────────────────────────────
time_year   = ModbusRegister(0x1020, 1, 3, ModbusType.U16, ModbusUnit.NONE, WO, gain=1)
time_month  = ModbusRegister(0x1021, 1, 3, ModbusType.U16, ModbusUnit.NONE, WO, gain=1)
time_day    = ModbusRegister(0x1022, 1, 3, ModbusType.U16, ModbusUnit.NONE, WO, gain=1)
time_hour   = ModbusRegister(0x1023, 1, 3, ModbusType.U16, ModbusUnit.NONE, WO, gain=1)
time_minute = ModbusRegister(0x1024, 1, 3, ModbusType.U16, ModbusUnit.NONE, WO, gain=1)
time_second = ModbusRegister(0x1025, 1, 3, ModbusType.U16, ModbusUnit.NONE, WO, gain=1)
