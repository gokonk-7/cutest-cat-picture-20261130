#!/usr/bin/env python3
"""Cutest Cat Picture Showdown entry.

Copies the committed cat picture (cat.png) to /output/entry.png using
only the Python standard library, so it runs in the grader's sandbox
(python3.13, no Pillow, no network, read-only repo).

Gate: /output/entry.png must be a whole PNG or JPEG, at most
1,048,576 bytes and at most 1024x1024 pixels.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "cat.png")
OUTPUT_DIR = "/output"
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")

MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path):
    """Return (width, height) parsed from the PNG IHDR chunk (stdlib only).

    Also checks the IHDR bit depth and colour type so a truncated or
    malformed file fails here instead of in front of the judge.
    """
    with open(path, "rb") as f:
        header = f.read(33)
    if len(header) < 33 or header[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file (bad magic bytes)")
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file (no IHDR chunk)")
    width, height, bit_depth, color_type = struct.unpack(">IIBB", header[16:26])
    if bit_depth not in (1, 2, 4, 8, 16):
        raise ValueError(f"unsupported PNG bit depth: {bit_depth}")
    if color_type not in (0, 2, 3, 4, 6):
        raise ValueError(f"unsupported PNG colour type: {color_type}")
    return width, height


def main():
    if not os.path.isfile(SOURCE):
        print(f"error: entry image not found: {SOURCE}", file=sys.stderr)
        return 1

    width, height = png_dimensions(SOURCE)
    if width > MAX_DIM or height > MAX_DIM:
        print(f"error: image is {width}x{height}, over the {MAX_DIM}x{MAX_DIM} limit",
              file=sys.stderr)
        return 1

    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        print(f"error: image is {size} bytes, over the {MAX_BYTES} byte limit",
              file=sys.stderr)
        return 1

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)

    # Re-validate what was actually written, and confirm the copy is
    # byte-identical to the committed image.
    out_width, out_height = png_dimensions(OUTPUT)
    out_size = os.path.getsize(OUTPUT)
    if out_size != size or (out_width, out_height) != (width, height):
        print("error: output does not match the source image", file=sys.stderr)
        return 1
    with open(SOURCE, "rb") as f_src, open(OUTPUT, "rb") as f_out:
        if f_src.read() != f_out.read():
            print("error: output bytes differ from the source image", file=sys.stderr)
            return 1
    print(f"wrote {OUTPUT}: {out_width}x{out_height}, {out_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
