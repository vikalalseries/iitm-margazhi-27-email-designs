"""Sends the "registration successful" email to every student, with their own name in it.

    python send_mail.py                          check the list and make preview.html (sends nothing)
    python send_mail.py --test you@example.com   send one test email
    python send_mail.py --send                   send to everyone not already sent
    python send_mail.py --send --limit 100       send at most 100 this time

Full instructions: HOW_TO_SEND.md
"""
import argparse
import csv
import html
import re
import smtplib
import ssl
import sys
import time
import urllib.parse
from datetime import datetime
from email.message import EmailMessage
from email.utils import formataddr, make_msgid
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "margazhi_registration" / "margazhi27_registration_success_v4.html"
ENV_FILE = HERE / ".env"
SENT_LOG = HERE / "sent_log.csv"
PREVIEW = HERE / "preview.html"

SUBJECT = "Registration successful: Paradox in Margazhi '27"
SENDER_NAME = "Team Paradox"
REPLY_TO = "support@iitmparadox.org"
DEFAULT_LIMIT = 450          # Gmail stops personal accounts at about 500 a day
PAUSE_SECONDS = 2
EMAIL_PATTERN = re.compile(r"^[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+$")


def read_env():
    values = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8-sig").splitlines():
            key, found, value = line.partition("=")
            if found and not key.lstrip().startswith("#"):
                values[key.strip()] = value.strip().strip("\"'")
    return values


def read_rows(path):
    if path.suffix.lower() == ".xlsx":
        try:
            from openpyxl import load_workbook
        except ImportError:
            raise SystemExit("To read .xlsx files run: pip install openpyxl\nOr save the sheet as CSV UTF-8.")
        sheet = load_workbook(path, read_only=True, data_only=True).active
        return [["" if cell is None else str(cell) for cell in row] for row in sheet.iter_rows(values_only=True)]
    try:
        with path.open(newline="", encoding="utf-8-sig") as file:
            return list(csv.reader(file))
    except UnicodeDecodeError:
        raise SystemExit(f"{path.name} is not UTF-8. In Excel use Save As > 'CSV UTF-8 (Comma delimited)'.")


def read_students(path):
    """Returns (students, problems). Needs the headings Name and Email in the first row."""
    if not path.exists():
        raise SystemExit(f"Student list not found: {path}")
    rows = read_rows(path)
    headings = [h.strip().lower() for h in rows[0]] if rows else []
    if "name" not in headings or "email" not in headings:
        raise SystemExit(f"The first row of {path.name} needs the headings Name and Email.")
    name_at, email_at = headings.index("name"), headings.index("email")

    students, problems, seen = [], [], set()
    for number, row in enumerate(rows[1:], start=2):
        name = " ".join(row[name_at].split()) if name_at < len(row) else ""
        address = row[email_at].strip() if email_at < len(row) else ""
        if not name and not address:
            continue
        if not name:
            problems.append(f"row {number}: name is missing ({address})")
        elif not EMAIL_PATTERN.match(address):
            problems.append(f"row {number}: email looks wrong ({address or 'empty'})")
        elif address.lower() in seen:
            problems.append(f"row {number}: duplicate email, skipped ({address})")
        else:
            seen.add(address.lower())
            students.append((name, address))
    return students, problems


def load_template():
    template = TEMPLATE.read_text(encoding="utf-8")
    if "{{NameInUrl}}" not in template or "{{Name}}" not in template:
        raise SystemExit(f"{TEMPLATE.name} has lost a placeholder. The greeting link needs {{{{NameInUrl}}}} "
                         "and its description needs {{Name}}.\nOtherwise every student gets the same name.")
    if re.search(r'src="(?!https://)', template):
        raise SystemExit(f"{TEMPLATE.name} has an image that is not an https:// link. Students could not see it.")
    return template


def personalise(template, name):
    # Cloudinary needs commas and slashes inside the greeting text encoded twice
    in_url = urllib.parse.quote(name, safe="").replace("%2C", "%252C").replace("%2F", "%252F")
    return template.replace("{{NameInUrl}}", in_url).replace("{{Name}}", html.escape(name))


