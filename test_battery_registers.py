"""Read every battery/BMS register pyenjoy knows, plus the PCS's own battery-side registers.

Read-only: nothing is written to the PCS.

Prints each register's raw value (signed for I16), the scaled value with pyenjoy's gain and
unit, the hex value, and, for status/fault/alarm/protection words, which bits are set.
Most of the 0x0C BMS block is not documented by Enjoy (the V1.9 protocol doesn't list it), so
names come from Enjoy's BMS register list and the gains are partly guesses.

0x0C65 (alarm) and 0x0C66 (protection) are also decoded with the alarm and protection tables
of the Pylon HV CAN protocol (frame 0x4250), and the fault words with its fault table. That
mapping is a GUESS: check it against what the BMS shows in Pylon's tool.

At the end, every other address in 0x0C00-0x0CFF that reads non-zero is listed, to find
registers we don't know about.

Usage:
    python test_battery_registers.py <ip> [--port 502] [--unit-id 1] [--no-scan]
"""
import argparse
import asyncio
import sys

from pyenjoy import AsyncPcsClient
from pyenjoy.definition import modbus_map
from pyenjoy.definition.models import ModbusType, ModbusUnit

BMS_BLOCK = range(0x0C00, 0x0D00)

# The PCS's own battery-side registers (outside the 0x0C block)
PCS_BATTERY = [
    0x6053,  # battery voltage
    0x6054,  # battery current (positive = discharge)
    0x6055,  # DC power
    0x6056,  # total DC current
    0x6050,  # total bus voltage
    0x5078,  # max charge power
    0x5079,  # max discharge power
    0x163F,  # max charge current (DC)
    0x1640,  # max discharge current (DC)
    0x1633,  # battery overvoltage protection
    0x1634,  # battery undervoltage protection
]

STATUS_WORDS = ("status", "fault", "alarm", "protect", "prohibit", "info")

# Pylon HV CAN protocol V1.21, frame 0x4250
PYLON_FAULT = {
    0: "voltage sensor error", 1: "temperature sensor error", 2: "internal communication error",
    3: "input over voltage error", 4: "input reverse connection error", 5: "relay check error",
    6: "battery cell error (e.g. over-discharge)", 7: "other error (see fault extension)",
}
PYLON_ALARM = {
    0: "cell low voltage", 1: "cell high voltage", 2: "discharge system low voltage",
    3: "charge system high voltage", 4: "charge cell low temperature", 5: "charge cell high temperature",
    6: "discharge cell low temperature", 7: "discharge cell high temperature",
    8: "charge over current", 9: "discharge over current", 10: "module low voltage",
    11: "module high voltage", 12: "terminal high temperature", 13: "fan alarm",
}
PYLON_PROTECTION = {
    0: "cell under voltage", 1: "cell over voltage", 2: "discharge system under voltage",
    3: "charge system over voltage", 4: "charge cell under temperature", 5: "charge cell over temperature",
    6: "discharge cell under temperature", 7: "discharge cell over temperature",
    8: "charge over current", 9: "discharge over current", 10: "module under voltage",
    11: "module over voltage", 12: "cell under voltage level 2",
}
PYLON_DECODE = {
    0x0C65: ("Pylon alarm table", PYLON_ALARM),
    0x0C66: ("Pylon protection table", PYLON_PROTECTION),
    0x0C0E: ("Pylon fault table", PYLON_FAULT),
    0x0C57: ("Pylon fault table", PYLON_FAULT),
    0x0C64: ("Pylon fault table", PYLON_FAULT),
}


def signed16(raw: int) -> int:
    return raw - 0x10000 if raw >= 0x8000 else raw


def bits_set(raw: int) -> list:
    return [n for n in range(16) if raw >> n & 1]


async def read_raw(client: AsyncPcsClient, address: int, count: int):
    for _ in range(3):
        regs = await client.read_register(address, count)
        if regs is not None:
            return regs
    return None


