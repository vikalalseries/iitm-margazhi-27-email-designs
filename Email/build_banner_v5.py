"""Builds the v5 banner from the black-theme logo in Margazhi-3.png. Run: python build_banner_v5.py"""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
BG = (17, 10, 12)  # #110A0C, the slide background
src = Image.open(HERE.parent / "Margazhi27_brandkit_images" / "Margazhi-3.png").convert("RGB")
logo = src.crop((120, 1130, 1780, 1880))          # PARADOX IN + MARGAZHI, with the dark margin
W, H = 1156, 386                                   # 2x of 578x193
scale = 0.58 * W / 1300
logo = logo.resize((round(logo.width * scale), round(logo.height * scale)), Image.LANCZOS)
out = Image.new("RGB", (W, H), BG)
from PIL import ImageDraw, ImageFilter
mask = Image.new("L", logo.size, 0)
ImageDraw.Draw(mask).rectangle((30, 30, logo.width - 30, logo.height - 30), fill=255)  # feather the edges so the slide's faint gradient does not show as a box
mask = mask.filter(ImageFilter.GaussianBlur(14))
out.paste(logo, ((W - logo.width) // 2, (H - logo.height) // 2), mask)
out.save(HERE / "assets_v5" / "margazhi27v5_banner.png", optimize=True)
