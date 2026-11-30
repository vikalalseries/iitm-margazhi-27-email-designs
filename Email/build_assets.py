"""Builds the email images for the Margazhi '27 announcement.

Run:  python build_assets.py
Reads the brand kit slides in ../Margazhi and writes to ./assets
"""
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "Margazhi"
FONTS = HERE / "fonts"
OUT = HERE / "assets"

# ── Edit these, then re-run, once the dates are confirmed ──
DATE_KICKER = "SAVE THE DATE"
DATE_MAIN = "DATES DROPPING SOON"          # e.g. "JAN 00 — JAN 00, 2027"
DATE_SUB = "PARADOX  •  IIT MADRAS BS DEGREE"

PINK = (255, 105, 175)    # #FF69AF
NAVY = (5, 52, 105)       # #053469
BLUE = (141, 171, 207)    # #8DABCF
CREAM = (248, 233, 217)   # #F8E9D9
WHITE = (255, 255, 255)
CANVAS = (11, 15, 22)     # #0B0F16


def slide(n):
    return Image.open(KIT / f"Margazhi-{n}.png").convert("RGB")


def save(img, name, **kw):
    img.save(OUT / name, optimize=True, **kw)
    print(f"{name:34s} {img.width}x{img.height}")


def resize_w(img, width):
    return img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)


def lift_from_dark(img, floor=34, tint=None):
    """Turn light artwork on a dark slide into a transparent PNG."""
    r, g, b = img.split()
    peak = ImageChops.lighter(ImageChops.lighter(r, g), b)
    alpha = peak.point(lambda v: max(0, min(255, round((v - floor) * 255 / (240 - floor)))))
    if tint:
        out = Image.new("RGB", img.size, tint)
    else:
        out = img.copy()
        px, a = out.load(), alpha.load()
        for y in range(out.height):
            for x in range(out.width):
                k = a[x, y] / 255
                if 0 < k < 1:  # remove the dark background from soft edges
                    px[x, y] = tuple(
                        max(0, min(255, round((c - (1 - k) * 17) / k))) for c in px[x, y]
                    )
    out.putalpha(alpha)
    return out.crop(alpha.point(lambda v: 255 if v > 40 else 0).getbbox())


def font(name, size, weight=None):
    f = ImageFont.truetype(str(FONTS / name), size)
    if weight:
        f.set_variation_by_axes([weight])
    return f


def text_width(text, f, spacing):
    return sum(f.getlength(c) for c in text) + spacing * (len(text) - 1)


def draw_line(d, cx, y, parts, f, spacing=0):
    """Draw one centred line made of (text, colour) parts; y is the cap top."""
    full = "".join(t for t, _ in parts)
    x = cx - text_width(full, f, spacing) / 2
    top = f.getbbox("H")[1]
    for text, colour in parts:
        for ch in text:
            d.text((x, y - top), ch, font=f, fill=colour)
            x += f.getlength(ch) + spacing


def cap_height(f):
    box = f.getbbox("H")
    return box[3] - box[1]


def star(d, cx, cy, r, fill):
    import math
    pts = []
    for i in range(10):
        rad = r if i % 2 == 0 else r * 0.42
        ang = math.pi / 5 * i - math.pi / 2
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=fill)


def make_hero():
    img = slide(1)
    # Paint out the "BRANDKIT" label by blending the clean rows above and below it
    x0, x1, y0, y1 = 800, 1780, 1388, 1530
    px = img.load()
    for x in range(x0, x1):
        top, bot = px[x, y0 - 1], px[x, y1]
        for y in range(y0, y1):
            k = (y - y0 + 1) / (y1 - y0 + 1)
            px[x, y] = tuple(round(a + (b - a) * k) for a, b in zip(top, bot))
    img = resize_w(img.crop((160, 0, 3990, 2040)), 1180)
    save(img, "margazhi27_hero.jpg", quality=86, progressive=True)


def make_logo():
    logo = lift_from_dark(slide(3).crop((290, 495, 1010, 960)))
    save(resize_w(logo, 340), "margazhi27_logo_m27.png")


def make_posters():
    kit = slide(7)
    # Cropped above the tagline strip (one sample still carries lorem ipsum there)
    boxes = {
        "sports": (388, 584, 876, 1110),
        "cultural": (2086, 586, 2572, 1112),
        "technical": (1428, 584, 1916, 1110),
    }
    for name, box in boxes.items():
        poster = kit.crop(box).resize((360, 388), Image.LANCZOS)
        save(poster, f"margazhi27_poster_{name}.jpg", quality=86)


