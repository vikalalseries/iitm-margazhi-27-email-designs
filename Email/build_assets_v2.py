"""Builds the images for version 2 of the Margazhi '27 announcement.

Run:  python build_assets_v2.py
Reuses the helpers in build_assets.py and writes to ./assets_v2
"""
import shutil

from PIL import Image, ImageDraw

import build_assets as b

OUT = b.HERE / "assets_v2"
REFERENCE = b.HERE.parent.parent / "Email Temp1" / "Email Temp"

# ── Edit these, then re-run, once the dates are confirmed ──
DATE_KICKER = "SAVE THE DATE"
DATE_MAIN = "DATES TO BE ANNOUNCED"        # e.g. "JAN 00 — JAN 00, 2027"
DATE_SUB = "PARADOX  •  IIT MADRAS BS DEGREE"

PINK = (255, 105, 175)     # #FF69AF  brand pink
ROSE = (184, 29, 107)      # #B81D6B  pink that stays readable on cream
PURPLE = (74, 20, 94)      # #4A145E  from the logo banner
PLUM = (29, 8, 38)         # #1D0826  from the logo banner
LILAC = (214, 190, 228)    # #D6BEE4
CREAM = (248, 233, 217)    # #F8E9D9  brand cream
CLOTH = (50, 14, 68)       # #320E44  outer background
PAPER = (251, 241, 231)    # #FBF1E7  inner background


def weave(source, base, strength, name):
    """Re-colour a woven texture from the Saavan reference email."""
    tile = Image.open(REFERENCE / source).convert("L")
    pixels = list(tile.tobytes())
    mean = sum(pixels) / len(pixels)
    out = Image.new("RGB", tile.size)
    out.putdata([
        tuple(max(0, min(255, round(c * (1 + (p - mean) / mean * strength)))) for c in base)
        for p in pixels
    ])
    b.save(out, name)


def make_banner():
    shutil.copyfile(b.KIT / "Margazhi-Logo.png", OUT / "margazhi27v2_banner.png")


def make_textures():
    weave("cloth_red_tile.png", CLOTH, 1.0, "margazhi27v2_cloth_tile.png")
    weave("parchment_warm_tile.png", PAPER, 0.8, "margazhi27v2_paper_tile.png")


def make_posters():
    kit = b.slide(7)
    boxes = {
        "sports": (388, 584, 876, 1110),
        "cultural": (2086, 586, 2572, 1112),
        "technical": (1428, 584, 1916, 1110),
    }
    for name, box in boxes.items():
        art = kit.crop(box).resize((348, 376), Image.LANCZOS)
        # Rounded purple frame baked in, so it also shows in Outlook
        card = Image.new("RGBA", (360, 388), (0, 0, 0, 0))
        ImageDraw.Draw(card).rounded_rectangle((0, 0, 359, 387), radius=22, fill=PURPLE)
        mask = Image.new("L", art.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, 347, 375), radius=16, fill=255)
        card.paste(art, (6, 6), mask)
        b.save(card, f"margazhi27v2_poster_{name}.png")


def make_captions():
    kit = b.slide(7)
    boxes = {
        "sports": (900, 1220, 1470, 1312),
        "cultural": (2600, 1220, 3180, 1312),
        "technical": (1830, 2026, 2460, 2120),
    }
    for name, box in boxes.items():
        word = b.first_word(b.lift_from_dark(kit.crop(box), floor=45, tint=PURPLE))
        word = word.resize((round(word.width * 54 / word.height), 54), Image.LANCZOS)
        if word.width > 330:
            word = b.resize_w(word, 330)
        canvas = Image.new("RGBA", (360, 70), (0, 0, 0, 0))
        canvas.alpha_composite(word, ((360 - word.width) // 2, (70 - word.height) // 2))
        b.save(canvas, f"margazhi27v2_label_{name}.png")


def make_ribbon():
    img = Image.new("RGBA", (1180, 66), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = b.font("Unbounded.ttf", 26, 800)
    items = "SPORTS  •  CULTURALS  •  TECHNICALS"
    b.draw_line(d, 590, (66 - b.cap_height(f)) // 2, [(items, PLUM)], f, 3)
    half = b.text_width(items, f, 3) / 2
    for cx in (590 - half - 44, 590 + half + 44):
        b.star(d, cx, 33, 13, PLUM)
    b.save(img, "margazhi27v2_ribbon.png")


def make_headline():
    img = Image.new("RGBA", (1000, 252), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    eyebrow = b.font("Unbounded.ttf", 24, 700)
    big = b.font("Staatliches-Regular.ttf", 108)
    b.draw_line(d, 500, 8, [("PARADOX IN MARGAZHI '27", ROSE)], eyebrow, 4)
    b.draw_line(d, 500, 62, [("REGISTRATIONS", PURPLE)], big, 3)
    b.draw_line(d, 500, 154, [("ARE NOW ", PURPLE), ("OPEN", ROSE)], big, 3)
    b.save(img.crop((0, 0, 1000, 240)), "margazhi27v2_headline.png")


def make_date_badge():
    img = Image.new("RGBA", (880, 228), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 879, 227), radius=28, fill=PURPLE)
    d.rounded_rectangle((12, 12, 867, 215), radius=20, outline=PINK, width=3)
    kicker = b.font("Unbounded.ttf", 22, 800)
    main = b.font("Staatliches-Regular.ttf", 80)
    while b.text_width(DATE_MAIN, main, 2) > 780:
        main = b.font("Staatliches-Regular.ttf", main.size - 2)
    sub = b.font("Unbounded.ttf", 19, 500)
    b.draw_line(d, 440, 40, [(DATE_KICKER, PINK)], kicker, 5)
    b.draw_line(d, 440, 88 + (60 - b.cap_height(main)) // 2, [(DATE_MAIN, CREAM)], main, 2)
    b.draw_line(d, 440, 170, [(DATE_SUB, LILAC)], sub, 2)
    b.save(img, "margazhi27v2_date_badge.png")


def make_signoff():
    img = Image.new("RGBA", (520, 88), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = b.font("Staatliches-Regular.ttf", 66)
    b.draw_line(d, 260, 20, [("TEAM ", PURPLE), ("PARADOX", ROSE)], f, 3)
    b.save(img, "margazhi27v2_signoff.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    b.OUT = OUT
    for step in (make_banner, make_textures, make_posters, make_captions,
                 make_ribbon, make_headline, make_date_badge, make_signoff):
        step()
