"""Read every register pyenjoy defines and print it.

Read-only: nothing is written to the PCS.

For each register, in address order: the raw value (signed for I16), the value scaled with
pyenjoy's gain and unit, the hex value, and for bit words (B16) which bits are set. RW marks
registers that are writable.

At the end, every other non-zero address in the same 0x100 blocks (0x0100-0x01FF,
0x6000-0x60FF, ...) is listed, to find registers pyenjoy doesn't define. --no-scan skips it.

Usage:
    python test_all_registers.py <ip> [--port 502] [--unit-id 1] [--from 0x6000] [--to 0x60FF] [--no-scan]
"""
import argparse
import asyncio
import sys

from pyenjoy import AsyncPcsClient
from pyenjoy.definition import modbus_map
from pyenjoy.definition.models import ModbusAccess, ModbusType, ModbusUnit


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


def describe(reg, regs: list) -> str:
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
    text = f"raw {raw:>10}  {hex_text:<10}"
    unit = reg.modbus_unit.value if reg.modbus_unit != ModbusUnit.NONE else ""
    if reg.gain != 1 or unit:
        text += f"  = {round(raw * reg.gain, 4):g} {unit}".rstrip()
    if t == ModbusType.B16:
        bits = bits_set(regs[0])
        text += f"  bits {bits if bits else 'none'}"
    return text


async def scan_unknown(client: AsyncPcsClient, pages: list, known: set) -> None:
    print("\nOther non-zero addresses in the same blocks (not defined in pyenjoy)")
    found = 0
    for page in pages:
        for start in range(page, page + 0x100, 16):
            regs = await read_raw(client, start, 16)
            if regs is None:
                # the block may hold an address the PCS refuses: read it one by one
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


async def run(host: str, port: int, unit_id: int, first: int, last: int, scan: bool) -> int:
    client = AsyncPcsClient(host=host, port=port, unit_id=unit_id)
    try:
        if not await client.connect():
            print(f"ERROR: failed to connect to PCS at {host}:{port}")
            return 1
        print(f"PCS at {host}:{port}  (RW = writable)")

        entries = sorted(
            ((name, reg) for name, reg in modbus_map.items() if first <= reg.register <= last),
            key=lambda e: e[1].register,
        )
        failures = 0
        page = None
        for name, reg in entries:
            if reg.register >> 8 != page:
                page = reg.register >> 8
                print(f"\n0x{page << 8:04X}-0x{(page << 8) + 0xFF:04X}")
            regs = await read_raw(client, reg.register, reg.count)
            access = "RW" if reg.access == ModbusAccess.RW else "  "
            if regs is None:
                failures += 1
                value = "READ FAILED"
            else:
                value = describe(reg, regs)
            print(f"  0x{reg.register:04X} {access} {name:<36} {value}".rstrip())
        print(f"\n{len(entries)} registers, {failures} failed")

        if scan:
            known = set()
            for _, reg in entries:
                known.update(range(reg.register, reg.register + reg.count))
            pages = sorted({reg.register & 0xFF00 for _, reg in entries})
            await scan_unknown(client, pages, known)
        return 1 if failures else 0
    finally:
        await client.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Read every register pyenjoy defines")
    parser.add_argument("ip", help="IP address of the PCS")
    parser.add_argument("--port", type=int, default=502, help="Modbus TCP port (default: 502)")
    parser.add_argument("--unit-id", type=int, default=1, help="Modbus unit id (default: 1)")
    parser.add_argument("--from", dest="first", type=lambda v: int(v, 0), default=0,
                        help="Only registers from this address (e.g. 0x6000)")
    parser.add_argument("--to", dest="last", type=lambda v: int(v, 0), default=0xFFFF,
                        help="Only registers up to this address (e.g. 0x60FF)")
    parser.add_argument("--no-scan", action="store_true",
                        help="Don't scan for non-zero addresses pyenjoy doesn't define")
    args = parser.parse_args()
    try:
        return asyncio.run(run(args.ip, args.port, args.unit_id, args.first, args.last, not args.no_scan))
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
