# How to send the registration email

`send_mail.py` sends [the v4 registration email](margazhi_registration/margazhi27_registration_success_v4.html) to every student in your list, each with their own name.

You do not paste or edit any HTML. Run every command from the project folder, in the VS Code terminal.

## Step 1: Get a Gmail App Password (once)

The script signs in to the Gmail account the emails will come from. Gmail does not accept your normal password here.

1. Sign in to that Google account.
2. Open **Manage your Google Account → Security** and turn on **2-Step Verification**.
3. Open <https://myaccount.google.com/apppasswords>.
4. Create an app password (any name, such as `margazhi mail`).
5. Copy the 16 characters.

If the App Passwords page is not available, a college or company account may have it turned off. Ask its administrator, or use another account.

## Step 2: Add it to `.env` (once)

Open `.env` and fill in these two lines:

```
SMTP_USER=youraddress@gmail.com
SMTP_PASSWORD=abcdefghijklmnop
```

Git ignores `.env`. Never share it or paste the password into a chat. When the sending is finished, you can delete the app password in your Google account.

## Step 3: Make the student list

Create `students.csv` in the project folder, next to `send_mail.py`. The first row must be the headings `Name` and `Email`:

```
Name,Email
Priya Sharma,priya@example.com
Rahul Verma,rahul@example.com
```

From Excel: put the two headings in row 1, then **File → Save As → CSV UTF-8 (Comma delimited)**.

To use an `.xlsx` file directly, run `pip install openpyxl` once, then add `--list students.xlsx` to the commands below.

Git ignores `students.csv` and `students.xlsx`, so student details are not committed.

## Step 4: Check the list (sends nothing)

```powershell
python send_mail.py
```

It shows how many students will get the email, lists rows with a missing name, a wrong address or a duplicate, and creates `preview.html`. Fix the listed rows, then open `preview.html` in your browser.

## Step 5: Send a test to yourself

```powershell
python send_mail.py --test youraddress@gmail.com --name "Your Name"
```

Open it on **both your computer and your phone** and check:

- [ ] The greeting shows the name correctly.
- [ ] All images appear.
- [ ] The text is a comfortable size.
- [ ] The social media buttons and website link open.
- [ ] It did not go to Spam.

## Step 6: Send to everyone

```powershell
python send_mail.py --send
```

Type `SEND` when asked. It sends one email every 2 seconds, so 500 students take about 17 minutes. Keep the computer on and connected.

To try a small batch first:

```powershell
python send_mail.py --send --limit 5
```

## Daily limit

Gmail limits how many emails an account can send in a day: about **500** for a personal account and about **2,000** for Google Workspace.

The script sends at most 450 per run. If you have more students, run the same command again the next day. On a Workspace account you can raise it, for example `--limit 1500`.

## Stopping and continuing

Every successful send is written to `sent_log.csv`. Running the command again skips those students, so nobody gets it twice. Press **Ctrl+C** to stop.

- Do not delete `sent_log.csv` while sending is unfinished.
- For a **new** event or a new email, delete or rename it first.
- "Sent" means Gmail accepted the email. Check the inbox for bounce messages about wrong addresses.

## If something goes wrong

| Message | What to do |
| --- | --- |
| `Fill in SMTP_USER and SMTP_PASSWORD` | Complete step 2 and save `.env`. |
| `Gmail refused the login` | Use the App Password, not your normal password. |
| `Student list not found` | Check that `students.csv` is next to `send_mail.py`. |
| `needs the headings Name and Email` | Fix the first row of the list. |
| `has lost a placeholder` | The greeting link must contain `{{NameInUrl}}`, not a real name. |
| `Stopped at ... limit` | The daily limit is reached. Run it again tomorrow. |
| `python` is not recognised | Install Python, or try `py send_mail.py`. |
