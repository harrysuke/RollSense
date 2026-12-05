"""Round 6: optimise the favicon for small sizes + verify the two-tone lockup.

At 16px the weave channel can turn to mush. This tests:
  - padding inside the tile
  - overlap tightness
  - a "solid" small-size variant (no weave gap, tighter overlap)
"""
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brandlib import (OUTFIT, MANROPE, INDIGO_600, INDIGO_500, INDIGO_900,
                      EMERALD_500, WHITE)
from variants import rasterize
from mark import monogram, fit, squircle, lockup, document, wordmark

WORK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work")


def icon_svg(overlap=70, gap=28, cap=700, pad_ratio=0.15, size=512,
              gradient=(INDIGO_600, INDIGO_500), radius_ratio=0.235,
              color=WHITE, weight=800):
    mi, mb = monogram(overlap=overlap, gap=gap, cap=cap, color=color,
                      weight=weight)
    box = (0.0, 0.0, float(size), float(size))
    return document(squircle(box, gradient=gradient, radius_ratio=radius_ratio)
                    + fit(mi, mb, box, pad_ratio=pad_ratio), box)


def small_grid(variants, sizes=(16, 20, 32), out_name="sweep_favicon.png"):
    """One row per variant, each rendered at true pixel sizes, on both themes."""
    lab_w = 190
    rows = []
    for label, svg in variants:
        tmp = os.path.join(WORK, "_ic.png")
        rasterize(svg, tmp, 512, bg="white")
        src = Image.open(tmp).convert("RGBA")
        strips = []
        for bg in (255, 15):
            im = Image.new("RGB", (sum(sizes) + 24 * len(sizes), max(sizes) + 16),
                           (bg, bg, bg) if bg == 255 else (15, 23, 42))
            x = 8
            for s in sizes:
                r = src.resize((s, s), Image.LANCZOS)
                im.paste(r, (x, 8), r)
                x += s + 24
            strips.append(im)
        rows.append((label, strips))

    row_h = max(s[0].height for _, s in rows) + 22
    out = Image.new("RGB", (lab_w + rows[0][1][0].width * 2 + 20,
                            row_h * len(rows)), "#ffffff")
    d = ImageDraw.Draw(out)
    for i, (label, strips) in enumerate(rows):
        y = i * row_h
        d.text((6, y + row_h // 2 - 6), label, fill="#0f172a")
        out.paste(strips[0], (lab_w, y))
        out.paste(strips[1], (lab_w + strips[0].width + 10, y))
    out.save(os.path.join(WORK, out_name))
    print("wrote", out_name, out.size)


if __name__ == "__main__":
    variants = [
        ("weave ov70 pad.15", icon_svg(overlap=70, gap=28, pad_ratio=0.15)),
        ("weave ov70 pad.11", icon_svg(overlap=70, gap=28, pad_ratio=0.11)),
        ("weave ov40 pad.15", icon_svg(overlap=40, gap=28, pad_ratio=0.15)),
        ("weave ov100 pad.13", icon_svg(overlap=100, gap=28, pad_ratio=0.13)),
        ("solid ov40 pad.15", icon_svg(overlap=40, gap=0, pad_ratio=0.15)),
        ("solid ov55 pad.13", icon_svg(overlap=55, gap=0, pad_ratio=0.13)),
        ("weave ov70 w800 pad.11", icon_svg(overlap=70, gap=28, pad_ratio=0.11)),
    ]
    small_grid(variants)