def describe(name: str, reg, regs: list) -> str:
    t = reg.modbus_type
    if t == ModbusType.STRING:
        text = b"".join(r.to_bytes(2, "big") for r in regs).decode("ascii", "replace").strip("\x00 ")
        return f"'{text}'"
    if t in (ModbusType.U32, ModbusType.I32, ModbusType.S32):
        raw = regs[0] << 16 | regs[1]
        if t != ModbusType.U32 and raw >= 0x80000000:
            raw -= 0x100000000
        hex_text = f"0x{regs[0]:04X}{regs[1]:04X}"
    else:
        raw = signed16(regs[0]) if t in (ModbusType.I16, ModbusType.S16) else regs[0]
        hex_text = f"0x{regs[0]:04X}"
    text = f"raw {raw:>7}  {hex_text}"
    unit = reg.modbus_unit.value if reg.modbus_unit != ModbusUnit.NONE else ""
    if reg.gain != 1 or unit:
        text += f"  = {raw * reg.gain:g} {unit}".rstrip()
    if t == ModbusType.B16 or (not unit and any(w in name.lower() for w in STATUS_WORDS)):
        bits = bits_set(regs[0])
        text += f"  bits {bits if bits else 'none'}"
        if reg.register in PYLON_DECODE and bits:
            table_name, table = PYLON_DECODE[reg.register]
            text += f"  [{table_name}, guess: {', '.join(table.get(b, f'bit {b} ?') for b in bits)}]"
    return text


async def print_registers(client: AsyncPcsClient, entries: list) -> None:
    for name, reg in entries:
        regs = await read_raw(client, reg.register, reg.count)
        access = "RW" if reg.access.name == "RW" else "  "
        value = "READ FAILED" if regs is None else describe(name, reg, regs)
        print(f"  0x{reg.register:04X} {access} {name:<34} {value}")


async def scan_unknown(client: AsyncPcsClient, known: set) -> None:
    print("\nOther non-zero addresses in 0x0C00-0x0CFF (not defined in pyenjoy)")
    found = 0
    for start in range(BMS_BLOCK.start, BMS_BLOCK.stop, 16):
        regs = await read_raw(client, start, 16)
        if regs is None:
            # the block may contain an address the PCS refuses: read it one by one
            regs = []
            for address in range(start, start + 16):
                one = await client.read_register(address, 1)
                regs.append(one[0] if one else None)
        for i, raw in enumerate(regs):
            address = start + i
            if address in known or not raw:
                continue
            found += 1
            print(f"  0x{address:04X}  raw {raw:>6} (signed {signed16(raw)})  0x{raw:04X}  bits {bits_set(raw)}")
    if not found:
        print("  none")


async def run(host: str, port: int, unit_id: int, scan: bool) -> int:
    client = AsyncPcsClient(host=host, port=port, unit_id=unit_id)
    try:
        if not await client.connect():
            print(f"ERROR: failed to connect to PCS at {host}:{port}")
            return 1
        print(f"PCS at {host}:{port}  (RW = writable)\n")

        by_address = {}
        for name, reg in modbus_map.items():
            by_address.setdefault(reg.register, (name, reg))

        print("PCS battery side")
        await print_registers(client, [by_address[a] for a in PCS_BATTERY if a in by_address])

        bms = sorted((v for a, v in by_address.items() if a in BMS_BLOCK), key=lambda e: e[1].register)
        print("\nBMS (0x0C block, values the PCS gets from the BMS over CAN)")
        await print_registers(client, bms)

        faults = await client.get_faults()
        print(f"\nPCS faults (0x1700...): {faults or 'none'}")

        if scan:
            known = set()
            for _, reg in bms:
                known.update(range(reg.register, reg.register + reg.count))
            await scan_unknown(client, known)
        return 0
    finally:
        await client.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Read all battery/BMS registers")
    parser.add_argument("ip", help="IP address of the PCS")
    parser.add_argument("--port", type=int, default=502, help="Modbus TCP port (default: 502)")
    parser.add_argument("--unit-id", type=int, default=1, help="Modbus unit id (default: 1)")
    parser.add_argument("--no-scan", action="store_true",
                        help="Don't scan 0x0C00-0x0CFF for non-zero addresses pyenjoy doesn't define")
    args = parser.parse_args()
    try:
        return asyncio.run(run(args.ip, args.port, args.unit_id, not args.no_scan))
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
