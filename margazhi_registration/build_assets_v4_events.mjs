// Message text for the Cultural and Technical "registration successful" emails (same style as v4).
// Run:  node build_assets_v4_events.mjs   (needs Node 22+, Google Chrome and internet for the Khand font)
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = fileURLToPath(new URL('.', import.meta.url));
const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';

const font = (family, file, weight) => `@font-face { font-family:'${family}'; font-weight:${weight}; `
    + `src:url(data:font/ttf;base64,${readFileSync(join(HERE, '../Email/fonts', file)).toString('base64')}); }`;

const EVENTS = { sports: 'Sports', technical: 'Technical' };
const message = (key, label) => `<div class="asset message" id="${key}_message">
<p>We are pleased to inform you that your registration for the <b>${label}</b> event at <b>Margazhi&nbsp;'27</b> has been captured <b style="color:#B81D6B">successfully</b>.</p>
<p>Thank you for participating! We look forward to seeing you at the event.</p>
</div>`;

const page = `<!DOCTYPE html><meta charset="UTF-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Khand:wght@400;500;600;700&display=block">
<style>
body { margin:0; width:700px; color:#2B1836; font-family:'Khand'; }
.asset { display:block; width:320px; box-sizing:border-box; margin:0 0 20px 0; text-align:left; }
.message { font-weight:500; line-height:1.5; font-size:17.5px; }
.message p { margin:0 0 12px 0; }
.message p:last-child { margin:0; }
.message b { font-weight:700; color:#4A145E; }
</style>
${Object.entries(EVENTS).map(([k, v]) => message(k, v)).join('\n')}`;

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
    await Promise.all(['500 17px Khand', '700 17px Khand'].map(f => document.fonts.load(f)));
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
    const folder = join(HERE, '..', `margazhi_${id.split('_')[0]}_registration`);
    writeFileSync(join(folder, `margazhi27reg_${id}.png`), Buffer.from(shot.data, 'base64'));
    console.log(`margazhi27reg_${id}.png shows at ${width}x${height}`);
}

await send('Browser.close').catch(() => {});
ws.close();
await new Promise(r => chrome.exitCode === null ? chrome.once('exit', r) : r());
rmSync(temp, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 });
