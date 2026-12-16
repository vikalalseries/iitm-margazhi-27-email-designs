// Draws the v4 announcement body text as transparent PNGs, with and without the
// "Explore the event line-up" paragraph. Writes to ./assets_v4_dates at 3x size.
// Run:  node build_text_v4_dates.mjs
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = fileURLToPath(new URL('.', import.meta.url));
const OUT = join(HERE, 'assets_v4_dates');
mkdirSync(OUT, { recursive: true });
const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';

const font = (family, file, weight) => `@font-face { font-family:'${family}'; font-weight:${weight}; `
    + `src:url(data:font/ttf;base64,${readFileSync(join(HERE, 'fonts', file)).toString('base64')}); }`;

const explore = '<p>Explore the event line-up, choose your favourites and complete your registration using the buttons below.</p>';
const message = (id, width, withEvents) => `<div class="asset message ${id.includes('mobile') ? 'mobile' : ''}" id="${id}" style="width:${width}px">
<h1>Greetings from Team Paradox!</h1>
<p>We are pleased to announce that registrations for <b>Paradox in Margazhi&nbsp;'27</b> are now open across all domains. Students of the IIT Madras BS Degree community are invited to register for their preferred events.</p>
<p><b>Margazhi '27</b> brings together <b class="s">Sports</b>, <b class="c">Cultural</b> and <b>Technical</b> events, offering you the opportunity to showcase your talent, skills and competitive spirit.</p>
${withEvents ? explore : ''}</div>`;

const page = `<!DOCTYPE html><meta charset="UTF-8"><style>
${font('Staatliches', 'Staatliches-Regular.ttf', 400)}
${font('Khand', 'Khand-Regular.ttf', 400)}
${font('Khand', 'Khand-Bold.ttf', 700)}
body { margin:0; width:700px; color:#2B1836; font-family:'Khand'; }
.asset { display:block; margin:0 0 20px 0; box-sizing:border-box; }
.message { font-size:22px; line-height:1.3; letter-spacing:0.3px; }
.message h1 { font-family:'Staatliches'; font-weight:400; color:#4A145E; font-size:27px; line-height:1.15; letter-spacing:0.8px; margin:0 0 12px 0; }
.message p { margin:0 0 12px 0; }
.message p:last-child { margin:0; }
.message b { font-weight:700; color:#4A145E; }
.message b.s { color:#053469; } .message b.c { color:#B81D6B; }
.message.mobile { font-size:19.6px; } .message.mobile h1 { font-size:24.5px; }
</style>
${message('body_text_full', 488, true)}
${message('body_text_mobile_full', 320, true)}
${message('body_text_noevents', 488, false)}
${message('body_text_mobile_noevents', 320, false)}`;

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
ws.addEventListener('message', e => { const msg = JSON.parse(e.data); pending.get(msg.id)?.(msg); });
const send = (method, params = {}) => new Promise((resolve, reject) => {
    const id = ++nextId;
    pending.set(id, m => m.error ? reject(new Error(m.error.message)) : resolve(m.result));
    ws.send(JSON.stringify({ id, method, params }));
});
const evaluate = async expression =>
    (await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result.value;

await send('Emulation.setDeviceMetricsOverride', { width: 700, height: 2400, deviceScaleFactor: 3, mobile: false });
await send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
await send('Page.enable');
await send('Page.navigate', { url: pathToFileURL(join(temp, 'text.html')).href });
for (let i = 0; await evaluate(`location.protocol !== 'file:' || document.readyState !== 'complete'`); i++) {
    if (i > 200) throw new Error('Page did not finish loading');
    await new Promise(r => setTimeout(r, 100));
}
const assets = await evaluate(`(async () => {
    await Promise.all(['22px Khand', '600 22px Khand', '700 22px Khand', '22px Staatliches'].map(f => document.fonts.load(f)));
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
    writeFileSync(join(OUT, `margazhi27v4jan_${id}.png`), Buffer.from(shot.data, 'base64'));
    console.log(`margazhi27v4jan_${id}.png shows at ${width}x${height}`);
}
await send('Browser.close').catch(() => {});
ws.close();
await new Promise(r => chrome.exitCode === null ? chrome.once('exit', r) : r());
rmSync(temp, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 });
