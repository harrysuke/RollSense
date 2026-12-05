"""Rasterise the RollSense SVG assets into PNG / ICO favicon sizes."""
import os
import sys
import subprocess
import json
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark import monogram, fit, squircle, document
from brandlib import INDIGO_600, INDIGO_500, WHITE

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "out"))
RASTER = os.path.join(HERE, "raster.js")

PNG_SIZES = [16, 32, 48, 64, 96, 128, 180, 192, 256, 512]


def raster(svg_path, out_png, width):
    subprocess.run(["node", RASTER, svg_path, out_png, str(width)],
                   check=True, stdout=subprocess.DEVNULL)
    return out_png


def main():
    favicon = os.path.join(OUT, "favicon.svg")
    flat = os.path.join(OUT, "icon-flat.svg")

    print("PNG icons")
    for size in PNG_SIZES:
        p = os.path.join(OUT, f"icon-{size}.png")
        raster(favicon, p, size)
        print("   icon-%d.png" % size)

    print("apple-touch-icon.png")
    raster(favicon, os.path.join(OUT, "apple-touch-icon.png"), 180)

    print("icon-maskable.png (safe-zone padded)")
    # A maskable icon must keep its content inside the central 80% circle, so
    # the mark is scaled down and centred with extra breathing room.
    mi, mb = monogram(overlap=70, gap=36, cap=700, color=WHITE)
    box = (0.0, 0.0, 512.0, 512.0)
    bg = squircle(box, gradient=(INDIGO_600, INDIGO_500))
    masked = fit(mi, mb, box, pad_ratio=0.235)
    msvg = document(bg + masked, box)
    tmp = os.path.join(OUT, "_maskable.svg")
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(msvg)
    raster(tmp, os.path.join(OUT, "icon-maskable-512.png"), 512)
    os.remove(tmp)

    print("favicon.ico")
    # Multi-size ICO: render each frame at full resolution, then save the
    # largest as the base image and let Pillow downscale for the smaller
    # entries so every size is embedded.
    frames = []
    for size in (16, 32, 48):
        tmp = os.path.join(OUT, f"_ico_{size}.png")
        raster(favicon, tmp, size)
        frames.append(Image.open(tmp).convert("RGBA"))
    # Pillow writes the ICO from the first image; saving the 48px frame as
    # base then requesting all sizes embeds 16/32/48 in one file.
    frames[-1].save(os.path.join(OUT, "favicon.ico"),
                    format="ICO",
                    sizes=[(16, 16), (32, 32), (48, 48)])
    for size in (16, 32, 48):
        os.remove(os.path.join(OUT, f"_ico_{size}.png"))

    # Preview PNGs of the vector-only assets.
    for name, width in (("logo", 1200), ("logo-light", 1200),
                        ("logo-mark", 512), ("logo-mark-light", 512),
                        ("logo-stacked", 800)):
        src = os.path.join(OUT, f"{name}.svg")
        if os.path.exists(src):
            raster(src, os.path.join(OUT, f"{name}.png"), width)
            print(f"   {name}.png")

    print("done")


if __name__ == "__main__":
    main()
