#!/usr/bin/env python3
"""Recover Tuya Beacon P2 values from one or two captured ON/OFF frames.

No device-specific data is included. Capture the phone's BLE advertisement,
then pass its hex bytes with --off and --on (or use --off-file/--on-file).
"""
from __future__ import annotations
import argparse, re, struct

DELTA = 0x9E3779B9
MASK = 0xFFFFFFFF
FRAME_LEN = 26
OFF = bytes((1, 0x11, 0))
ON = bytes((1, 0x11, 1))

def crc8(data: bytes) -> int:
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ 7) & 255 if crc & 128 else (crc << 1) & 255
    return crc

def xxtea(block: bytes, key: bytes) -> bytes:
    values = list(struct.unpack(">4I", block))
    words = struct.unpack(">4I", key)
    total, z = 0, values[-1]
    for _ in range(19):
        total = (total + DELTA) & MASK
        e = (total >> 2) & 3
        for p in range(4):
            y = values[(p + 1) & 3]
            mix = ((((z >> 5) ^ (y << 2)) + ((y >> 3) ^ (z << 4))) ^
                   ((total ^ y) + (words[(p & 3) ^ e] ^ z))) & MASK
            values[p] = (values[p] + mix) & MASK
            z = values[p]
    return struct.pack(">4I", *values)

def read_hex(value: str) -> bytes:
    return bytes.fromhex(re.sub(r"[^0-9a-fA-F]", "", value))

def extract(data: bytes) -> bytes:
    # Preferred format: Flags + AD type 0x03 containing exactly 26 bytes.
    i = 0
    while i < len(data):
        size = data[i]
        if not size or i + size >= len(data): break
        if data[i + 1] == 3 and size - 1 == FRAME_LEN:
            return data[i + 2:i + 2 + FRAME_LEN]
        i += size + 1
    # Also accept a raw P2 frame or a surrounding HCI payload.
    start = data.find(b"\x0b")
    if start >= 0 and len(data) - start >= FRAME_LEN:
        return data[start:start + FRAME_LEN]
    raise ValueError("26-byte P2 frame not found")

def recover(frame: bytes, payload: bytes, local: bytes) -> bytes:
    if len(frame) != FRAME_LEN or frame[7] != 5:
        raise ValueError("not a 26-byte P2 DP-set frame")
    plain = payload.ljust(16, b"\0")
    if crc8(plain) != frame[8]:
        raise ValueError("payload CRC does not match ON/OFF payload")
    cipher = xxtea(plain, local)
    key = bytes(a ^ b for a, b in zip(frame[9:25], cipher))
    if crc8(bytes([frame[0] & 0xFC]) + frame[1:9] + cipher) != frame[25]:
        raise ValueError("P2 frame CRC is invalid")
    return key

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--local-key", required=True, help="16 ASCII characters")
    ap.add_argument("--off")
    ap.add_argument("--on")
    ap.add_argument("--off-file", type=argparse.FileType("r"))
    ap.add_argument("--on-file", type=argparse.FileType("r"))
    args = ap.parse_args()
    if len(args.local_key.encode()) != 16:
        ap.error("--local-key must contain exactly 16 ASCII bytes")
    def source(inline, opened):
        if inline: return read_hex(inline)
        if opened: return read_hex(opened.read())
        raise ValueError("provide --off/--on or corresponding --*-file")
    off = extract(source(args.off, args.off_file))
    on = extract(source(args.on, args.on_file))
    off_key = recover(off, OFF, args.local_key.encode())
    on_key = recover(on, ON, args.local_key.encode())
    if off_key != on_key:
        raise ValueError("OFF and ON frames produced different beacon keys")
    print(f"beacon_key={off_key.hex()}")
    print(f"node_id=0x{int.from_bytes(off[3:5], 'big'):04x}")
    print(f"source_id=0x{int.from_bytes(off[1:3], 'big'):04x}")

if __name__ == "__main__":
    main()
