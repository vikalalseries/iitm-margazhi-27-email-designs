# iitm-margazhi-27-email-designs

HTML emails for **Paradox in Margazhi '27** (Team Paradox, IIT Madras BS Degree), with the tools to build their images, host them and send them.

The repository holds two emails:

- **Announcement:** registrations are open.
- **Registration success:** confirms a student's registration and greets them by name.

## Emails

### Announcement

All files are in [Email/](Email/).

| File | Design | Images |
| --- | --- | --- |
| [margazhi27_announcement.html](Email/margazhi27_announcement.html) | **v1**: dark night canvas with pink and navy frames | [assets/](Email/assets/) |
| [margazhi27_announcement_v2.html](Email/margazhi27_announcement_v2.html) | **v2**: purple cloth and cream paper textures | [assets_v2/](Email/assets_v2/) |
| [margazhi27_announcement_v3.html](Email/margazhi27_announcement_v3.html) | **v3**: brand-kit colours with navy and paper textures | [assets_v3/](Email/assets_v3/) |
| [margazhi27_announcement_v3_mail.html](Email/margazhi27_announcement_v3_mail.html) | **v3, for sending** | Cloudinary (copies in [assets_v3_mail/](Email/assets_v3_mail/)) |
| [margazhi27_announcement_v4.html](Email/margazhi27_announcement_v4.html) | **v4**: v2 with new headline and category-bar fonts, and diamonds in place of stars | [assets_v4/](Email/assets_v4/) |
| [margazhi27_announcement_v4_mail.html](Email/margazhi27_announcement_v4_mail.html) | **v4, for sending** | Cloudinary |

### Registration success

All files are in [margazhi_registration/](margazhi_registration/).

| File | Design | Images |
| --- | --- | --- |
| [margazhi27_registration_success.html](margazhi_registration/margazhi27_registration_success.html) | First design, in the v3 style. **Do not send:** the name in its greeting image is fixed. | Cloudinary (copies in [assets/](margazhi_registration/assets/)) |
| [margazhi27_registration_success_v4.html](margazhi_registration/margazhi27_registration_success_v4.html) | **v4, for sending**: used by `send_mail.py` | Cloudinary (copies in [assets_v4/](margazhi_registration/assets_v4/)) |

The v4 template has two placeholders, which the send scripts fill in for each student:

| Placeholder | Where it goes |
| --- | --- |
| `{{NameInUrl}}` | The greeting image link, so Cloudinary draws the student's name |
| `{{Name}}` | The greeting image's `alt` text |

Do not replace either with a real name in the file.

## Project structure

```
.
├── Email/                       # announcement email
│   ├── margazhi27_announcement*.html
│   ├── build_assets*.py         # image generators
│   ├── build_text_v3_mail.mjs   # text images for v3_mail
│   ├── assets*/                 # generated and exported images
│   └── fonts/                   # Staatliches, Teko, Unbounded
├── margazhi_registration/       # registration success email
│   ├── margazhi27_registration_success*.html
│   ├── build_assets*.mjs        # image generators
│   ├── assets/, assets_v4/      # generated images
│   └── send_registration_mail.gs  # Google Apps Script sender
├── Margazhi27_brandkit_images/  # brand kit slides and logo (source artwork)
├── send_mail.py                 # sends the registration email through Gmail
├── upload.py                    # uploads images and fonts to Cloudinary
├── HOW_TO_SEND.md               # step-by-step sending guide
└── .env.example                 # template for your .env
```

## Setup

Copy `.env.example` to `.env` and fill in what you need. Git ignores `.env`; never commit or share it.

| Setting | Needed for |
| --- | --- |
| `CLOUDINARY_URL` | `upload.py` |
| `SMTP_USER`, `SMTP_PASSWORD` | `send_mail.py` (a Gmail App Password) |

The two `SMTP_` lines are not in `.env.example`; add them yourself.

## Previewing

Open any HTML file in a browser. The v1 to v4 announcement previews load images by relative path, so keep each file next to its asset folder. The other files load images from Cloudinary. Web fonts come from Google Fonts.

To preview the registration email with a student's name filled in, run `python send_mail.py` (needs a student list) and open `preview.html`.

A browser preview does not show how email clients will render a design. Send a test email and check it on desktop and mobile, including dark mode, before any real send.

## Sending

### Registration success email

Follow [HOW_TO_SEND.md](HOW_TO_SEND.md). In short, with `students.csv` (headings `Name` and `Email`) in the project folder:

