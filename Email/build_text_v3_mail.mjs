// Draws the text of version 3 as transparent PNGs, using headless Chrome.
// Called by build_assets_v3_mail.py. Writes to ./assets_v3_mail at 3x size.
import { spawn } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = fileURLToPath(new URL('.', import.meta.url));
const OUT = join(HERE, 'assets_v3_mail');
const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';

const font = (family, file, weight) => `@font-face { font-family:'${family}'; font-weight:${weight}; `
    + `src:url(data:font/ttf;base64,${readFileSync(join(HERE, 'fonts', file)).toString('base64')}); }`;

const greeting = 'Greetings from Team Paradox!';
const paragraphs = `
<p>We are pleased to announce that registrations for <b>Paradox in Margazhi&nbsp;'27</b> are now open across all domains. Students of the IIT Madras BS Degree community are invited to register for their preferred events.</p>
<p><b>Margazhi '27</b> brings together <b style="background:#FF69AF; padding:0 2px">Sports</b>, <b style="background:#8DABCF; padding:0 2px">Cultural</b> and <b style="background:#F8E9D9; padding:0 2px">Technical</b> events, offering you the opportunity to showcase your talent, skills and competitive spirit.</p>
<p>Explore the event line-up, choose your favourites and complete your registration using the buttons below.</p>`;
const message = (id, width) => `<div class="asset message" id="${id}" style="width:${width}px">
<h1>${greeting}</h1>${paragraphs}</div>`;

const star = '<span style="color:#FF69AF; font-size:13px">★</span>';
const button = (id, label, fill) =>
    `<div class="asset button" id="${id}" style="background:${fill}">${label}</div>`;
const social = (id, label) => `<div class="asset social" id="social_${id}">${label}</div>`;

const page = `<!DOCTYPE html><meta charset="UTF-8"><style>
${font('Staatliches', 'Staatliches-Regular.ttf', 400)}
${font('Teko', 'Teko.ttf', '300 700')}
body { margin:0; width:700px; color:#053469; font-family:'Teko'; }
.asset { display:block; width:max-content; box-sizing:border-box; margin:0 0 20px 0; white-space:nowrap; }
.caps, .button, .social, h1 { font-family:'Staatliches'; font-weight:400; }
.message { white-space:normal; background:#FFFFFF; border:solid #053469; border-width:3px 7px 7px 3px; padding:20px 18px 16px 18px; font-size:22px; line-height:1.3; letter-spacing:0.3px; }
.message h1 { font-size:27px; line-height:1.15; letter-spacing:0.8px; margin:0 0 12px 0; padding:0 0 8px 0; border-bottom:4px solid #FF69AF; }
.message p { margin:0 0 12px 0; }
.message p:last-child { margin:0; }
.message b { font-weight:600; }
#body_text_single { font-size:23px; }
#body_text_single h1 { font-size:29px; }
.button { width:210px; text-align:center; text-transform:uppercase; font-size:25px; line-height:1.15; letter-spacing:1.5px; padding:14px 2px 11px 2px; border:solid #053469; border-width:3px 7px 7px 3px; border-radius:4px; }
.social { font-size:16px; letter-spacing:0.8px; line-height:22px; padding:6px 14px 4px 14px; background:#F8E9D9; border:solid #FF69AF; border-width:0 4px 4px 0; border-radius:3px; }
</style>
<div class="asset caps" id="header" style="color:#F8E9D9; font-size:18px; letter-spacing:4px; line-height:24px; padding:0 4px">${star}&nbsp; Team Paradox Presents &nbsp;${star}</div>
${message('body_text', 500)}
${message('body_text_mobile', 346)}
${message('body_text_single', 440)}
${button('btn_register', 'Register Now', '#FF69AF')}
${button('btn_explore', 'Explore Events', '#FFFFFF')}
<div class="asset" id="warm_regards" style="font-size:22px; font-weight:500; line-height:28px; padding:0 4px">Warm regards,</div>
${social('instagram', 'Instagram')}
${social('linkedin', 'LinkedIn')}
${social('youtube', 'YouTube')}
${social('whatsapp', 'WhatsApp')}
<div class="asset caps" id="website" style="color:#FF69AF; font-size:17px; letter-spacing:1.5px; line-height:24px; padding:0 4px">www.iitmparadox.org</div>
<div class="asset" id="copyright" style="color:#F8E9D9; font-size:15px; letter-spacing:0.5px; line-height:20px; padding:0 4px">&copy; 2026 Team Paradox, IIT Madras BS Degree Program. All rights reserved.</div>`;

// ── Chrome over the DevTools protocol ──
const temp = mkdtempSync(join(tmpdir(), 'm27-'));
writeFileSync(join(temp, 'text.html'), page);
const chrome = spawn(CHROME, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${join(temp, 'profile')}`,
    '--hide-scrollbars', '--no-first-run', 'about:blank']);
const port = await new Promise((resolve, reject) => {
    chrome.on('error', reject);
    chrome.stderr.on('data', d => {
        const m = String(d).match(/ws:\/\/127\.0\.0\.1:(\d+)/);
        if (m) resolve(m[1]);
    });
});
const targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener('open', r));
const pending = new Map();
let nextId = 0;
ws.addEventListener('message', e => {
    const msg = JSON.parse(e.data);
    pending.get(msg.id)?.(msg);
});
const send = (method, params = {}) => new Promise((resolve, reject) => {
    const id = ++nextId;
    pending.set(id, m => m.error ? reject(new Error(m.error.message)) : resolve(m.result));
    ws.send(JSON.stringify({ id, method, params }));
});
const evaluate = async expression =>
    (await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result.value;

await send('Emulation.setDeviceMetricsOverride', { width: 700, height: 1800, deviceScaleFactor: 3, mobile: false });
await send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
await send('Page.enable');
await send('Page.navigate', { url: pathToFileURL(join(temp, 'text.html')).href });
for (let i = 0; await evaluate(`location.protocol !== 'file:' || document.readyState !== 'complete'`); i++) {
    if (i > 200) throw new Error('Page did not finish loading');
    await new Promise(r => setTimeout(r, 100));
}

const assets = await evaluate(`(async () => {
    await Promise.all(['22px Teko', '600 22px Teko', '22px Staatliches'].map(f => document.fonts.load(f)));
    await document.fonts.ready;
    return [...document.querySelectorAll('.asset')].map(el => {
        const r = el.getBoundingClientRect();
        return { id: el.id, x: r.left, y: r.top, width: Math.ceil(r.width), height: Math.ceil(r.height) };
    });
})()`);

for (const { id, x, y, width, height } of assets) {
    const shot = await send('Page.captureScreenshot', {
        format: 'png', captureBeyondViewport: true, clip: { x, y, width, height, scale: 1 },
    });
    writeFileSync(join(OUT, `margazhi27v3_${id}.png`), Buffer.from(shot.data, 'base64'));
    console.log(`${`margazhi27v3_${id}.png`.padEnd(34)} shows at ${width}x${height}`);
}

await send('Browser.close').catch(() => {});
ws.close();
await new Promise(r => chrome.exitCode === null ? chrome.once('exit', r) : r());
rmSync(temp, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 });
