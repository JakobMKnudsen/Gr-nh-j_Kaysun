#!/usr/bin/env python3
import argparse
import logging
import sys
import time
from typing import List

from pymodbus.client import ModbusSerialClient
from pymodbus.exceptions import ModbusException


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Read Modbus RTU registers from USB-RS485 inside a Proxmox LXC container."
    )
    parser.add_argument("--port", required=True, help="Serial device path (e.g. /dev/ttyUSB0)")
    parser.add_argument("--baudrate", type=int, default=9600)
    parser.add_argument("--bytesize", type=int, default=8, choices=[5, 6, 7, 8])
    parser.add_argument("--parity", default="N", choices=["N", "E", "O", "M", "S"])
    parser.add_argument("--stopbits", type=int, default=1, choices=[1, 2])
    parser.add_argument("--timeout", type=float, default=1.0, help="Serial timeout in seconds")

    parser.add_argument("--slave-id", type=int, required=True, help="Modbus slave ID (unit ID)")
    parser.add_argument("--register", type=int, required=True, help="Start register address")
    parser.add_argument("--count", type=int, default=2, help="Number of registers to read")
    parser.add_argument(
        "--function",
        default="holding",
        choices=["holding", "input"],
        help="Read function: holding(FC03) or input(FC04)",
    )

    parser.add_argument("--interval", type=float, default=2.0, help="Polling interval in seconds")
    parser.add_argument("--hex", action="store_true", help="Also print register values in hex")
    parser.add_argument("--debug", action="store_true")
    return parser


def format_values(values: List[int], show_hex: bool) -> str:
    if not show_hex:
        return ", ".join(str(v) for v in values)
    return ", ".join(f"{v} (0x{v:04X})" for v in values)


def read_once(client: ModbusSerialClient, args: argparse.Namespace):
    if args.function == "holding":
        result = client.read_holding_registers(
            address=args.register,
            count=args.count,
            slave=args.slave_id,
        )
    else:
        result = client.read_input_registers(
            address=args.register,
            count=args.count,
            slave=args.slave_id,
        )

    if result.isError():
        raise ModbusException(str(result))

    return result.registers


def main() -> int:
    args = build_parser().parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.debug else logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    client = ModbusSerialClient(
        method="rtu",
        port=args.port,
        baudrate=args.baudrate,
        bytesize=args.bytesize,
        parity=args.parity,
        stopbits=args.stopbits,
        timeout=args.timeout,
    )

    logging.info(
        "Connecting to %s (baud=%d %d%s%d) slave=%d",
        args.port,
        args.baudrate,
        args.bytesize,
        args.parity,
        args.stopbits,
        args.slave_id,
    )

    try:
        while True:
            if not client.connected:
                if not client.connect():
                    logging.warning("Connect failed. Retrying in %.1fs", args.interval)
                    time.sleep(args.interval)
                    continue
                logging.info("Connected")

            try:
                values = read_once(client, args)
                logging.info(
                    "addr=%d count=%d values=[%s]",
                    args.register,
                    args.count,
                    format_values(values, args.hex),
                )
            except Exception as exc:
                logging.error("Read failed: %s", exc)
                try:
                    client.close()
                except Exception:
                    pass

            time.sleep(args.interval)

    except KeyboardInterrupt:
        logging.info("Stopped by user")
    finally:
        client.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())