```bash
python send_mail.py                          # check the list and make preview.html (sends nothing)
python send_mail.py --test you@example.com   # send one test email
python send_mail.py --send                   # send to everyone not already sent
```

It sends at most 450 emails per run and records each one in `sent_log.csv`, so running it again does not send duplicates.

**Alternative: Google Apps Script.** [send_registration_mail.gs](margazhi_registration/send_registration_mail.gs) sends from a Google Sheet with `Name` and `Email` columns. In the sheet's Apps Script editor, add the script, then add an HTML file named `email` containing the v4 registration template. Run `sendTest` first, then `sendToAll`. It tracks progress in a `Status` column, separately from `sent_log.csv`, so use only one of the two senders for a list.

### Announcement email

Use a `_mail` file (v3 or v4). The other versions point to local images, which will not load for recipients. `send_mail.py` does not send the announcement.

The v4 sending file differs from the v4 preview in these ways:

- Image URLs point to Cloudinary.
- The body text, both buttons and "Warm regards" are images, with separate body-text images for desktop and mobile.
- Outlook gets a Trebuchet MS font fallback.

Before sending, confirm:

- [ ] **Register Now** and **Explore Events** point to the right pages. Both currently go to `https://www.iitmparadox.org/`.
- [ ] The date badge is correct. It currently reads "Dates to be announced".
- [ ] All images load in a test email.

## Uploading images to Cloudinary

```bash
python upload.py margazhi27reg_v4_support.png   # one file
python upload.py Email/assets_v4                # every image in a folder
python upload.py logo.png --replace             # overwrite a file already on Cloudinary
```

The script prints each file's link; put that link in the HTML. Without `--replace`, an existing file is not overwritten. Fonts (`.ttf`, `.otf`) can be uploaded one at a time.

Give the folder path for announcement images, because `assets_v4` alone means the registration folder when run from the project root.

## Rebuilding the images

### Announcement

Requires Python 3, [Pillow](https://pypi.org/project/pillow/) and, for v3, [NumPy](https://pypi.org/project/numpy/).

```bash
pip install pillow numpy
cd Email
python build_assets.py           # v1 -> assets/
python build_assets_v2.py        # v2 -> assets_v2/
python build_assets_v3.py        # v3 -> assets_v3/
python build_assets_v3_mail.py   # v3 sending copy -> assets_v3_mail/
python build_assets_v4.py        # v4 -> assets_v4/
```

`build_assets_v3_mail.py` also needs Node 22+ and Google Chrome. Run `build_assets_v3.py` first if the v3 artwork changed.

### Registration success

Requires Node 22+ and Google Chrome. The v4 script also needs an internet connection for the Khand font.

```bash
cd margazhi_registration
node build_assets.mjs       # -> assets/
node build_assets_v4.mjs    # -> assets_v4/
```

If Chrome is not in `C:/Program Files/Google/Chrome/Application/`, set the `CHROME` environment variable to its path.

All build scripts overwrite the images in their output folders. Rebuilding does not update Cloudinary: upload the changed images and replace their links in the HTML.

### Setup needed first (announcement scripts)

- **Brand kit path:** `build_assets.py` and the v2 to v4 scripts look for a `Margazhi/` folder in the repository root, but the artwork is in `Margazhi27_brandkit_images/`. Change `KIT` in [build_assets.py](Email/build_assets.py) to match. `build_assets_v3_mail.py` already uses the correct folder.
- **v2 and v4 textures:** these need `cloth_red_tile.png` and `parchment_warm_tile.png` from a reference folder outside the repository, expected at `../Email Temp1/Email Temp/` relative to the repository root.

### Changing the dates

Edit `DATE_KICKER`, `DATE_MAIN` and `DATE_SUB` near the top of the script for that version, then run it again. For v4, edit them in [build_assets_v4.py](Email/build_assets_v4.py).

Then update the date badge's `alt` text in the HTML. For a sending file, also upload the new image to Cloudinary and replace its URL.

### Images not covered by the scripts

No script generates these v4 announcement images, so changes to their wording need a new export:

- `margazhi27v4_body_text.png`
- `margazhi27v4_body_text_mobile.png`
- `margazhi27v4_btn_register.png`
- `margazhi27v4_btn_explore.png`
- `margazhi27v4_warm_regards.png`

If the body text changes, update both HTML versions of v4, including the image `alt` text in the sending file.
