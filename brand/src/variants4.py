"""Round 4: refine the chosen weave, test tiles, typefaces, weights, sizes."""
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brandlib import (font, glyph_path, glyph_bbox, OUTFIT, MANROPE,
                      INDIGO_600, INDIGO_500, INDIGO_700, INDIGO_900,
                      EMERALD_500, WHITE)
from variants import rasterize
from mark import monogram, fit, squircle, lockup, document


def sheet(cases, path, cell=280, cols=4, bg="#ffffff"):
    """cases: list of (label, svg_string)."""
    imgs = []
    for label, svg in cases:
        tmp = os.path.join(os.path.dirname(path), "_c.png")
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


def tile_svg(inner, bbox, size=512, gradient=(INDIGO_600, INDIGO_500),
             pad_ratio=0.17, radius_ratio=0.235, letter_color=WHITE,
             gap=None, overlap=None):
    """Build a complete app-tile SVG with the mark fitted inside."""
    box = (0.0, 0.0, float(size), float(size))
    fitted = fit(inner, bbox, box, pad_ratio=pad_ratio)
    tile = squircle(box, gradient=gradient, radius_ratio=radius_ratio)
    return document(tile + fitted, (0, 0, size, size),
                    title="RollSense app icon")


if __name__ == "__main__":
    WORK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work")
    cases = []

    # A. Typeface comparison for the monogram
    for fp, nm in [(OUTFIT, "Outfit"), (MANROPE, "Manrope")]:
        mi, mb = monogram(font_path=fp, color=INDIGO_600)
        cases.append((f"{nm} weave", document(mi, mb, pad=40)))

    # B. Weight comparison (Outfit)
    for w in [600, 700, 800]:
        mi, mb = monogram(weight=w, color=INDIGO_600)
        cases.append((f"Outfit {w}", document(mi, mb, pad=40)))

    # C. Tile variants (fixed fitting)
    mi, mb = monogram(color=WHITE)
    cases.append(("tile grad pad17",
                  tile_svg(mi, mb, gradient=(INDIGO_600, INDIGO_500))))
    cases.append(("tile grad pad12",
                  tile_svg(mi, mb, gradient=(INDIGO_600, INDIGO_500),
                           pad_ratio=0.12)))
    mi2, mb2 = monogram(color=WHITE)
    cases.append(("tile flat indigo",
                  tile_svg(mi2, mb2, gradient=None, letter_color=WHITE)))
    mi3, mb3 = monogram(color=WHITE)
    cases.append(("tile flat deep",
                  tile_svg(mi3, mb3, gradient=None)))

    # D. Two-tone monogram: R indigo, S emerald-ish
    from brandlib import flipped, union
    from mark import rs_geometry, _markup
    rp, sp, k = rs_geometry(70, 700, 800, OUTFIT)
    r_d, r_bb, r_x = rp
    s_d, s_bb, s_x = sp
    parts = ['<mask id="w"><rect x="-6000" y="-6000" width="12000" height="12000" fill="#fff"/>'
             f'<path d="{s_d}" fill="none" stroke="#000" stroke-width="{round(28/k,3)}" '
             'stroke-linejoin="round" '
             f'transform="translate({round(s_x,3)} 0) scale({round(k,7)} {round(-k,7)})"/>'
             '</mask><g mask="url(#w)">']
    p, bb = flipped(r_d, r_bb, r_x, 0.0, k, INDIGO_600)
    parts.append(p); parts.append("</g>")
    p, bb2 = flipped(s_d, s_bb, s_x, 0.0, k, EMERALD_500)
    parts.append(p)
    bbox = union(bb, bb2)
    cases.append(("two-tone RS", document("".join(parts), bbox, pad=40)))

    # E. Lockup
    li, lb = lockup()
    cases.append(("lockup", document(li, lb, pad=30)))

    sheet(cases, os.path.join(WORK, "sweep_refine.png"), cell=280, cols=4)
