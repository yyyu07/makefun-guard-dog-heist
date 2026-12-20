"""Deliver the guard-dog snack-heist artwork to /output/entry.png.

The artwork is the wordless 1024x1024 ``entry.png`` beside this script:
a golden retriever guard dog on lookout while a raccoon raids the
snack stash behind it. This program validates the image (real PNG,
exactly 1024x1024, at most one mebibyte), copies it to the output
directory, and confirms the copy matches the source size. Any failed
check aborts with a clear message and a non-zero exit status.
"""

from __future__ import annotations

import shutil
import struct
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SOURCE_PATH = SCRIPT_DIR / "entry.png"
OUTPUT_DIR = Path("/output")
TARGET_PATH = OUTPUT_DIR / "entry.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_SIZE_BYTES = 1_048_576
# Bytes before the IHDR data: signature (8) + chunk length (4) + "IHDR" (4).
IHDR_DATA_OFFSET = 16


def read_png_dimensions(path: Path) -> tuple[int, int]:
    """Return the (width, height) from the IHDR chunk, or raise
    ValueError if the file is truncated or not really a PNG."""
    with path.open("rb") as handle:
        header = handle.read(IHDR_DATA_OFFSET + 8)
    if len(header) < IHDR_DATA_OFFSET + 8:
        raise ValueError(f"{path} is too short to be a PNG file")
    if header[:8] != PNG_SIGNATURE:
        raise ValueError(f"{path} does not start with the PNG signature")
    if header[12:16] != b"IHDR":
        raise ValueError(f"{path} has no IHDR chunk after the signature")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def validate_source(path: Path) -> int:
    """Check every delivery requirement; return the size in bytes,
    or raise ValueError naming the first problem found."""
    if not path.is_file():
        raise ValueError(f"source image not found: {path}")
    size = path.stat().st_size
    if size > MAX_SIZE_BYTES:
        raise ValueError(f"{path} is {size} bytes, over the {MAX_SIZE_BYTES}-byte limit")
    width, height = read_png_dimensions(path)
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        raise ValueError(f"{path} is {width}x{height}, expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}")
    return size


def deliver(source: Path, target: Path) -> int:
    """Validate, copy to the target (creating its folder), and return
    the delivered size once it is confirmed equal to the source."""
    source_size = validate_source(source)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    delivered_size = target.stat().st_size
    if delivered_size != source_size:
        raise ValueError(
            f"delivered copy is {delivered_size} bytes, "
            f"but the source is {source_size} bytes"
        )
    return delivered_size


def main() -> int:
    """Validate entry.png, deliver it to /output, and report the result."""
    try:
        size = deliver(SOURCE_PATH, TARGET_PATH)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"Delivered entry.png to {TARGET_PATH}: {EXPECTED_WIDTH}x{EXPECTED_HEIGHT} PNG, {size} bytes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
