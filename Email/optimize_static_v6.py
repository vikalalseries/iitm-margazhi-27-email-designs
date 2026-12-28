"""Compresses the banner, ribbon, button and sign-off images of the v6 email, at unchanged dimensions.

Run from the Email folder:  python optimize_static_v6.py
"""
from pathlib import Path

from PIL import Image

ASSETS = Path(__file__).resolve().parent / "assets_v6"


def report(source, target):
    print(f"{target.name}: {source.stat().st_size} -> {target.stat().st_size} bytes")


source = ASSETS / "margazhi27v6_banner.png"
target = ASSETS / "margazhi27v6_banner_v2.jpg"
Image.open(source).convert("RGB").save(target, quality=82, optimize=True, progressive=True)
report(source, target)

for name in ("ribbon", "signoff", "warm_regards", "btn_register"):
    source = ASSETS / f"margazhi27v6_{name}.png"
    target = ASSETS / f"margazhi27v6_{name}_v2.png"
    image = Image.open(source).convert("RGBA")
    image.quantize(64, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(target, optimize=True)
    report(source, target)
