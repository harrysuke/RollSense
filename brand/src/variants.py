"""Variant exploration for the RollSense RS monogram.

Builds candidate lockups from real typeface outlines and renders a contact
sheet so the interlock can be judged by eye instead of guessed at.

Concept: RollSense is a grappling knowledge graph. The mark is an "RS"
ligature where the R's bowl and the S's spine share a stroke, and the R's leg
sweeps into an arc that reads as a trajectory/roll path -- the graph edge.
"""
import os
import sys
import subprocess
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brandlib import (font, glyph_path, glyph_bbox, text_path, text_bbox,
                      flipped, union, OUTFIT, MANROPE,
                      INDIGO_600, INDIGO_500, INDIGO_700, EMERALD_500, WHITE)

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "work")
os.makedirs(WORK, exist_ok=True)
RASTER = os.path.join(HERE, "raster.js")


def rasterize(svg, out_png, width, bg="white"):
    tmp = os.path.join(WORK, "_tmp.svg")
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(svg)
    subprocess.run(["node", RASTER, tmp, out_png, str(width), bg], check=True,
                   stdout=subprocess.DEVNULL)
    return out_png


def rs_lockup(overlap=90.0, cap=700.0, weight=800, interlock=True,
              gap=30.0, color=INDIGO_600, font_path=OUTFIT):
    """Return (svg_markup, bbox) for an RS ligature.

    R and S come from one typeface master at one size, sharing a scale factor
    and a baseline. `overlap` slides the S leftward into the R.
    """
    f = font(font_path, weight)
    r_d, s_d = glyph_path(f, "R"), glyph_path(f, "S")
    r_bb, s_bb = glyph_bbox(f, "R"), glyph_bbox(f, "S")

    k = cap / r_bb[3]                 # scale so R cap height == cap
    r_x = 0.0
    s_x = r_bb[2] - overlap - s_bb[0]  # slide S left to overlap the R

    parts, bbox = [], None
    if interlock and gap > 0:
        # Knock a channel out of the R along the S outline, so the S reads as
        # passing over the R rather than colliding with it.
        cut_id = "cut1"
        parts.append(
            f'<mask id="{cut_id}">'
            f'<rect x="-5000" y="-5000" width="10000" height="10000" fill="#fff"/>'
            f'<path d="{s_d}" fill="none" stroke="#000" '
            f'stroke-width="{round(gap / k, 2)}" stroke-linejoin="round" '
            f'transform="translate({round(s_x, 3)} 0) '
            f'scale({round(k, 6)} {round(-k, 6)})"/></mask>'
        )
        parts.append(f'<g mask="url(#{cut_id})">')
        p, bb = flipped(r_d, r_bb, r_x, 0.0, k, color)
        parts.append(p)
        parts.append("</g>")
        bbox = union(bbox, bb)
    else:
        p, bb = flipped(r_d, r_bb, r_x, 0.0, k, color)
        parts.append(p)
        bbox = union(bbox, bb)

    p, bb = flipped(s_d, s_bb, s_x, 0.0, k, color)
    parts.append(p)
    bbox = union(bbox, bb)
    return "".join(parts), bbox


def wrap(inner, bbox, pad=40, bg="#ffffff", extra_defs=""):
    x0, y0, x1, y1 = bbox
    w, h = x1 - x0, y1 - y0
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="{round(x0 - pad, 2)} {round(y0 - pad, 2)} '
        f'{round(w + pad * 2, 2)} {round(h + pad * 2, 2)}">'
        f"{extra_defs}"
        f'<rect x="{round(x0 - pad, 2)}" y="{round(y0 - pad, 2)}" '
        f'width="{round(w + pad * 2, 2)}" height="{round(h + pad * 2, 2)}" fill="{bg}"/>'
        f"{inner}</svg>"
    )


def sheet(cases, path, cell=280, cols=4, bg="#ffffff"):
    imgs = []
    for label, inner, bbox in cases:
        svg = wrap(inner, bbox, pad=40, bg=bg)
        png = os.path.join(WORK, "cell.png")
        rasterize(svg, png, cell, bg=bg)
        imgs.append((label, Image.open(png).convert("RGB")))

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


if __name__ == "__main__":
    cases = []
    for overlap in [40, 90, 140, 190, 240]:
        for gap in [0, 28, 48]:
            inner, bb = rs_lockup(overlap=overlap, gap=gap)
            cases.append((f"ov{overlap} gap{gap}", inner, bb))
    sheet(cases, os.path.join(WORK, "sweep_overlap.png"))
