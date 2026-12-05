"""Build the RollSense brand asset set.

Design decisions (each one verified by eye against rendered contact sheets):

  - Typeface: Outfit ExtraBold for the monogram. Its geometric R and S
    interlock cleanly; Manrope's wider S broke the ligature.
  - Wordmark: Manrope ExtraBold, matching the app's `font-display` stack
    (tailwind.config.ts -> fontFamily.display), so the logo and the running
    header render in the same typeface.
  - Weave: the S is drawn over the R with a knocked-out channel along its
    outline, so the two letters read as interlaced rather than colliding.
  - Tile: a 23.5% radius squircle in the app's brand gradient
    (#4f46e5 -> #6366f1), matching the existing brand tokens.
  - Everything ships as outlines - no font dependency at runtime.
"""
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brandlib import (OUTFIT, MANROPE, INDIGO_600, INDIGO_500, INDIGO_700,
                      INDIGO_900, EMERALD_500, WHITE)
from mark import monogram, fit, squircle, lockup, document, wordmark

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "out"))
os.makedirs(OUT, exist_ok=True)

# --- tuned values -------------------------------------------------------
OVERLAP = 70.0      # S slides left over the R
WEAVE = 36.0        # knockout channel (visible channel ~= half of this)
CAP = 700.0
TILE_PAD = 0.13
TILE_RADIUS = 0.235
WORD_CAP = 620.0
WORD_TRACK = -12.0
LOCKUP_GAP = 0.24


def write(name, content):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)
    print("  ", name, len(content), "bytes")
    return path


def icon_svg(size=512, color=WHITE, gradient=(INDIGO_600, INDIGO_500),
             radius_ratio=TILE_RADIUS, pad_ratio=TILE_PAD,
             overlap=OVERLAP, gap=WEAVE, flat=None, title=None, desc=None):
    """App tile: squircle background + fitted monogram."""
    mi, mb = monogram(overlap=overlap, gap=gap, cap=CAP, color=color)
    box = (0.0, 0.0, float(size), float(size))
    if flat:
        bg = squircle(box, fill=flat, radius_ratio=radius_ratio)
    else:
        bg = squircle(box, gradient=gradient, radius_ratio=radius_ratio)
    return document(bg + fit(mi, mb, box, pad_ratio=pad_ratio), box,
                    title=title, desc=desc)


def build():
    print("RollSense brand build")

    # --- mark (standalone, for light backgrounds) ---
    mi, mb = monogram(overlap=OVERLAP, gap=WEAVE, cap=CAP, color=INDIGO_600)
    write("logo-mark.svg", document(
        mi, mb, pad=24,
        title="RollSense",
        desc="RollSense RS monogram: interlocked R and S letterforms."))

    # --- mark, reversed for dark backgrounds ---
    mi_w, mb_w = monogram(overlap=OVERLAP, gap=WEAVE, cap=CAP, color=WHITE)
    write("logo-mark-light.svg", document(
        mi_w, mb_w, pad=24,
        title="RollSense",
        desc="RollSense RS monogram, reversed for dark backgrounds."))

    # --- horizontal lockup ---
    li, lb = lockup(mark_color=INDIGO_600, word_color=INDIGO_900,
                    gap_ratio=LOCKUP_GAP, word_cap=WORD_CAP,
                    tracking=WORD_TRACK, word_font=MANROPE)
    write("logo.svg", document(
        li, lb, pad=24,
        title="RollSense",
        desc="RollSense logo: RS monogram with the RollSense wordmark."))

    # --- horizontal lockup, reversed ---
    li_w, lb_w = lockup(mark_color=WHITE, word_color=WHITE,
                        gap_ratio=LOCKUP_GAP, word_cap=WORD_CAP,
                        tracking=WORD_TRACK, word_font=MANROPE)
    write("logo-light.svg", document(
        li_w, lb_w, pad=24,
        title="RollSense",
        desc="RollSense logo, reversed for dark backgrounds."))

    # --- stacked lockup (mark over wordmark) ---
    # In a stacked lockup the wordmark must be optically scaled to the mark's
    # width, otherwise "RollSense" reads far wider than the RS above it.
    mi, mb = monogram(overlap=OVERLAP, gap=WEAVE, cap=CAP, color=INDIGO_600)
    mark_w = mb[2] - mb[0]
    wi, wb = wordmark(cap=WORD_CAP, weight=800, tracking=WORD_TRACK,
                      color=INDIGO_900, font_path=MANROPE)
    word_w = wb[2] - wb[0]
    # The wordmark grows upward from its baseline, so its ink height is
    # baseline (wb[3]) minus cap top (wb[1]) -- both in final units.
    word_h = wb[3] - wb[1]
    target_w = mark_w * 0.94
    w_scale = target_w / word_w
    # Scale about the wordmark's own baseline origin, then centre it.
    wi = f'<g transform="scale({round(w_scale, 6)})">{wi}</g>'
    scaled_w = word_w * w_scale
    scaled_h = word_h * w_scale
    mark_cx = (mb[0] + mb[2]) / 2
    tx = mark_cx - scaled_w / 2 - wb[0] * w_scale
    stack_gap = 96.0
    # The wordmark grows upward from its baseline, so its baseline must sit
    # at least one cap-height below the mark's baseline to clear it.
    ty = scaled_h + stack_gap
    stacked = mi + f'<g transform="translate({round(tx, 3)} {round(ty, 3)})">{wi}</g>'
    s_bbox = (min(mb[0], tx + wb[0] * w_scale), mb[1],
              max(mb[2], tx + wb[2] * w_scale), ty + (wb[3] - wb[1]) * w_scale)
    write("logo-stacked.svg", document(
        stacked, s_bbox, pad=24,
        title="RollSense",
        desc="Stacked RollSense logo: RS monogram above the wordmark."))

    # --- favicon / app icon ---
    write("favicon.svg", icon_svg(
        size=512,
        title="RollSense",
        desc="RollSense app icon: RS monogram on an indigo squircle."))

    # A flat single-colour tile for platforms that flatten gradients.
    write("icon-flat.svg", icon_svg(size=512, flat=INDIGO_600))

    print("done")


if __name__ == "__main__":
    build()
