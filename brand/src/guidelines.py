"""Render a brand guidelines sheet (PNG) showing the full RollSense identity."""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brandlib import (OUTFIT, MANROPE, INDIGO_600, INDIGO_500, INDIGO_700,
                      INDIGO_900, EMERALD_500, WHITE, INK_900, INK_400)
from mark import monogram, fit, squircle, lockup, document, wordmark
from variants import rasterize

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "out"))
WORK = os.path.join(HERE, "work")
os.makedirs(WORK, exist_ok=True)

INK_700 = "#334155"
INK_200 = "#e2e8f0"
INK_50 = "#f8fafc"


def font(size, bold=False):
    for name in (("segoeuib.ttf", "seguisb.ttf") if bold else ("segoeui.ttf",)):
        path = os.path.join("C:/Windows/Fonts", name)
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def svg_png(svg, width):
    tmp = os.path.join(WORK, "_gl.png")
    rasterize(svg, tmp, width, bg="white")
    return Image.open(tmp).convert("RGBA")


def main():
    W, H = 1600, 2100
    sheet = Image.new("RGB", (W, H), "#ffffff")
    d = ImageDraw.Draw(sheet)

    f_title = font(46, bold=True)
    f_h2 = font(28, bold=True)
    f_body = font(19)
    f_small = font(15)
    f_tiny = font(13)

    y = 60

    # --- header ---
    d.text((80, y), "RollSense", font=f_title, fill=INK_900)
    d.text((80, y + 58), "Brand identity — RS monogram, favicon and logo",
           font=f_body, fill=INK_700)
    d.text((80, y + 86), "Brand kit v1.0 · 5 December 2026",
           font=f_small, fill=INK_400)
    y += 140
    d.line([(80, y), (W - 80, y)], fill=INK_200, width=2)
    y += 40

    # --- primary lockup ---
    d.text((80, y), "Primary lockup", font=f_h2, fill=INK_900)
    y += 46
    li, lb = lockup(mark_color=INDIGO_600, word_color=INDIGO_900)
    img = svg_png(document(li, lb, pad=20), 900)
    sheet.paste(img, (80, y), img)
    d.text((80, y + 200), "Horizontal lockup. RS monogram + RollSense wordmark.",
           font=f_small, fill=INK_700)
    y += 240

    # --- variants row ---
    d.text((80, y), "Variants", font=f_h2, fill=INK_900)
    y += 46
    variants = [
        ("Monogram", "logo-mark.png", 150),
        ("App tile", "icon-512.png", 150),
        ("Stacked", "logo-stacked.png", 150),
        ("Reversed mark", "logo-mark-light.png", 150),
    ]
    x = 80
    for label, fname, size in variants:
        src = os.path.join(OUT, fname)
        if not os.path.exists(src):
            continue
        im = Image.open(src).convert("RGBA")
        im.thumbnail((size, size), Image.LANCZOS)
        # Reversed artwork needs a dark plate so it stays visible.
        if "light" in fname:
            plate = Image.new("RGB", (size + 24, size + 24), INK_900)
            plate.paste(im, ((size + 24 - im.width) // 2, (size + 24 - im.height) // 2), im)
            sheet.paste(plate, (x, y))
            label_y = y + size + 34
        else:
            sheet.paste(im, (x, y), im)
            label_y = y + size + 18
        d.text((x, label_y), label, font=f_small, fill=INK_700)
        x += size + 60
    y += 250

    # --- colour ---
    d.text((80, y), "Colour", font=f_h2, fill=INK_900)
    y += 44
    swatches = [
        ("Brand 600", "#4f46e5", "Tile, favicon, mark"),
        ("Brand 500", "#6366f1", "Gradient stop"),
        ("Brand 900", "#312e81", "Wordmark"),
        ("Emerald 500", "#10b981", "Live/active accent"),
        ("Ink 900", "#0f172a", "Text on light"),
    ]
    x = 80
    for name, hexv, usage in swatches:
        d.rounded_rectangle([x, y, x + 132, y + 92], radius=14, fill=hexv)
        d.text((x, y + 104), name, font=f_small, fill=INK_900)
        d.text((x, y + 126), hexv.upper(), font=f_tiny, fill=INK_400)
        d.text((x, y + 146), usage, font=f_tiny, fill=INK_400)
        x += 150
    y += 200

    # --- favicon sizes ---
    d.text((80, y), "Favicon and app icons", font=f_h2, fill=INK_900)
    y += 44
    sizes = [16, 32, 48, 96]
    src = Image.open(os.path.join(OUT, "icon-512.png")).convert("RGBA")
    x = 80
    for s in sizes:
        im = src.resize((s, s), Image.LANCZOS)
        sheet.paste(im, (x, y + 30), im)
        d.text((x, y + 4), f"{s}px", font=f_small, fill=INK_700)
        x += s + 46
    # the 180px apple-touch icon, on its own so it cannot collide
    im = src.resize((180, 180), Image.LANCZOS)
    sheet.paste(im, (x + 24, y), im)
    d.text((x + 24, y + 190), "180px apple-touch-icon", font=f_small, fill=INK_700)
    d.text((x + 250, y + 30), "favicon.ico (16/32/48)", font=f_small, fill=INK_400)
    d.text((x + 250, y + 56), "favicon.svg (scalable)", font=f_small, fill=INK_400)
    d.text((x + 250, y + 82), "site.webmanifest (PWA)", font=f_small, fill=INK_400)
    d.text((x + 250, y + 108), "icon-192 / icon-512", font=f_small, fill=INK_400)
    d.text((x + 250, y + 134), "icon-maskable-512 (safe zone)", font=f_small, fill=INK_400)
    y += 250

    # --- clear space ---
    d.text((80, y), "Clear space and minimum size", font=f_h2, fill=INK_900)
    y += 44
    mi, mb = monogram(color=INDIGO_600)
    box = (0.0, 0.0, 512.0, 512.0)
    tile = squircle(box, gradient=(INDIGO_600, INDIGO_500))
    icon = document(tile + fit(mi, mb, box, pad_ratio=0.13), box)
    ci = svg_png(icon, 165)
    # clear-space guide: the red frame is 1/8 wider than the icon on each side
    gx, gy, gs = 80, y, 220
    inset = int(gs * 0.125)
    d.rectangle([gx, gy, gx + gs, gy + gs], outline="#ef4444", width=2)
    sheet.paste(ci, (gx + inset, gy + inset), ci)
    d.text((80, gy + gs + 16), "Clear space = 1/8 of the icon width on all sides.",
           font=f_small, fill=INK_700)
    d.text((80, gy + gs + 40), "Minimum size: 16px digital / 8mm print.",
           font=f_small, fill=INK_700)
    d.text((80, gy + gs + 64), "Do not recolour, rotate, outline, or add effects.",
           font=f_small, fill=INK_700)

    # --- typography note ---
    tx0 = 420
    d.text((tx0, gy + 4), "Typography", font=f_h2, fill=INK_900)
    d.text((tx0, gy + 48), "Monogram  Outfit ExtraBold", font=f_body, fill=INK_700)
    d.text((tx0, gy + 76), "Wordmark  Manrope ExtraBold", font=f_body, fill=INK_700)
    d.text((tx0, gy + 104), "UI display  Manrope / Inter (app tokens)", font=f_body, fill=INK_700)
    d.text((tx0, gy + 144), "All logo artwork ships as outlines, so it renders",
           font=f_small, fill=INK_400)
    d.text((tx0, gy + 166), "identically with no font dependency.", font=f_small, fill=INK_400)
    d.text((tx0, gy + 202), "The RS monogram interweaves: the S crosses in front",
           font=f_small, fill=INK_400)
    d.text((tx0, gy + 224), "of the R along a knocked-out channel.", font=f_small, fill=INK_400)

    sheet = sheet.crop((0, 0, W, y + 340))
    path = os.path.join(OUT, "brand-guidelines.png")
    sheet.save(path)
    print("wrote", path, sheet.size)


if __name__ == "__main__":
    main()
