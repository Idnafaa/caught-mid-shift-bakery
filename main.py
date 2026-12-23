#!/usr/bin/env python3
# MIT - see LICENSE.
"""Night shift at the bakery, and the baker has whiskers.

One still image carries the whole entry: ovens lit, flour on the
counter, a cat in charge while the humans are away. The image
travels in this repository as picture.png; running this file
validates it and places an identical copy where the scorer
looks, as entry.png.

Gate, in plain terms: a complete PNG, square at 1024 pixels a
side, no heavier than one mebibyte. Anything else stops here
with a message instead of reaching the judge.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ARTWORK = ROOT / "picture.png"
SIDE = 1024
CEILING = 1024 * 1024
SIGNATURE = bytes([137, 80, 78, 71, 13, 10, 26, 10])


class GateError(RuntimeError):
    """Raised when the artwork would fail the sealed gate."""


def inspect(blob):
    """Return (width, height) after proving blob is a whole PNG."""
    if len(blob) > CEILING:
        raise GateError(f"{len(blob)} bytes exceeds the 1 MiB ceiling")
    if not blob.startswith(SIGNATURE):
        raise GateError("missing PNG signature")
    if blob[12:16] != b"IHDR":
        raise GateError("first chunk is not IHDR")
    if b"IEND" not in blob[-32:]:
        raise GateError("no IEND near the end; file looks truncated")
    return struct.unpack(">II", blob[16:24])


def load_artwork():
    data = ARTWORK.read_bytes()
    dims = inspect(data)
    if dims != (SIDE, SIDE):
        raise GateError(f"expected {SIDE}x{SIDE}, found {dims[0]}x{dims[1]}")
    return data


def destination():
    """Harness folder when offered, otherwise the fixed /output."""
    offered = os.getenv("MAKEFUN_OUTPUT_DIR") or os.getenv("OUTPUT_DIR")
    folder = Path(offered) if offered else Path("/output")
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "entry.png"


def main():
    payload = load_artwork()
    target = destination()
    target.write_bytes(payload)
    written = target.read_bytes()
    if hashlib.sha256(written).digest() != hashlib.sha256(payload).digest():
        raise GateError("written entry differs from picture.png")
    print(f"entry.png ready: {SIDE}x{SIDE}, {len(payload)} bytes -> {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
