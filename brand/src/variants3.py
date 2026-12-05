"""Round 3: concept exploration for the RollSense RS mark.

Ideas under test:
  A  Weave            - S crosses in front of the R (baseline of the identity)
  B  Trajectory       - the R's leg continues into a swept curve ending in a node
  C  Orbit            - a ring wraps the letters (the "roll")
  D  Counter node     - a node sits in the R's bowl counter ("sense")
  E  Tile             - the mark in a squircle app tile
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brandlib import (font, glyph_path, glyph_bbox, flipped, union,
                      OUTFIT, INDIGO_600, INDIGO_500, INDIGO_700, INDIGO_900,
                      EMERALD_500, WHITE)
from variants import rasterize, wrap, sheet
from variants2 import rs_parts, node_dot, squircle


def r_leg_foot(overlap=70, cap=700.0, weight=800):
    """Bottom-right terminal of the R's diagonal leg, in final coords."""
    f = font(OUTFIT, weight)
    r_d = glyph_path(f, "R")
    r_bb = glyph_bbox(f, "R")
    k = cap / r_bb[3]
    # The R leg foot is the right-most point that still sits on the baseline.
    # Approximate from the outline: right edge of the glyph at y ~= 0.
    return r_bb[2] * k, 0.0, k, r_bb, r_d


def trajectory(markup, bbox, color=EMERALD_500, node_r=44.0,
               dip=120.0, rise=520.0, sweep_out=340.0, stroke_w=34.0):
    """Add a swept trajectory curve from under the R to a terminal node."""
    x0, y0, x1, y1 = bbox
    start_x, start_y = x0 + (x1 - x0) * 0.30, y1 + 6.0
    # cubic: out and down, then across and up to the node
    c1x, c1y = start_x + sweep_out * 0.45, start_y + dip
    c2x, c2y = start_x + sweep_out * 0.80, y1 + dip * 0.35
    end_x, end_y = start_x + sweep_out, y1 - rise
    d = (f"M {round(start_x, 2)} {round(start_y, 2)} "
         f"C {round(c1x, 2)} {round(c1y, 2)}, {round(c2x, 2)} {round(c2y, 2)}, "
         f"{round(end_x, 2)} {round(end_y, 2)}")
    markup += (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{stroke_w}" '
               f'stroke-linecap="round"/>')
    markup += (f'<circle cx="{round(end_x, 2)}" cy="{round(end_y, 2)}" '
               f'r="{round(node_r, 2)}" fill="{color}"/>')
    return markup, union(bbox, (end_x - node_r, end_y - node_r,
                                 end_x + node_r, end_y + node_r))


def orbit(markup, bbox, color=INDIGO_600, width=30.0, gap_deg=54):
    """A broken ring around the letters - the 'roll'."""
    import math
    x0, y0, x1, y1 = bbox
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = (max(x1 - x0, y1 - y0) / 2) + width * 1.55
    a0 = math.radians(-90 + gap_deg / 2)
    a1 = math.radians(270 - gap_deg / 2)
    sx, sy = cx + r * math.cos(a0), cy + r * math.sin(a0)
    ex, ey = cx + r * math.cos(a1), cy + r * math.sin(a1)
    large = 0
    sweep = 1
    markup += (f'<path d="M {round(sx, 2)} {round(sy, 2)} '
               f'A {round(r, 2)} {round(r, 2)} 0 {large} {sweep} '
               f'{round(ex, 2)} {round(ey, 2)}" fill="none" stroke="{color}" '
               f'stroke-width="{width}" stroke-linecap="round"/>')
    return markup, union(bbox, (cx - r - width, cy - r - width,
                                 cx + r + width, cy + r + width))


if __name__ == "__main__":
    cases = []

    # A. baseline weave
    m, bb, _ = rs_parts(70, gap=28)
    cases.append(("A weave", m, bb))

    # B. weave + trajectory
    m, bb, _ = rs_parts(70, gap=28)
    m2, bb2 = trajectory(m, bb)
    cases.append(("B trajectory", m2, bb2))

    # C. weave + orbit
    m, bb, _ = rs_parts(70, gap=28)
    m2, bb2 = orbit(m, bb)
    cases.append(("C orbit", m2, bb2))

    # D. weave + orbit + node on the orbit
    m, bb, _ = rs_parts(70, gap=28)
    m2, bb2 = orbit(m, bb)
    import math
    x0, y0, x1, y1 = bb2
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = (max(x1 - x0, y1 - y0) / 2)
    m2 += (f'<circle cx="{round(cx + r * math.cos(math.radians(70)), 2)}" '
           f'cy="{round(cy + r * math.sin(math.radians(70)), 2)}" r="46" '
           f'fill="{EMERALD_500}"/>')
    cases.append(("D orbit+node", m2, bb2))

    # E. squircle tile with weave (white letters)
    m, bb, _ = rs_parts(70, gap=28, color=WHITE)
    tile = squircle(bb, gradient=(INDIGO_600, INDIGO_500))
    cases.append(("E tile", tile + m, bb))

    # F. square tile, no gradient, like the current favicon
    m, bb, _ = rs_parts(70, gap=28, color=WHITE)
    tile = squircle(bb, color=INDIGO_600, radius_ratio=0.24)
    cases.append(("F tile flat", tile + m, bb))

    sheet(cases, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "work", "sweep_concepts.png"), cell=300, cols=3)
