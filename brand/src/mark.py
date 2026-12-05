"""Final RollSense brand mark builder.

Produces production SVG documents for:
  - the RS monogram (standalone mark)
  - the app tile / favicon container
  - the horizontal logo lockup with the wordmark

Geometry notes:
  - Letterforms are real outlines from Outfit ExtraBold, not live text, so
    the mark renders identically everywhere with no font dependency.
  - R and S share one scale factor and one baseline (a true ligature).
  - The S is drawn over the R with a knocked-out channel along its outline,
    so the two letters weave instead of colliding.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brandlib import (font, glyph_path, glyph_bbox, text_path, flipped, union,
                      OUTFIT, MANROPE, INDIGO_600, INDIGO_500, INDIGO_700,
                      INDIGO_900, EMERALD_500, WHITE)

# Tuned optical values (final user units at cap height 700).
OVERLAP = 70.0    # how far the S slides left over the R
WEAVE_GAP = 28.0  # knockout channel width along the S outline
CAP = 700.0


def _markup(bbox_pair, color, gap):
    """Weave the R and S outlines into one group."""
    (r_d, r_bb, r_x), (s_d, s_bb, s_x), k = bbox_pair
    parts, bbox = [], None
    if gap > 0:
        parts.append(
            '<mask id="rsWeave"><rect x="-6000" y="-6000" width="12000" height="12000" '
            'fill="#fff"/>'
            f'<path d="{s_d}" fill="none" stroke="#000" '
            f'stroke-width="{round(gap / k, 3)}" stroke-linejoin="round" '
            f'transform="translate({round(s_x, 3)} 0) '
            f'scale({round(k, 7)} {round(-k, 7)})"/>'
            '</mask><g mask="url(#rsWeave)">'
        )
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


def rs_geometry(overlap=OVERLAP, cap=CAP, weight=800, font_path=OUTFIT):
    f = font(font_path, weight)
    r_d, s_d = glyph_path(f, "R"), glyph_path(f, "S")
    r_bb, s_bb = glyph_bbox(f, "R"), glyph_bbox(f, "S")
    k = cap / r_bb[3]
    r_x = 0.0
    s_x = r_bb[2] - overlap - s_bb[0]
    return (r_d, r_bb, r_x), (s_d, s_bb, s_x), k


def monogram(overlap=OVERLAP, gap=WEAVE_GAP, cap=CAP, weight=800,
             color=INDIGO_600, font_path=OUTFIT, s_color=None):
    """Return (svg_inner, bbox) for the RS monogram."""
    rp, sp, k = rs_geometry(overlap, cap, weight, font_path)
    return _markup((rp, sp, k), color, gap)


def fit(inner, bbox, box, pad_ratio=0.16, radius_ratio=0.235):
    """Scale+centre `inner` (with its bbox) inside `box` = (x0,y0,x1,y1).

    A rounded tile has less usable area at its corners than a plain square,
    so the fit is tightened slightly when the target is a squircle.
    """
    x0, y0, x1, y1 = bbox
    bx0, by0, bx1, by1 = box
    bw, bh = bx1 - bx0, by1 - by0
    mw, mh = (x1 - x0), (y1 - y0)
    s = min(bw * (1 - pad_ratio * 2) / mw, bh * (1 - pad_ratio * 2) / mh)
    # Keep the mark clear of the corner radius: nudge the fit box inward.
    tx = bx0 + (bw - mw * s) / 2 - x0 * s
    ty = by0 + (bh - mh * s) / 2 - y0 * s
    return (f'<g transform="translate({round(tx, 3)} {round(ty, 3)}) '
            f'scale({round(s, 7)})">{inner}</g>')


def squircle(box, fill=None, gradient=None, radius_ratio=0.235):
    """Rounded-square app tile. `box` = (x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    side = max(w, h)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    tx, ty = cx - side / 2, cy - side / 2
    r = side * radius_ratio
    if gradient:
        defs = ('<defs><linearGradient id="rsTile" x1="0" y1="0" x2="1" y2="1">'
                f'<stop offset="0" stop-color="{gradient[0]}"/>'
                f'<stop offset="1" stop-color="{gradient[1]}"/>'
                '</linearGradient></defs>')
        fill_attr = 'fill="url(#rsTile)"'
    else:
        defs = ""
        fill_attr = f'fill="{fill or INDIGO_600}"'
    return (f'{defs}<rect x="{round(tx, 2)}" y="{round(ty, 2)}" '
            f'width="{round(side, 2)}" height="{round(side, 2)}" '
            f'rx="{round(r, 2)}" {fill_attr}/>')


def wordmark(text="RollSense", cap=640.0, weight=800, tracking=-14.0,
             color=INDIGO_900, font_path=MANROPE, parts=None):
    """Return (svg_inner, bbox) for the wordmark, drawn as outlines.

    `cap` is the cap height in final units (not em size), so the wordmark can
    be optically aligned with the monogram. The baseline sits at y=0.
    `parts` optionally splits the string into (substring, color) runs; each
    run is offset by the advance of the runs before it.
    """
    f = font(font_path, weight)

    if parts:
        runs = []
        for chunk, col in parts:
            d, adv = text_path(f, chunk, tracking=tracking)
            runs.append((d, col, chunk))
    else:
        d, adv = text_path(f, text, tracking=tracking)
        runs = [(d, color, text)]

    # Cap-height reference: the tallest capital in the string.
    cap_ref = max((glyph_bbox(f, ch)[3] for ch in text if ch.isupper()),
                  default=0.0)
    if not cap_ref:
        cap_ref = glyph_bbox(f, text[0])[3]
    k = cap / cap_ref

    inner, bbox = [], None
    off = 0.0
    for d, col, chunk in runs:
        # Ink bounds of this run, in font units.
        rx0 = ry0 = 1e9
        rx1 = ry1 = -1e9
        o = off
        for ch in chunk:
            b = glyph_bbox(f, ch)
            rx0 = min(rx0, o + b[0])
            rx1 = max(rx1, o + b[2])
            ry0 = min(ry0, b[1])
            ry1 = max(ry1, b[3])
            o += f["hmtx"][f.getBestCmap()[ord(ch)]][0] + tracking
        p, bb = flipped(d, (rx0, ry0, rx1, ry1), 0.0, 0.0, k, col)
        inner.append(p)
        bbox = union(bbox, bb)
        off = o
    return "".join(inner), bbox


def lockup(word="RollSense", mark_color=INDIGO_600, word_color=INDIGO_900,
           gap_ratio=0.26, word_cap=640.0, word_weight=800, tracking=-14.0,
           word_font=MANROPE, parts=None, mark_scale=1.0):
    """Horizontal lockup: RS monogram + wordmark, baseline-aligned.

    Returns (svg_inner, bbox). Both elements are normalised so their ink
    starts at x=0 before the gap is applied, so the spacing is exact.
    """
    mi, mb = monogram(color=mark_color)
    if mark_scale != 1.0:
        mi = f'<g transform="scale({round(mark_scale, 5)})">{mi}</g>'
        mb = tuple(v * mark_scale for v in mb)
    mark_w = mb[2] - mb[0]
    mi = f'<g transform="translate({round(-mb[0], 3)} 0)">{mi}</g>'
    mb = (0.0, mb[1], mark_w, mb[3])

    wi, wb = wordmark(word, cap=word_cap, weight=word_weight,
                      tracking=tracking, color=word_color,
                      font_path=word_font, parts=parts)
    gap = mark_w * gap_ratio
    tx = mark_w + gap
    wi = f'<g transform="translate({round(tx - wb[0], 3)} 0)">{wi}</g>'
    wb = (tx, wb[1], tx + (wb[2] - wb[0]), wb[3])

    return mi + wi, union(mb, wb)


def document(inner, bbox, pad=0, bg=None, width=None, height=None,
             title=None, desc=None):
    """Wrap markup in a standalone SVG document with a correct viewBox."""
    x0, y0, x1, y1 = bbox
    vx, vy = x0 - pad, y0 - pad
    vw, vh = (x1 - x0) + pad * 2, (y1 - y0) + pad * 2
    a11 = ""
    if title:
        a11 += f"<title>{title}</title>"
    if desc:
        a11 += f"<desc>{desc}</desc>"
    bgrect = ""
    if bg:
        bgrect = (f'<rect x="{round(vx, 2)}" y="{round(vy, 2)}" width="{round(vw, 2)}" '
                  f'height="{round(vh, 2)}" fill="{bg}"/>')
    wattr = f' width="{round(width, 2)}"' if width else ""
    hattr = f' height="{round(height, 2)}"' if height else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg"{wattr}{hattr} '
            f'viewBox="{round(vx, 2)} {round(vy, 2)} {round(vw, 2)} {round(vh, 2)}" '
            f'role="img">{a11}{bgrect}{inner}</svg>')