def first_word(img):
    """Keep the first word of a '<CATEGORY> POSTERS' caption (Lost In South)."""
    alpha = img.getchannel("A")
    ink = [alpha.crop((x, 0, x + 1, img.height)).getextrema()[1] > 60 for x in range(img.width)]
    gaps, start = [], None
    for x, on in enumerate(ink):
        if not on and start is None:
            start = x
        elif on and start is not None:
            gaps.append((x - start, start))
            start = None
    word_gap = max(g for g in gaps if g[1] < img.width * 0.7)
    part = img.crop((0, 0, word_gap[1], img.height))
    return part.crop(part.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())


def make_captions():
    kit = slide(7)
    boxes = {
        "sports": (900, 1220, 1470, 1312),
        "cultural": (2600, 1220, 3180, 1312),
        "technical": (1830, 2026, 2460, 2120),
    }
    for name, box in boxes.items():
        word = first_word(lift_from_dark(kit.crop(box), floor=45, tint=PINK))
        # Same canvas and letter height for all three so the columns line up
        word = word.resize((round(word.width * 60 / word.height), 60), Image.LANCZOS)
        canvas = Image.new("RGBA", (360, 76), (0, 0, 0, 0))
        if word.width > 340:
            word = resize_w(word, 340)
        canvas.alpha_composite(word, ((360 - word.width) // 2, (76 - word.height) // 2))
        save(canvas, f"margazhi27_label_{name}.png")


def make_headline():
    img = Image.new("RGBA", (1040, 250), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    big = font("Staatliches-Regular.ttf", 128)
    small = font("Unbounded.ttf", 28, 800)
    draw_line(d, 520, 18, [("REGISTRATIONS", CREAM)], big, 3)
    draw_line(d, 520, 126, [("ARE NOW ", CREAM), ("LIVE!", PINK)], big, 3)
    save(img.crop((0, 0, 1040, 240)), "margazhi27_headline.png")

    ribbon = Image.new("RGBA", (1180, 66), (0, 0, 0, 0))
    d = ImageDraw.Draw(ribbon)
    items = "SPORTS  •  CULTURALS  •  TECHNICALS"
    draw_line(d, 590, (66 - cap_height(small)) // 2, [(items, CANVAS)], small, 2)
    half = text_width(items, small, 2) / 2
    for cx in (590 - half - 44, 590 + half + 44):
        star(d, cx, 33, 15, CANVAS)
    save(ribbon, "margazhi27_ribbon.png")


def make_date_badge():
    img = Image.new("RGBA", (880, 228), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((3, 3, 876, 224), radius=26, fill=NAVY, outline=BLUE, width=5)
    kicker = font("Unbounded.ttf", 24, 800)
    main = font("Staatliches-Regular.ttf", 88)
    while text_width(DATE_MAIN, main, 2) > 800:
        main = font("Staatliches-Regular.ttf", main.size - 2)
    sub = font("Unbounded.ttf", 20, 600)
    draw_line(d, 440, 34, [(DATE_KICKER, PINK)], kicker, 4)
    draw_line(d, 440, 84 + (74 - cap_height(main)) // 2, [(DATE_MAIN, CREAM)], main, 2)
    draw_line(d, 440, 178, [(DATE_SUB, BLUE)], sub, 2)
    save(img, "margazhi27_date_badge.png")


def make_signoff():
    img = Image.new("RGBA", (520, 104), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font("Staatliches-Regular.ttf", 72)
    draw_line(d, 260, 26, [("TEAM ", WHITE), ("PARADOX", PINK)], f, 3)
    save(img, "margazhi27_signoff.png")


def make_tile():
    """Seamless dark background with a scatter of the logo's star."""
    size, scale = 240, 4
    img = Image.new("RGB", (size * scale, size * scale), (6, 9, 15))
    d = ImageDraw.Draw(img)
    rng = random.Random(27)
    for gy in range(4):
        for gx in range(4):
            cx = (gx * 60 + rng.randint(14, 46)) * scale
            cy = (gy * 60 + rng.randint(14, 46)) * scale
            if rng.random() < 0.4:
                star(d, cx, cy, rng.randint(4, 7) * scale, (22, 36, 62))
            else:
                r = rng.randint(1, 2) * scale
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(24, 34, 52))
    save(img.resize((size, size), Image.LANCZOS), "margazhi27_bg_tile.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for step in (make_hero, make_logo, make_posters, make_captions,
                 make_headline, make_date_badge, make_signoff, make_tile):
        step()
