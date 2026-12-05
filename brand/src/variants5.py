"""Round 5: lockup fix verification, wordmark styling, small-size legibility."""
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brandlib import (OUTFIT, MANROPE, INDIGO_600, INDIGO_500, INDIGO_700,
                      INDIGO_900, EMERALD_500, WHITE)
from variants import rasterize
from mark import monogram, fit, squircle, lockup, document, wordmark

WORK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work")


def sheet(cases, path, cell=280, cols=4, bg="#ffffff"):
    imgs = []
    for label, svg in cases:
        tmp = os.path.join(os.path.dirname(path), "_c5.png")
        rasterize(svg, tmp, cell, bg=bg)
        imgs.append((label, Image.open(tmp).convert("RGB")))
    rows = (len(imgs) + cols - 1) // cols
    lab_h = 24
    out = Image.new("RGB", (cols * cell, rows * (cell + lab_h)), "#ffffff")
    d = ImageDraw.Draw(out)
    for i, (label, im) in enumerate(imgs):
        x = (i % cols) * cell
        y = (i // cols) * (cell + lab_h)
        out.paste(im, (x, y))
        d.text((x + 8, y + cell + 6), label, fill="#0f172a")
    out.save(path)
    print("wrote", path, out.size)


def small_row(sizes=(16, 32, 48, 64)):
    """Render the icon at true favicon sizes on a light and dark strip."""
    mi, mb = monogram(color=WHITE)
    box = (0.0, 0.0, 512.0, 512.0)
    tile = squircle(box, gradient=(INDIGO_600, INDIGO_500))
    svg = document(tile + fit(mi, mb, box, pad_ratio=0.15), box)

    tmp = os.path.join(WORK, "_icon.png")
    rasterize(svg, tmp, 512, bg="white")
    src = Image.open(tmp).convert("RGBA")

    strip_w = sum(sizes) + 20 * len(sizes)
    out = Image.new("RGB", (strip_w + 220, 120), "#ffffff")
    d = ImageDraw.Draw(out)
    # dark strip on the right
    d.rectangle([strip_w, 0, strip_w + 220, 120], fill="#0f172a")
    x = 6
    for s in sizes:
        im = src.resize((s, s), Image.LANCZOS)
        out.paste(im, (x, 30), im)
        d.text((x, 14), f"{s}", fill="#0f172a")
        x += s + 20
    x = strip_w + 14
    for s in sizes:
        im = src.resize((s, s), Image.LANCZOS)
        out.paste(im, (x, 30), im)
        d.text((x, 14), f"{s}", fill="#ffffff")
        x += s + 20
    out.save(os.path.join(WORK, "sweep_small.png"))
    print("wrote small sizes")


if __name__ == "__main__":
    cases = []

    # A. Lockup variants
    li, lb = lockup(word_font=MANROPE)
    cases.append(("lockup Manrope", document(li, lb, pad=24)))

    li, lb = lockup(word_font=OUTFIT)
    cases.append(("lockup Outfit", document(li, lb, pad=24)))

    li, lb = lockup(parts=[("Roll", INDIGO_900), ("Sense", INDIGO_600)],
                    word_font=MANROPE)
    cases.append(("lockup 2-tone", document(li, lb, pad=24)))

    li, lb = lockup(gap_ratio=0.16)
    cases.append(("lockup gap .16", document(li, lb, pad=24)))

    li, lb = lockup(gap_ratio=0.36)
    cases.append(("lockup gap .36", document(li, lb, pad=24)))

    # B. Wordmark-only variants
    wi, wb = wordmark(font_path=MANROPE, cap=640)
    cases.append(("wordmark Manrope", document(wi, wb, pad=24)))
    wi, wb = wordmark(font_path=OUTFIT, cap=640)
    cases.append(("wordmark Outfit", document(wi, wb, pad=24)))
    wi, wb = wordmark(font_path=MANROPE, cap=640, weight=700)
    cases.append(("wordmark M700", document(wi, wb, pad=24)))

    # C. Monogram + tagline lockup (stacked)
    mi, mb = monogram(color=INDIGO_600)
    cases.append(("monogram solo", document(mi, mb, pad=40)))

    sheet(cases, os.path.join(WORK, "sweep_lockup.png"), cell=280, cols=3)
    small_row()
