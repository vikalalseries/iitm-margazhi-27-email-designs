// Images for the version 4 "registration successful" email.
// Run:  node build_assets_v4.mjs   (needs Node 22+, Google Chrome and internet for the Khand font)
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = fileURLToPath(new URL('.', import.meta.url));
const OUT = join(HERE, 'assets_v4');
mkdirSync(OUT, { recursive: true });
const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';

const font = (family, file, weight) => `@font-face { font-family:'${family}'; font-weight:${weight}; `
    + `src:url(data:font/ttf;base64,${readFileSync(join(HERE, '../Email/fonts', file)).toString('base64')}); }`;

const message = id => `<div class="asset message" id="${id}">
<p><b style="color:#B81D6B">You're officially in!</b> Your registration for <b>Paradox in</b> <br><b>Margazhi&nbsp;'27</b> has been confirmed. Get ready for an <br>unforgettable experience filled with grand celebrations, <br>fierce rivalries and endless memories.</p>
<p>All further updates and event schedules will be shared <br>directly on your <b>student email</b> and our official <b>social</b> <br><b>media channels</b>.</p>
</div>`;

const page = `<!DOCTYPE html><meta charset="UTF-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Khand:wght@400;500;600;700&display=block">
<style>
${font('Staatliches', 'Staatliches-Regular.ttf', 400)}
${font('Teko', 'Teko.ttf', '300 700')}
body { margin:0; width:700px; color:#2B1836; font-family:'Khand'; }
.asset { display:block; width:max-content; box-sizing:border-box; margin:0 0 20px 0; white-space:nowrap; text-align:center; }

#headline { width:480px; color:#4A145E; font-family:'Teko'; font-weight:700; padding:2px 0 4px 0; }
.eyebrow { font-family:'Staatliches'; font-weight:400; font-size:19px; letter-spacing:3px; line-height:23px; color:#B81D6B; margin-bottom:10px; }
.big { font-size:70px; line-height:56px; letter-spacing:1.5px; }
.rose { color:#B81D6B; margin-top:8px; }

.message { font-weight:500; line-height:1.5; text-align:left; }
.message p { margin:0 0 12px 0; }
.message p:last-child { margin:0; }
.message b { font-weight:700; color:#4A145E; }
#message_desktop { font-size:19px; }
#message_mobile { width:320px; white-space:normal; font-size:17.5px; }
#message_mobile br { display:none; }
</style>

<div class="asset" id="headline">
<div class="eyebrow">WELCOME TO MARGAZHI '27</div>
<div class="big">REGISTRATION</div>
<div class="big rose">SUCCESSFUL!</div>
</div>

${['message_desktop', 'message_mobile'].map(message).join('\n')}

<div class="asset" id="closing" style="font-size:22px; font-weight:500; line-height:28px; padding:0 4px">With warmth &amp; celebration,</div>

<div class="asset" id="support" style="font-size:16px; font-weight:500; line-height:24px; padding:0 4px">
This is an automated email. Please do not reply directly to this message.<br>
<span style="font-weight:700; color:#4A145E">For support &amp; queries: <u>support@iitmparadox.org</u></span></div>`;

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
    writeFileSync(join(OUT, `margazhi27reg_v4_${id === 'headline' ? id + '_v2' : id}.png`), Buffer.from(shot.data, 'base64'));
    console.log(`${`margazhi27reg_v4_${id}.png`.padEnd(34)} shows at ${width}x${height}`);
}

await send('Browser.close').catch(() => {});
ws.close();
await new Promise(r => chrome.exitCode === null ? chrome.once('exit', r) : r());
rmSync(temp, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 });
