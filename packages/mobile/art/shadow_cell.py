"""Draw the one contact-shadow cell the whole game shares.

WHY THIS IS GENERATED AND NOT PAINTED
A shadow is not a picture of a thing, it is the absence of light under a thing. Painting one by hand
would give it a favourite edge and a wobble, and then every sprite in the game would be standing on the
same wobbly hand-drawn smudge. An ellipse with a dithered rim is exactly what is wanted, it is three
lines of maths, and it can be redrawn at any size later without anybody being precious about the
original.

WHAT IT LOOKS LIKE
A white ellipse on transparency, filling the width of the cell and sitting on its bottom edge, with two
dither steps at the rim instead of a hard edge. White on purpose: the game multiplies a tint over it, so
the sheet stores the shape and the caller supplies the darkness. Nothing here has a colour of its own.

WHERE IT GOES
`art/shadows/icon-01.png`, which the packer picks up like any other finished cell, so it lands on the
same sheet as everything else and costs no extra draw call. Run this, then repack:

    python3 packages/mobile/art/shadow_cell.py
    cd packages/mobile && python3 art/pack.py ../../art assets

Pure Python on purpose — no Pillow, no numpy, no virtualenv — because a file that can only be regenerated
on one machine is a file that will one day be lost.
"""

from __future__ import annotations

import os
import struct
import zlib

CELL = 32
# Centre and radii in cell pixels. The ellipse's lowest point is row 31, so the packed frame's default
# bottom-centre pivot puts the shadow's bottom edge exactly on the feet of whatever casts it.
CX = CELL / 2 - 0.5
CY = CELL - 9.5
RX = CELL / 2 - 0.75
RY = 8.5

# Alpha at each distance band, outside in. Dithered, not softened: this is pixel art.
BANDS = ((1.0, 255), (1.18, 176), (1.42, 96))


def pixel(x: int, y: int) -> int:
    dx = (x - CX) / RX
    dy = (y - CY) / RY
    d = dx * dx + dy * dy
    for limit, alpha in BANDS:
        if d <= limit:
            # A checkerboard in the outer band is what keeps the rim from looking like a vector circle.
            if alpha < 255 and (x + y) & 1:
                continue
            return alpha
    return 0


def png_bytes(rows: list[bytearray]) -> bytes:
    raw = b"".join(b"\x00" + bytes(row) for row in rows)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    header = struct.pack(">IIBBBBB", CELL, CELL, 8, 6, 0, 0, 0)  # 8-bit RGBA
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    # packages/mobile/art -> packages/mobile -> packages -> the repository root, which is where `art/` lives.
    art_root = os.path.dirname(os.path.dirname(os.path.dirname(here)))
    out_dir = os.path.join(art_root, "art", "shadows")
    os.makedirs(out_dir, exist_ok=True)

    rows: list[bytearray] = []
    lit = 0
    for y in range(CELL):
        row = bytearray()
        for x in range(CELL):
            alpha = pixel(x, y)
            if alpha:
                lit += 1
            row += bytes((255, 255, 255, alpha))
        rows.append(row)

    path = os.path.join(out_dir, "icon-01.png")
    with open(path, "wb") as handle:
        handle.write(png_bytes(rows))

    print("wrote %s — %d lit pixels of %d" % (path, lit, CELL * CELL))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
