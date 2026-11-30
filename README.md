# iitm-margazhi-27-email-designs

HTML email designs announcing that registrations are open for **Paradox in Margazhi '27** (Team Paradox, IIT Madras BS Degree). The repository holds four design drafts for review and testing, plus a send-ready build of version 4.

## Designs

All files are in [Email/](Email/).

| File | Design | Images |
| --- | --- | --- |
| [margazhi27_announcement.html](Email/margazhi27_announcement.html) | **v1**: dark night canvas with pink and navy frames | [assets/](Email/assets/) |
| [margazhi27_announcement_v2.html](Email/margazhi27_announcement_v2.html) | **v2**: purple cloth and cream paper textures | [assets_v2/](Email/assets_v2/) |
| [margazhi27_announcement_v3.html](Email/margazhi27_announcement_v3.html) | **v3**: brand-kit colours with navy and paper textures | [assets_v3/](Email/assets_v3/) |
| [margazhi27_announcement_v4.html](Email/margazhi27_announcement_v4.html) | **v4**: v2 with new headline and category-bar fonts, and diamonds in place of stars | [assets_v4/](Email/assets_v4/) |
| [margazhi27_announcement_v4_mail.html](Email/margazhi27_announcement_v4_mail.html) | **v4, for sending**: images hosted on Cloudinary | Cloudinary |

## Project structure

```
.
├── Email/
│   ├── margazhi27_announcement*.html   # email designs
│   ├── build_assets*.py                # image generators, one per version
│   ├── assets/, assets_v2/ … v4/       # generated and exported images
│   └── fonts/                          # Staatliches, Teko, Unbounded
└── Margazhi27_brandkit_images/         # brand kit slides and logo (source artwork)
```

## Previewing

Open any HTML file in a browser. Versions v1 to v4 load images by relative path, so keep each file next to its asset folder. Web fonts come from Google Fonts.

A browser preview does not show how email clients will render the design. Send a test email and check it on desktop and mobile, including dark mode, before any real send.

## Sending

Use `margazhi27_announcement_v4_mail.html`. The other files point to local images, which will not load for recipients.

It differs from the v4 preview file in these ways:

- Image URLs point to Cloudinary.
- The body text, both buttons and "Warm regards" are images, with separate body-text images for desktop and mobile.
- Outlook gets a Trebuchet MS font fallback.

Before sending, confirm:

- [ ] **Register Now** and **Explore Events** point to the right pages. Both currently go to `https://www.iitmparadox.org/`.
- [ ] The date badge is correct. v4 currently reads "Dates to be announced".
- [ ] All images load in a test email.

## Rebuilding the images

Requires Python 3, [Pillow](https://pypi.org/project/pillow/) and, for v3, [NumPy](https://pypi.org/project/numpy/).

```bash
pip install pillow numpy
cd Email
python build_assets.py       # v1 -> assets/
python build_assets_v2.py    # v2 -> assets_v2/
python build_assets_v3.py    # v3 -> assets_v3/
python build_assets_v4.py    # v4 -> assets_v4/
```

The scripts overwrite the images in their output folders.

### Setup needed first

- **Brand kit path:** the scripts look for a `Margazhi/` folder in the repository root, but the artwork is in `Margazhi27_brandkit_images/`. Change `KIT` in [build_assets.py](Email/build_assets.py) to match. All four scripts use this setting.
- **v2 and v4 textures:** these need `cloth_red_tile.png` and `parchment_warm_tile.png` from a reference folder outside the repository, expected at `../Email Temp1/Email Temp/` relative to the repository root.

### Changing the dates

Edit `DATE_KICKER`, `DATE_MAIN` and `DATE_SUB` near the top of the script for that version, then run it again. For v4, edit them in [build_assets_v4.py](Email/build_assets_v4.py).

Then update the date badge's `alt` text in the HTML. For the send-ready file, also upload the new image to Cloudinary and replace its URL.

### Images not covered by the scripts

No script generates these v4 images, so changes to their wording need a new export:

- `margazhi27v4_body_text.png`
- `margazhi27v4_body_text_mobile.png`
- `margazhi27v4_btn_register.png`
- `margazhi27v4_btn_explore.png`
- `margazhi27v4_warm_regards.png`

If the body text changes, update both HTML versions of v4, including the image `alt` text in the send-ready file.
