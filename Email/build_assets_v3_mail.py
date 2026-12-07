"""Builds the upload-ready images for the sendable copy of version 3.

Run:  python build_assets_v3_mail.py   (needs Pillow, NumPy, Node 22+ and Google Chrome)
Everything goes to ./assets_v3_mail. Run build_assets_v3.py first if v3 artwork changed.
The text images are drawn by build_text_v3_mail.mjs, which this script calls.
"""
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFilter

import build_assets as b
import build_assets_v3 as v3

SRC = v3.OUT
OUT = b.HERE / "assets_v3_mail"
b.KIT = b.HERE.parent / "Margazhi27_brandkit_images"


def make_logo():
    """The banner logo and its soft shadow, without the navy stage."""
    logo = b.resize_w(b.lift_from_dark(b.slide(1).crop((340, 720, 2180, 1388))), 880)
    img = Image.new("RGBA", (1180, 420), (0, 0, 0, 0))
    pos = ((img.width - logo.width) // 2, (img.height - logo.height) // 2)
    solid = Image.new("RGBA", logo.size, v3.NAVY + (255,))
    solid.putalpha(logo.getchannel("A"))
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    shadow.paste(solid, (pos[0] + 10, pos[1] + 12))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(5)))
    img.alpha_composite(logo, pos)
    b.save(img, "margazhi27v3_logo.png")


def make_ribbon():
    """Category names and stars only; the pink bar comes from the HTML."""
    w, h = 1180, 74
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = v3.display(46)
    items = "SPORTS   •   CULTURALS   •   TECHNICALS"
    b.draw_line(d, w // 2, (h - b.cap_height(f)) // 2, [(items, v3.NAVY)], f, 3)
    half = b.text_width(items, f, 3) / 2
    for cx in (w / 2 - half - 48, w / 2 + half + 48):
        b.star(d, cx, h // 2, 15, v3.NAVY)
    b.save(img, "margazhi27v3_ribbon_text.png")


def make_tape():
    """The striped tape above the category bar."""
    k, w, h = 2, 1180, 24
    img = Image.new("RGB", (w * k, h * k), v3.CREAM)
    d = ImageDraw.Draw(img)
    for x in range(-h, w + h, 44):
        d.polygon([(x * k, h * k), ((x + 22) * k, h * k),
                   ((x + 22 + h) * k, 0), ((x + h) * k, 0)], fill=v3.NAVY)
    b.save(img.resize((w, h), Image.LANCZOS), "margazhi27v3_tape.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    b.OUT = OUT
    unchanged = ["headline", "date_badge", "signoff", "navy_tile", "paper_tile"]
    unchanged += [f"{kind}_{name}" for kind in ("poster", "label")
                  for name in ("sports", "cultural", "technical")]
    for name in unchanged:
        shutil.copy(SRC / f"margazhi27v3_{name}.png", OUT)
    make_logo()
    make_ribbon()
    make_tape()
    subprocess.run(["node", str(b.HERE / "build_text_v3_mail.mjs")], check=True)
