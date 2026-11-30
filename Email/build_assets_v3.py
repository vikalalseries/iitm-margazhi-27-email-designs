"""Builds the images for version 3 of the Margazhi '27 announcement.

Run:  python build_assets_v3.py
Uses only the brand-kit colours (and blends between them), Staatliches, Teko,
and artwork cropped from the kit. Writes to ./assets_v3
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import build_assets as b

OUT = b.HERE / "assets_v3"

# ── Edit these, then re-run, once the dates are confirmed ──
DATE_KICKER = "SAVE THE DATE"
DATE_MAIN = "DATES TO BE ANNOUNCED"        # e.g. "JAN 00 — JAN 00, 2027"
DATE_SUB = "PARADOX  •  IIT MADRAS BS DEGREE"

# Brand kit palette (slide 4)
PINK = (255, 105, 175)     # #FF69AF
NAVY = (5, 52, 105)        # #053469
BLUE = (141, 171, 207)     # #8DABCF
CREAM = (248, 233, 217)    # #F8E9D9
WHITE = (255, 255, 255)    # #FFFFFF

TILE = 480


def heading(size):         # primary font
    return b.font("Teko.ttf", size, 700)


def display(size):         # primary font
    return b.font("Staatliches-Regular.ttf", size)


def fit(make, text, size, max_width, spacing):
    """Largest font, up to `size`, at which the line fits inside max_width."""
    f = make(size)
    while b.text_width(text, f, spacing) > max_width:
        f = make(f.size - 2)
    return f


def mottle(size, scale, seed):
    """Seamlessly tiling soft noise in the range 0..1."""
    noise = np.random.default_rng(seed).standard_normal((size, size))
    fy = np.fft.fftfreq(size)[:, None]
    fx = np.fft.fftfreq(size)[None, :]
    soft = np.fft.ifft2(np.fft.fft2(noise) * np.exp(-(fx ** 2 + fy ** 2) * scale ** 2)).real
    return (soft - soft.min()) / (soft.max() - soft.min())


def mix(base, colour, amount):
    """Blend an RGB array towards a brand colour by a per-pixel amount."""
    return base + (np.array(colour) - base) * amount[..., None]


def to_image(arr):
    return Image.fromarray(np.clip(arr + 0.5, 0, 255).astype(np.uint8), "RGB")


def make_navy_tile():
    """Outer background: grunge navy, halftone dots and the logo star."""
    arr = np.ones((TILE, TILE, 3)) * np.array(NAVY, float)
    cloud = np.clip(mottle(TILE, 38, 3) - 0.45, 0, 1)
    grain = np.clip(mottle(TILE, 2, 8) - 0.62, 0, 1)
    arr = mix(arr, BLUE, cloud * 0.20 + grain * 0.16)

    # Dots and stars are drawn 3x larger, then scaled down for smooth edges
    k = 3
    layer = Image.new("L", (TILE * k, TILE * k), 0)
    d = ImageDraw.Draw(layer)
    for row, y in enumerate(range(0, TILE, 16)):
        for x in range(8 if row % 2 else 0, TILE, 16):
            d.ellipse(((x - 1.3) * k, (y - 1.3) * k, (x + 1.3) * k, (y + 1.3) * k), fill=34)
    stars = [(70, 62, 15), (305, 40, 7), (196, 168, 9), (418, 190, 17),
             (52, 292, 8), (268, 330, 13), (140, 424, 6), (404, 410, 9)]
    for x, y, r in stars:
        b.star(d, x * k, y * k, r * k, 70)
    layer = np.array(layer.resize((TILE, TILE), Image.LANCZOS), float) / 255
    b.save(to_image(mix(arr, BLUE, layer)), "margazhi27v3_navy_tile.png")


def make_paper_tile():
    """Inner background: cream paper with a faint drafting grid."""
    arr = np.ones((TILE, TILE, 3)) * np.array(CREAM, float)
    light = np.clip(mottle(TILE, 34, 11) - 0.35, 0, 1)
    arr = mix(arr, WHITE, light * 0.75)
    grid = np.zeros((TILE, TILE))
    grid[::24, :] = 0.17
    grid[:, ::24] = 0.17
    grain = np.clip(mottle(TILE, 1.5, 5) - 0.66, 0, 1)
    arr = mix(arr, BLUE, np.maximum(grid, grain * 0.38))
    b.save(to_image(arr), "margazhi27v3_paper_tile.png")


def make_banner():
    """Brand-kit logo lockup on a navy stage with two light beams."""
    w, h = 1180, 420
    tile = np.array(Image.open(OUT / "margazhi27v3_navy_tile.png"), float)
    arr = np.tile(tile, (1, 3, 1))[:h, :w]

    beams = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(beams)
    d.polygon([(900, -40), (1010, -40), (720, h + 40), (330, h + 40)], fill=105)
    d.polygon([(1120, -40), (1180, -40), (1180, 230), (940, h + 40), (820, h + 40)], fill=60)
    beams = np.array(beams.filter(ImageFilter.GaussianBlur(46)), float) / 255
    img = to_image(mix(arr, BLUE, beams)).convert("RGBA")

    logo = b.lift_from_dark(b.slide(1).crop((340, 720, 2180, 1388)))
    logo = b.resize_w(logo, 880)
    pos = ((w - logo.width) // 2, (h - logo.height) // 2)
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    solid = Image.new("RGBA", logo.size, NAVY + (255,))
    solid.putalpha(logo.getchannel("A"))
    shadow.paste(solid, (pos[0] + 10, pos[1] + 12))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(5)))
    img.alpha_composite(logo, pos)
    b.save(img.convert("RGB"), "margazhi27v3_banner.jpg", quality=90, progressive=True)


def make_ribbon():
    """Street-tape stripe above a pink category bar."""
    k = 2
    w, h = 1180, 98
    img = Image.new("RGB", (w * k, h * k), PINK)
    d = ImageDraw.Draw(img)
    stripe = 24
    d.rectangle((0, 0, w * k, stripe * k), fill=CREAM)
    for x in range(-stripe, w + stripe, 44):
        d.polygon([(x * k, stripe * k), ((x + 22) * k, stripe * k),
                   ((x + 22 + stripe) * k, 0), ((x + stripe) * k, 0)], fill=NAVY)
    img = img.resize((w, h), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    f = display(46)
    items = "SPORTS   •   CULTURALS   •   TECHNICALS"
    mid = stripe + (h - stripe) // 2
    b.draw_line(d, w // 2, mid - b.cap_height(f) // 2, [(items, NAVY)], f, 3)
    half = b.text_width(items, f, 3) / 2
    for cx in (w / 2 - half - 48, w / 2 + half + 48):
        b.star(d, cx, mid, 15, NAVY)
    b.save(img, "margazhi27v3_ribbon.png")


def make_headline():
    img = Image.new("RGBA", (1000, 372), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Eyebrow in a navy sign plate
    small = display(36)
    eyebrow = "PARADOX IN MARGAZHI '27"
    half = b.text_width(eyebrow, small, 4) / 2
    d.rectangle((500 - half - 26, 4, 500 + half + 26, 58), fill=NAVY)
    b.draw_line(d, 500, 31 - b.cap_height(small) // 2, [(eyebrow, CREAM)], small, 4)

    big = fit(heading, "REGISTRATIONS", 188, 960, 2)
    b.draw_line(d, 500, 86, [("REGISTRATIONS", NAVY)], big, 2)

    # "ARE NOW" followed by a tilted sticker reading "OPEN"
    mid = heading(138)
    cap = b.cap_height(mid)
    lead, word = "ARE NOW", "OPEN"
    lead_w = b.text_width(lead, mid, 2)
    box_w = round(b.text_width(word, mid, 4)) + 56
    box_h = cap + 40
    x = (1000 - (lead_w + 30 + box_w)) / 2
    top = 238
    b.draw_line(d, x + lead_w / 2, top + 20, [(lead, NAVY)], mid, 2)

    sticker = Image.new("RGBA", (box_w + 12, box_h + 12), (0, 0, 0, 0))
    s = ImageDraw.Draw(sticker)
    s.rectangle((10, 10, box_w + 9, box_h + 9), fill=NAVY)
    s.rectangle((0, 0, box_w - 1, box_h - 1), fill=PINK, outline=NAVY, width=5)
    b.draw_line(s, box_w / 2, (box_h - cap) // 2, [(word, NAVY)], mid, 4)
    sticker = sticker.rotate(3, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(sticker, (round(x + lead_w + 24), top - 14))
    b.save(img.crop((0, 0, 1000, img.getbbox()[3] + 4)), "margazhi27v3_headline.png")


def make_posters():
    kit = b.slide(7)
    boxes = {
        "sports": (388, 584, 876, 1110),
        "cultural": (2086, 586, 2572, 1112),
        "technical": (1428, 584, 1916, 1110),
    }
    for name, box in boxes.items():
        card = Image.new("RGBA", (360, 388), (0, 0, 0, 0))
        d = ImageDraw.Draw(card)
        d.rectangle((12, 12, 359, 387), fill=NAVY)
        d.rectangle((0, 0, 347, 375), fill=WHITE, outline=NAVY, width=5)
        card.paste(kit.crop(box).resize((324, 352), Image.LANCZOS), (12, 12))
        b.save(card, f"margazhi27v3_poster_{name}.png")


def make_captions():
    """Category names in Lost In South, cut from the brand-kit slide."""
    kit = b.slide(7)
    boxes = {
        "sports": (900, 1220, 1470, 1312),
        "cultural": (2600, 1220, 3180, 1312),
        "technical": (1830, 2026, 2460, 2120),
    }
    for name, box in boxes.items():
        word = b.first_word(b.lift_from_dark(kit.crop(box), floor=45, tint=NAVY))
        word = word.resize((round(word.width * 56 / word.height), 56), Image.LANCZOS)
        if word.width > 330:
            word = b.resize_w(word, 330)
        canvas = Image.new("RGBA", (360, 72), (0, 0, 0, 0))
        canvas.alpha_composite(word, ((348 - word.width) // 2, (72 - word.height) // 2))
        b.save(canvas, f"margazhi27v3_label_{name}.png")


def make_date_badge():
    img = Image.new("RGBA", (880, 262), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((16, 16, 879, 261), fill=PINK)
    d.rectangle((0, 0, 863, 245), fill=NAVY)
    d.rectangle((14, 14, 849, 231), outline=BLUE, width=3)
    kicker = display(36)
    main = fit(heading, DATE_MAIN, 112, 780, 2)
    sub = display(30)
    b.draw_line(d, 432, 42, [(DATE_KICKER, PINK)], kicker, 6)
    b.draw_line(d, 432, 96 + (66 - b.cap_height(main)) // 2, [(DATE_MAIN, WHITE)], main, 2)
    b.draw_line(d, 432, 187, [(DATE_SUB, BLUE)], sub, 3)
    b.save(img, "margazhi27v3_date_badge.png")


def make_signoff():
    img = Image.new("RGBA", (520, 108), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    text = "TEAM PARADOX"
    f = fit(heading, text, 100, 490, 3)
    half = b.text_width(text, f, 3) / 2
    d.rectangle((260 - half, 82, 260 + half, 94), fill=PINK)
    b.draw_line(d, 260, 12, [(text, NAVY)], f, 3)
    b.save(img, "margazhi27v3_signoff.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    b.OUT = OUT
    for step in (make_navy_tile, make_paper_tile, make_banner, make_ribbon, make_headline,
                 make_posters, make_captions, make_date_badge, make_signoff):
        step()
