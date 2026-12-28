"""Shrinks transparent text PNGs to a small palette: each pixel keeps its brand colour, with 32 alpha steps.

Run:  python optimize_png_v6.py in.png out.png
"""
import os
import sys

from PIL import Image

COLOURS = [(255, 105, 175), (248, 233, 217), (255, 255, 255)]  # pink, cream, white
STEPS = 32

source, target = sys.argv[1:]
image = Image.open(source).convert("RGBA")
cache = {}


def index(pixel):
    if pixel not in cache:
        r, g, b, a = pixel
        level = round(a * (STEPS - 1) / 255)
        nearest = min(range(len(COLOURS)), key=lambda i: sum((x - y) ** 2 for x, y in zip(COLOURS[i], (r, g, b))))
        cache[pixel] = nearest * (STEPS - 1) + level if level else 0
    return cache[pixel]


palette, alpha = [0, 0, 0], [0]
for colour in COLOURS:
    for level in range(1, STEPS):
        palette += colour
        alpha.append(round(level * 255 / (STEPS - 1)))
out = Image.new("P", image.size)
out.putdata([index(p) for p in image.get_flattened_data()])
out.putpalette(palette)
out.save(target, optimize=True, transparency=bytes(alpha))
print(f"{os.path.basename(target)}: {image.width}x{image.height}, {os.path.getsize(source)} -> {os.path.getsize(target)} bytes")
