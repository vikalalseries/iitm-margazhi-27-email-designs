"""Builds the images for version 4 of the Margazhi '27 announcement.

Version 4 is version 2 with a new headline font, a new category-bar font and
diamonds instead of stars. Run:  python build_assets_v4.py
"""
from PIL import Image, ImageDraw

import build_assets as b
import build_assets_v2 as v2

OUT = b.HERE / "assets_v4"

# ── Edit these, then re-run, once the dates are confirmed ──
v2.DATE_KICKER = "SAVE THE DATE"
v2.DATE_MAIN = "DATES TO BE ANNOUNCED"     # e.g. "JAN 00 — JAN 00, 2027"
v2.DATE_SUB = "PARADOX  •  IIT MADRAS BS DEGREE"


def diamond(d, cx, cy, r, fill):
    d.polygon([(cx, cy - r), (cx + r * 0.72, cy), (cx, cy + r), (cx - r * 0.72, cy)], fill=fill)


def make_ribbon():
    img = Image.new("RGBA", (1180, 66), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = b.font("Staatliches-Regular.ttf", 46)
    items = "SPORTS   •   CULTURALS   •   TECHNICALS"
    b.draw_line(d, 590, (66 - b.cap_height(f)) // 2, [(items, v2.PLUM)], f, 4)
    half = b.text_width(items, f, 4) / 2
    for side in (-1, 1):
        # A large diamond with a small one trailing outwards
        cx = 590 + side * (half + 40)
        diamond(d, cx, 33, 16, v2.PLUM)
        diamond(d, cx + side * 28, 33, 9, v2.PLUM)
    b.save(img, "margazhi27v4_ribbon.png")


def make_headline():
    img = Image.new("RGBA", (1000, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    eyebrow = b.font("Staatliches-Regular.ttf", 40)
    b.draw_line(d, 500, 8, [("PARADOX IN MARGAZHI '27", v2.ROSE)], eyebrow, 6)

    size = 190
    big = b.font("Teko.ttf", size, 700)
    while b.text_width("REGISTRATIONS", big, 3) > 900:
        size -= 2
        big = b.font("Teko.ttf", size, 700)
    cap = b.cap_height(big)
    first = 70
    second = first + cap + 24
    b.draw_line(d, 500, first, [("REGISTRATIONS", v2.PURPLE)], big, 3)
    b.draw_line(d, 500, second, [("ARE NOW ", v2.PURPLE), ("OPEN", v2.ROSE)], big, 3)
    b.save(img.crop((0, 0, 1000, second + cap + 8)), "margazhi27v4_headline.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    b.OUT = v2.OUT = OUT
    # Artwork that is unchanged from version 2, saved under version 4 names
    for step in (v2.make_banner, v2.make_textures, v2.make_posters, v2.make_captions,
                 v2.make_date_badge, v2.make_signoff):
        step()
    for path in OUT.glob("margazhi27v2_*"):
        path.replace(path.with_name(path.name.replace("v2_", "v4_")))
    make_ribbon()
    make_headline()
