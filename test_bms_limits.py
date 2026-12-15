"""Write and read the BMS charge/discharge current limits (0x0C05/0x0C06).

Enjoy: while these read 0, the PCS applies no power even with a setpoint in 0x500E, and they
are writable (Enjoy sets them from its host software). The default values and the unit
(1 A or 0.1 A) are not documented yet, so the script writes a raw value (default 100: 10 A at
0.1 A, 100 A at 1 A, both below the PCS's 205 A DC current limit) and prints both readings.

What it does:
  1. Reads 0x0C05/0x0C06 (raw, signed)
  2. Writes the raw value to both (FC06), unless --read-only
  3. Reads them back right away, then again after --watch seconds, to see whether the PCS
     or the BMS (over CAN) overwrites them

Nothing else is written. Run test_charge.py afterwards to see if the PCS charges.

Usage:
    python test_bms_limits.py <ip> [--port 502] [--unit-id 1] [--value 100] [--watch 10] [--read-only]
"""
import argparse
import asyncio
import sys

from pyenjoy import AsyncPcsClient

REGISTERS = [
    (0x0C05, "BMS charge current limit"),
    (0x0C06, "BMS discharge current limit"),
]


def signed(raw: int) -> int:
    return raw - 0x10000 if raw >= 0x8000 else raw


async def read_all(client: AsyncPcsClient, label: str) -> None:
    print(label)
    for address, name in REGISTERS:
        regs = None
        for _ in range(3):
            regs = await client.read_register(address, 1)
            if regs is not None:
                break
        if regs is None:
            print(f"  0x{address:04X}  {name:<28} READ FAILED")
            continue
        value = signed(regs[0])
        print(f"  0x{address:04X}  {name:<28} raw {value:>6}  (= {value / 10:g} A at 0.1 A, {value} A at 1 A)")


async def run(host: str, port: int, unit_id: int, value: int, watch: float, read_only: bool) -> int:
    client = AsyncPcsClient(host=host, port=port, unit_id=unit_id)
    try:
        if not await client.connect():
            print(f"ERROR: failed to connect to PCS at {host}:{port}")
            return 1
        print(f"PCS at {host}:{port}\n")
        await read_all(client, "Before")
        if read_only:
            return 0

        print(f"\nWriting raw {value} to 0x0C05 and 0x0C06")
        failed = False
        for address, name in REGISTERS:
            ok = await client.write_register(address, value & 0xFFFF)
            failed = failed or not ok
            print(f"  0x{address:04X}  {name:<28} {'OK' if ok else 'WRITE FAILED'}")

        print()
        await read_all(client, "Read back")
        if watch > 0:
            await asyncio.sleep(watch)
            print()
            await read_all(client, f"After {watch:g} s (changed = overwritten by the PCS/BMS)")
        return 1 if failed else 0
    finally:
        await client.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Write and read the BMS current limits 0x0C05/0x0C06")
    parser.add_argument("ip", help="IP address of the PCS")
    parser.add_argument("--port", type=int, default=502, help="Modbus TCP port (default: 502)")
    parser.add_argument("--unit-id", type=int, default=1, help="Modbus unit id (default: 1)")
    parser.add_argument("--value", type=int, default=100, help="Raw value to write to both (default: 100)")
    parser.add_argument("--watch", type=float, default=10.0,
                        help="Read again after this many seconds (default: 10, 0 = don't)")
    parser.add_argument("--read-only", action="store_true", help="Only read, don't write")
    args = parser.parse_args()
    if not -32768 <= args.value <= 32767:
        parser.error("--value must fit in a signed 16-bit register")
    try:
        return asyncio.run(run(args.ip, args.port, args.unit_id, args.value, args.watch, args.read_only))
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
