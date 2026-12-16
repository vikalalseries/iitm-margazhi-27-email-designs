"""Uploads images or fonts to Cloudinary and prints their links.

    python upload.py margazhi27reg_v4_headline.png     one file
    python upload.py assets_v4                         every image in a folder
    python upload.py                                   whatever is listed in FILES below
    python upload.py logo.png --replace                overwrite a file already on Cloudinary


"""
import base64
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

FILES = [
    "E:\Paradox Team\Email Announcement\iitm-margazhi-27-email-designs\Email\assets_v4_dates\margazhi27v4jan_date_badge.png",
]

HERE = Path(__file__).resolve().parent
ENV_FILE = HERE / ".env"
REGISTRATION = HERE / "margazhi_registration"
SEARCH = [Path.cwd(), HERE, REGISTRATION, *sorted(REGISTRATION.glob("assets*")),
          *sorted((HERE / "Email").glob("assets*")), HERE / "Email" / "fonts"]
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
FONTS = {".ttf", ".otf"}


def find(name):
    """Returns the files meant by a file name, a path or a folder name."""
    matches = {(folder / name).resolve() for folder in SEARCH if (folder / name).exists()}
    if not matches:
        raise SystemExit(f"Not found: {name}")
    if len(matches) > 1:
        raise SystemExit(f"'{name}' is in more than one folder. Give the path:\n  "
                         + "\n  ".join(map(str, sorted(matches))))
    path = matches.pop()
    if path.is_dir():
        found = sorted(f for f in path.iterdir() if f.suffix.lower() in IMAGES)
        if not found:
            raise SystemExit(f"No images in {path}")
        return found
    if path.suffix.lower() not in IMAGES | FONTS:
        raise SystemExit(f"Only images and fonts can be uploaded, not {path.name}")
    return [path]


def credentials():
    value = os.environ.get("CLOUDINARY_URL", "")
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8-sig").splitlines():
            key, found, rest = line.partition("=")
            if found and key.strip() == "CLOUDINARY_URL" and rest.strip():
                value = rest.strip().strip("\"'")
    url = urllib.parse.urlparse(value.strip())
    if url.scheme != "cloudinary" or not (url.username and url.password and url.hostname):
        raise SystemExit(f"Set CLOUDINARY_URL=cloudinary://API_KEY:API_SECRET@CLOUD_NAME in {ENV_FILE}")
    return url


def upload(path, url, replace):
    is_font = path.suffix.lower() in FONTS
    signed = {"public_id": path.name if is_font else path.stem,
              "timestamp": str(int(time.time())),
              "overwrite": "true" if replace else "false"}
    if is_font:
        signed["type"] = "authenticated"  # text overlays only find fonts of this type
    to_sign = "&".join(f"{k}={v}" for k, v in sorted(signed.items())) + url.password
    form = dict(signed,
                api_key=url.username,
                signature=hashlib.sha1(to_sign.encode()).hexdigest(),
                file="data:application/octet-stream;base64," + base64.b64encode(path.read_bytes()).decode())
    api = f"https://api.cloudinary.com/v1_1/{url.hostname}/{'raw' if is_font else 'image'}/upload"
    with urllib.request.urlopen(api, urllib.parse.urlencode(form).encode(), timeout=120) as response:
        return json.load(response)


def main():
    arguments = sys.argv[1:]
    replace = "--replace" in arguments
    names = [a for a in arguments if a != "--replace"] or FILES
    paths = [path for name in names for path in find(name)]
    print("Files to upload:", *(f"  {p.name}" for p in paths), sep="\n")
    url = credentials()

    failed = False
    for path in paths:
        try:
            result = upload(path, url, replace)
        except urllib.error.HTTPError as error:
            print(f"\n{path.name}: FAILED ({error.code}) {error.read().decode(errors='replace')}")
            failed = True
            continue
        except urllib.error.URLError as error:
            print(f"\n{path.name}: FAILED ({error.reason})")
            failed = True
            continue
        note = "  (already there, NOT replaced; add --replace to overwrite)" if result.get("existing") else ""
        print(f"\n{path.name}{note}\n{result['secure_url']}")
    sys.exit(failed)


if __name__ == "__main__":
    main()
