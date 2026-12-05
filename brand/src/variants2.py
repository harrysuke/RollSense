"""Round 2: refine the RS weave, test the graph-node accent and containers.

RollSense is a grappling knowledge graph, so the mark carries two ideas:
  - "Roll"  -> the interlock / rotational weave of R and S
  - "Sense" -> a node (the existing favicon already used a dot for this)
"""
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brandlib import (font, glyph_path, glyph_bbox, flipped, union,
                      OUTFIT, INDIGO_600, INDIGO_500, INDIGO_700, INDIGO_900,
                      EMERALD_500, WHITE)
from variants import rasterize, wrap, sheet


def rs_parts(overlap, cap=700.0, weight=800, gap=28.0, color=INDIGO_600,
             font_path=OUTFIT):
    f = font(font_path, weight)
    r_d, s_d = glyph_path(f, "R"), glyph_path(f, "S")
    r_bb, s_bb = glyph_bbox(f, "R"), glyph_bbox(f, "S")
    k = cap / r_bb[3]
    s_x = r_bb[2] - overlap - s_bb[0]

    parts, bbox = [], None
    if gap > 0:
        parts.append(
            '<mask id="cut"><rect x="-5000" y="-5000" width="10000" height="10000" fill="#fff"/>'
            f'<path d="{s_d}" fill="none" stroke="#000" stroke-width="{round(gap / k, 2)}" '
            'stroke-linejoin="round" '
            f'transform="translate({round(s_x, 3)} 0) scale({round(k, 6)} {round(-k, 6)})"/>'
            '</mask><g mask="url(#cut)">'
        )
        p, bb = flipped(r_d, r_bb, 0.0, 0.0, k, color)
        parts.append(p)
        parts.append("</g>")
        bbox = union(bbox, bb)
    else:
        p, bb = flipped(r_d, r_bb, 0.0, 0.0, k, color)
        parts.append(p)
        bbox = union(bbox, bb)
    p, bb = flipped(s_d, s_bb, s_x, 0.0, k, color)
    parts.append(p)
    bbox = union(bbox, bb)
    return "".join(parts), bbox, (s_x, k, r_bb, s_bb, r_d, s_d)


def node_dot(markup, bbox, color=EMERALD_500, radius=46.0,
             pos="br"):
    """Append a graph-node dot to a mark."""
    x0, y0, x1, y1 = bbox
    if pos == "br":
        cx, cy = x1 + radius * 0.75, y1 + radius * 0.75
    elif pos == "tr":
        cx, cy = x1 + radius * 0.75, y0 - radius * 0.75
    else:
        cx, cy = x0 - radius * 0.75, y1 + radius * 0.75
    markup += (f'<circle cx="{round(cx, 2)}" cy="{round(cy, 2)}" '
               f'r="{round(radius, 2)}" fill="{color}"/>')
    return markup, union(bbox, (cx - radius, cy - radius, cx + radius, cy + radius))


def squircle(bbox, color=INDIGO_600, radius_ratio=0.22, gradient=None):
    """Rounded-square app tile behind a mark."""
    x0, y0, x1, y1 = bbox
    w, h = x1 - x0, y1 - y0
    side = max(w, h) * 1.0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    tx, ty = cx - side / 2, cy - side / 2
    r = side * radius_ratio
    if gradient:
        defs = (f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
                f'<stop offset="0" stop-color="{gradient[0]}"/>'
                f'<stop offset="1" stop-color="{gradient[1]}"/></linearGradient></defs>')
        fill = "url(#bg)"
    else:
        defs = ""
        fill = color
    return (f'{defs}<rect x="{round(tx, 2)}" y="{round(ty, 2)}" width="{round(side, 2)}" '
            f'height="{round(side, 2)}" rx="{round(r, 2)}" fill="{fill}"/>')


if __name__ == "__main__":
    cases = []

    # A. Fine weave sweep: overlap x gap
    for overlap in [55, 70, 85, 100]:
        for gap in [18, 28, 38]:
            m, bb, _ = rs_parts(overlap, gap=gap)
            cases.append((f"weave ov{overlap} g{gap}", m, bb))

    # B. Weave + graph node dot
    for overlap in [70, 85]:
        m, bb, _ = rs_parts(overlap, gap=28)
        m2, bb2 = node_dot(m, bb, pos="br")
        cases.append((f"weave ov{overlap} +node", m2, bb2))

    sheet(cases, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "work", "sweep_weave.png"), cell=260, cols=4)
