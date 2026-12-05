"""Shared helpers for building RollSense brand geometry.

Glyph outlines are taken from real typeface masters (fontTools) so the letter
forms are professionally drawn, then positioned with explicit optical control
rather than relying on font kerning.

Coordinate convention: every builder returns markup plus a bbox in FINAL SVG
user units (y-down, origin top-left) so callers can compose a correct viewBox.
"""
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUTFIT = os.path.join(HERE, "Outfit-var.ttf")
MANROPE = os.path.join(HERE, "Manrope-var.ttf")

# RollSense palette, mapped onto the app's existing Tailwind tokens.
INDIGO_600 = "#4f46e5"   # brand-600
INDIGO_500 = "#6366f1"   # brand-500
INDIGO_700 = "#4338ca"   # brand-700
INDIGO_900 = "#312e81"   # brand-900
EMERALD_500 = "#10b981"  # emerald-500
INK_900 = "#0f172a"      # ink-900
INK_400 = "#94a3b8"      # ink-400
WHITE = "#ffffff"


def font(path, wght=800):
    f = TTFont(path)
    if "fvar" in f:
        f = instancer.instantiateVariableFont(
            f, {"wght": wght}, inplace=False, updateFontNames=False
        )
    return f


def glyph_path(f, ch):
    """SVG path data for one character, in font units (y-up)."""
    gs = f.getGlyphSet()
    pen = SVGPathPen(gs, ntos=lambda v: f"{round(v, 2):g}")
    gs[f.getBestCmap()[ord(ch)]].draw(pen)
    return pen.getCommands()


def glyph_bbox(f, ch):
    gs = f.getGlyphSet()
    bp = BoundsPen(gs)
    gs[f.getBestCmap()[ord(ch)]].draw(bp)
    return bp.bounds


def advance(f, ch):
    return f["hmtx"][f.getBestCmap()[ord(ch)]][0]


def text_path(f, s, tracking=0.0):
    """SVG path data for a string laid out on advance widths.

    `tracking` is extra letterspacing in font units, applied after each glyph.
    Returns (d, advance_total).
    """
    parts, x = [], 0.0
    for ch in s:
        if ch == " ":
            x += advance(f, ch) + tracking
            continue
        pen = SVGPathPen(f.getGlyphSet(), ntos=lambda v: f"{round(v, 2):g}")
        tpen = TransformPen(pen, Transform(1, 0, 0, 1, x, 0))
        f.getGlyphSet()[f.getBestCmap()[ord(ch)]].draw(tpen)
        parts.append(pen.getCommands())
        x += advance(f, ch) + tracking
    return " ".join(parts), x


def text_bbox(f, s, tracking=0.0):
    """Union bbox of a laid-out string, in font units (y-up)."""
    x0 = y0 = 1e9
    x1 = y1 = -1e9
    for ch in s:
        if ch == " ":
            continue
        bb = glyph_bbox(f, ch)
        off = 0.0
        # recompute the offset of this glyph from the advance walk
        for c in s[: s.index(ch)]:
            off += advance(f, c) + tracking
        x0 = min(x0, off + bb[0])
        x1 = max(x1, off + bb[2])
        y0 = min(y0, bb[1])
        y1 = max(y1, bb[3])
    return (x0, y0, x1, y1)


def flipped(path_d, bbox, tx, ty, scale, fill, extra=""):
    """Emit a glyph path flipped into y-down space.

    Font units are y-up; the transform flips y and scales, so the baseline
    lands at ty and the cap height extends upward (negative y).
    """
    x0, y0, x1, y1 = bbox
    fx0, fy0 = tx + x0 * scale, ty - y1 * scale
    fx1, fy1 = tx + x1 * scale, ty - y0 * scale
    return (
        f'<path d="{path_d}" fill="{fill}" {extra} '
        f'transform="translate({round(tx, 3)} {round(ty, 3)}) '
        f'scale({round(scale, 6)} {round(-scale, 6)})"/>'
    ), (fx0, fy0, fx1, fy1)


def union(a, b):
    if a is None:
        return b
    if b is None:
        return a
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
