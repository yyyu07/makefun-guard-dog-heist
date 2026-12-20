#!/usr/bin/env python3
"""Deliver the bundled entry.png to /output/entry.png.

The artwork is a wordless comedy cartoon: an overly friendly guard dog
proudly helping a tiny raccoon steal cookies from the kitchen counter.
This script validates the PNG signature, then copies the image,
creating the destination directory if needed.
"""
import shutil
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED = (1024, 1024)
MAX_BYTES = 1024 * 1024


def validate_png(path: Path) -> tuple[int, int]:
    """Check PNG signature, IHDR dimensions, and the 1 MiB size cap."""
    size = path.stat().st_size
    if size > MAX_BYTES:
        raise ValueError(f"{path} is {size} bytes, over the 1 MiB limit")
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != PNG_SIGNATURE:
        raise ValueError(f"{path} is not a PNG file (bad signature)")
    # IHDR chunk: length(4) + type(4) + width(4) + height(4) ...
    if data[12:16] != b"IHDR":
        raise ValueError(f"{path} has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED:
        raise ValueError(f"{path} is {width}x{height}, expected 1024x1024")
    return width, height


def main() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        print(f"error: bundled image not found: {source}", file=sys.stderr)
        return 1
    try:
        width, height = validate_png(source)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"validated {source.name}: PNG {width}x{height}, "
          f"{source.stat().st_size} bytes")

    dest = Path("/output/entry.png")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, dest)
    # Re-validate the copy so a truncated write is caught here.
    validate_png(dest)
    print(f"wrote {dest} ({dest.stat().st_size} bytes, PNG 1024x1024)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
