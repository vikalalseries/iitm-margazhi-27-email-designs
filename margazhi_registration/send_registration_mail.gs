const SUBJECT = 'Registration successful: Paradox in Margazhi \'27';
const SENDER_NAME = 'Team Paradox';
const REPLY_TO = 'support@iitmparadox.org';

function sendTest() {
  const me = Session.getActiveUser().getEmail();
  sendOne_(template_(), 'Test Student', me);
  Logger.log('Test sent to ' + me);
}

function sendToAll() {
  const sheet = SpreadsheetApp.getActiveSheet();
  const rows = sheet.getDataRange().getValues();
  const headings = rows[0].map(h => String(h).trim().toLowerCase());
  const nameCol = headings.indexOf('name');
  const emailCol = headings.indexOf('email');
  if (nameCol < 0 || emailCol < 0) throw new Error('Row 1 needs the headings "Name" and "Email".');

  let statusCol = headings.indexOf('status');
  if (statusCol < 0) {
    statusCol = headings.length;
    sheet.getRange(1, statusCol + 1).setValue('Status');
  }

  const template = template_();
  const done = new Set(rows.filter(r => r[statusCol] === 'Sent').map(r => String(r[emailCol]).trim().toLowerCase()));
  let quota = MailApp.getRemainingDailyQuota();
  let sent = 0;

  for (let i = 1; i < rows.length && quota > 0; i++) {
    if (rows[i][statusCol] === 'Sent') continue;
    const name = String(rows[i][nameCol]).trim();
    const email = String(rows[i][emailCol]).trim();
    const status = sheet.getRange(i + 1, statusCol + 1);

    if (!name || !email) { status.setValue('Skipped: name or email missing'); continue; }
    if (done.has(email.toLowerCase())) { status.setValue('Skipped: duplicate email'); continue; }

    try {
      sendOne_(template, name, email);
      status.setValue('Sent');
      done.add(email.toLowerCase());
      sent++;
      quota--;
    } catch (error) {
      status.setValue('Failed: ' + error.message);
    }
    SpreadsheetApp.flush();
  }
  Logger.log('Sent ' + sent + '. Emails left in today\'s quota: ' + quota);
}

function template_() {
  return HtmlService.createHtmlOutputFromFile('email').getContent();
}

function sendOne_(template, name, email) {
  const nameInUrl = encodeURIComponent(name).replace(/%2C/g, '%252C').replace(/%2F/g, '%252F');
  const safeName = name.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const html = template.split('{{NameInUrl}}').join(nameInUrl).split('{{Name}}').join(safeName);
  const text = 'Hey ' + name + ',\n\nYour registration for Paradox in Margazhi \'27 has been confirmed. ' +
    'Further updates and event schedules will be shared on your student email and our official social media channels.\n\nTeam Paradox';

  MailApp.sendEmail(email, SUBJECT, text, { htmlBody: html, name: SENDER_NAME, replyTo: REPLY_TO });
}