def build_message(template, name, address, sender):
    message = EmailMessage()
    message["Subject"] = SUBJECT
    message["From"] = formataddr((SENDER_NAME, sender))
    message["To"] = formataddr((name, address))
    message["Reply-To"] = REPLY_TO
    message["Message-ID"] = make_msgid(domain=sender.split("@")[-1])
    message.set_content(
        f"Hey {name},\n\n"
        "You're officially in! Your registration for Paradox in Margazhi '27 has been confirmed.\n"
        "Further updates and event schedules will be shared on your student email and our official "
        "social media channels.\n\n"
        "With warmth & celebration,\nTeam Paradox\n\n"
        f"This is an automated email. For support and queries: {REPLY_TO}\n")
    message.add_alternative(personalise(template, name), subtype="html")
    return message


def connect():
    env = read_env()
    user = env.get("SMTP_USER", "")
    password = env.get("SMTP_PASSWORD", "").replace(" ", "")
    if not user or not password:
        raise SystemExit(f"Fill in SMTP_USER and SMTP_PASSWORD in {ENV_FILE}")
    server = smtplib.SMTP_SSL(env.get("SMTP_HOST") or "smtp.gmail.com", 465,
                              context=ssl.create_default_context(), timeout=60)
    try:
        server.login(user, password)
    except smtplib.SMTPAuthenticationError:
        raise SystemExit("Gmail refused the login. SMTP_PASSWORD must be an App Password, not your normal "
                         "password. See HOW_TO_SEND.md.")
    return server, user


def already_sent():
    if not SENT_LOG.exists():
        return set()
    with SENT_LOG.open(newline="", encoding="utf-8") as file:
        return {row["email"].lower() for row in csv.DictReader(file)}


def record(name, address):
    new = not SENT_LOG.exists()
    with SENT_LOG.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if new:
            writer.writerow(["time", "name", "email"])
        writer.writerow([datetime.now().isoformat(timespec="seconds"), name, address])


def send_all(template, pending, limit):
    batch = pending[:limit]
    print(f"\nAbout to send '{SUBJECT}' to {len(batch)} students.")
    if input("Type SEND to confirm: ").strip() != "SEND":
        raise SystemExit("Cancelled. Nothing was sent.")

    server, sender = connect()
    sent, failed = 0, []
    try:
        for number, (name, address) in enumerate(batch, start=1):
            try:
                server.send_message(build_message(template, name, address, sender))
            except smtplib.SMTPRecipientsRefused:
                failed.append(f"{address}: address refused")
                continue
            except (smtplib.SMTPException, OSError) as error:
                # a dropped connection or a daily limit: stop, so nothing is sent twice or lost silently
                print(f"\nStopped at {address}: {error}\nRun the same command again later to continue.")
                break
            record(name, address)
            sent += 1
            print(f"[{number}/{len(batch)}] sent to {address}")
            time.sleep(PAUSE_SECONDS)
    except KeyboardInterrupt:
        print("\nStopped by you. Run the same command again to continue.")
    finally:
        try:
            server.quit()
        except (smtplib.SMTPException, OSError):
            pass

    print(f"\nSent: {sent} | Refused: {len(failed)} | Still waiting: {len(pending) - sent - len(failed)}")
    for line in failed:
        print("  " + line)


def main():
    parser = argparse.ArgumentParser(description="Send the registration email.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--test", metavar="EMAIL", help="send one test email to this address")
    mode.add_argument("--send", action="store_true", help="send to every student not already sent")
    parser.add_argument("--list", default=str(HERE / "students.csv"), help="student list (.csv or .xlsx)")
    parser.add_argument("--name", default="Test Student", help="name used in the test email")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT, help="most emails to send in this run")
    options = parser.parse_args()
    template = load_template()

    if options.test:
        if not EMAIL_PATTERN.match(options.test):
            raise SystemExit(f"That is not an email address: {options.test}")
        server, sender = connect()
        with server:
            server.send_message(build_message(template, options.name, options.test, sender))
        print(f"Test sent to {options.test}. It was not added to the sent log.")
        return

    students, problems = read_students(Path(options.list))
    done = already_sent()
    pending = [(name, address) for name, address in students if address.lower() not in done]
    print(f"Students in list: {len(students)} | already sent: {len(students) - len(pending)} | "
          f"to send: {len(pending)}")
    if problems:
        print(f"Rows that will NOT be sent ({len(problems)}):", *("  " + p for p in problems), sep="\n")
    if not pending:
        return

    if options.send:
        send_all(template, pending, max(options.limit, 0))
    else:
        PREVIEW.write_text(personalise(template, pending[0][0]), encoding="utf-8")
        print(f"\nNothing was sent. Open {PREVIEW.name} to see the email for {pending[0][0]}.")


if __name__ == "__main__":
    sys.exit(main())
