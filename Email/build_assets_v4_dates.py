"""Builds the date badge for the confirmed dates (23-26 January) for the v4 announcement.

Run:  python build_assets_v4_dates.py      Writes to ./assets_v4_dates
The body text images are built by build_text_v4_dates.mjs.
"""
import build_assets as b
import build_assets_v2 as v2

OUT = b.HERE / "assets_v4_dates"

v2.DATE_KICKER = "SAVE THE DATE"
v2.DATE_MAIN = "23 – 26 JANUARY"
v2.DATE_SUB = "PARADOX  •  IIT MADRAS BS DEGREE"

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    b.OUT = v2.OUT = OUT
    v2.make_date_badge()
    (OUT / "margazhi27v2_date_badge.png").replace(OUT / "margazhi27v4jan_date_badge.png")
