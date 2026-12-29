#!/usr/bin/env python3
"""One image: innocent cat beside a wrecked sofa, oven mitts full of stuffing.

Writes the bundled JPEG to /output/entry.png after validating the official
caps: PNG/JPEG, at most 1024x1024 pixels and at most 1 MiB.
"""
import os
import struct
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.jpg")


def jpeg_size(data):
    """Return (width, height) from the JPEG SOF0/SOF2 marker."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("source is not a JPEG")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + length
    raise ValueError("no SOF marker found")


def main():
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    width, height = jpeg_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(f"image too large: {width}x{height}")
    if len(data) > MAX_BYTES:
        raise SystemExit(f"image too heavy: {len(data)} bytes")
    out_dir = "/output" if os.path.isdir("/output") else os.path.join(HERE, "output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    tmp_path = out_path + ".tmp"
    with open(tmp_path, "wb") as fh:
        fh.write(data)
    os.replace(tmp_path, out_path)
    written = os.path.getsize(out_path)
    if written != len(data):
        raise SystemExit(f"short write: {written} != {len(data)}")
    print(f"wrote {out_path} {width}x{height} {written} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
