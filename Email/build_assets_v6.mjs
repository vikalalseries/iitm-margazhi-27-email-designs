// Builds the v6 (#110418 background) text images as transparent PNGs at 3x, to ./assets_v6
// Run:  node build_assets_v6.mjs
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = fileURLToPath(new URL('.', import.meta.url));
const OUT = join(HERE, 'assets_v6');
mkdirSync(OUT, { recursive: true });
const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const font = (family, file, weight) => `@font-face { font-family:'${family}'; font-weight:${weight}; `
    + `src:url(data:font/ttf;base64,${readFileSync(join(HERE, 'fonts', file)).toString('base64')}); }`;

// Palette taken from the black M'27 / Margazhi logo
const BLACK = '#110418', PINK = '#FF69AF', CREAM = '#F8E9D9', WHITE = '#FFFFFF', BLUE = '#8DABCF', LILAC = '#C98BAE';

const message = (id, width) => `<div class="asset message ${id.includes('mobile') ? 'mobile' : ''}" id="${id}" style="width:${width}px">
<h1>Greetings from Team Paradox!</h1>
<p>Event registrations for <b>Paradox in Margazhi ’27</b> are now officially open across all domains! Students can register for their preferred events and become a part of this exciting celebration of the IIT Madras BS Degree community.</p>
<p>Paradox in Margazhi brings together a diverse range of <b>Cultural, Esports, and Technical events</b>, offering students an opportunity to showcase their talents, demonstrate their skills, and embrace the spirit of healthy competition.</p>
<p>Please note that certain events and preliminary rounds may take place before the official fest dates, while some competitions may require early submissions. Participants are encouraged to carefully review the respective event guidelines and timelines.</p>
<p>Upon successful registration, you will receive a <b>confirmation email</b>, which will serve as official confirmation of your registration for the respective event.</p>
<p class="note">Explore the events, pick your favourites, and click the button below to register and be a part of Paradox in Margazhi ’27!</p>
</div>`;

const dia = '<i class="d"></i>';
const page = `<!DOCTYPE html><meta charset="UTF-8"><style>
${font('Staatliches', 'Staatliches-Regular.ttf', 400)}
${font('Khand', 'Khand-Regular.ttf', 400)}
${font('Khand', 'Khand-Bold.ttf', 700)}
${font('Teko', 'Teko.ttf', '300 700')}
${font('Unbounded', 'Unbounded.ttf', '200 900')}
body { margin:0; width:700px; color:${CREAM}; font-family:'Khand'; }
.asset { display:block; margin:0 0 20px 0; box-sizing:border-box; }
.message { font-size:22px; line-height:1.3; letter-spacing:0.3px; }
.message h1 { font-family:'Staatliches'; font-weight:400; color:${PINK}; font-size:27px; line-height:1.15; letter-spacing:0.8px; margin:0 0 12px 0; }
.message p { margin:0 0 12px 0; } .message p:last-child { margin:0; }
.message b { font-weight:700; color:${WHITE}; } .message b.s { color:${BLUE}; } .message b.c { color:${PINK}; }
.message p.note { color:${PINK}; font-weight:700; margin-top:14px; }
.message.mobile { font-size:19.6px; } .message.mobile h1 { font-size:24.5px; }
/* headline: lighter Teko weight (500, was 700) */
#headline { width:500px; text-align:center; font-family:'Teko'; font-weight:500; }
#headline .eyebrow { font-family:'Staatliches'; font-weight:400; font-size:21px; letter-spacing:3px; color:${PINK}; line-height:24px; margin-bottom:26px; }
#headline .l { font-size:96px; line-height:70px; letter-spacing:1.5px; color:${CREAM}; white-space:nowrap; display:block; }
#headline .l.second { margin-top:12px; } #headline .o { color:${PINK}; }
.btn { width:250px; height:65px; border-radius:14px; display:flex; align-items:center; justify-content:center; font-family:'Teko'; font-weight:600; font-size:27px; letter-spacing:2.3px; text-transform:uppercase; padding-top:3px; }
#btn_register { background:${PINK}; color:${BLACK}; border:2px solid ${PINK}; }
#warm_regards { width:120px; text-align:center; font-size:22px; line-height:26px; color:${CREAM}; }
#signoff { width:220px; text-align:center; font-family:'Staatliches'; font-size:33px; line-height:37px; letter-spacing:2px; color:${CREAM}; }
#signoff span { color:${PINK}; }
#date_badge { width:440px; height:114px; border-radius:14px; background:#3A1B2D; position:relative; text-align:center; }
#date_badge::before { content:''; position:absolute; inset:6px; border:1.5px solid ${PINK}; border-radius:10px; }
#date_badge .k { position:absolute; top:19px; left:0; right:0; font-family:'Unbounded'; font-weight:800; font-size:11px; letter-spacing:2.5px; color:${PINK}; }
#date_badge .m { position:absolute; top:38px; left:0; right:0; font-family:'Staatliches'; font-size:40px; line-height:44px; letter-spacing:1px; color:${CREAM}; }
#date_badge .s { position:absolute; top:85px; left:0; right:0; font-family:'Unbounded'; font-weight:500; font-size:9.5px; letter-spacing:1px; color:${LILAC}; }
#ribbon { width:578px; height:32px; display:flex; align-items:center; justify-content:center; gap:18px; font-family:'Staatliches'; font-size:23px; letter-spacing:2.5px; color:${BLACK}; }
#ribbon .d { width:8px; height:14px; background:${BLACK}; transform:skewX(0); clip-path:polygon(50% 0,100% 50%,50% 100%,0 50%); display:inline-block; }
#ribbon .d.s { width:5px; height:9px; }
</style>
<div class="asset" id="headline"><div class="eyebrow">PARADOX IN MARGAZHI '27</div><span class="l">REGISTRATIONS</span><span class="l second">ARE NOW <span class="o">OPEN</span></span></div>
${message('body_text', 488)}
${message('body_text_mobile', 320)}
<div class="asset btn" id="btn_register">Register Now</div>
<div class="asset" id="warm_regards">Warm regards,</div>
<div class="asset" id="signoff">TEAM <span>PARADOX</span></div>
<div class="asset" id="date_badge"><div class="k">SAVE THE DATE</div><div class="m">23 – 26 JANUARY</div><div class="s">PARADOX &nbsp;•&nbsp; IIT MADRAS BS DEGREE</div></div>
<div class="asset" id="ribbon"><i class="d s"></i><i class="d"></i><span>SPORTS &nbsp;•&nbsp; CULTURALS &nbsp;•&nbsp; TECHNICALS</span><i class="d"></i><i class="d s"></i></div>
<script>
function fit() { // size each headline line so REGISTRATIONS is 450px wide
  const ls = [...document.querySelectorAll('#headline .l')];
  let size = 96; ls[0].style.fontSize = size + 'px';
  size = size * 450 / ls[0].getBoundingClientRect().width;
  ls.forEach(l => l.style.fontSize = size + 'px');
  ls.forEach(l => l.style.lineHeight = size * 0.73 + 'px');
}
</script>`;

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
    await Promise.all(['22px Khand', '700 22px Khand', '22px Staatliches', '500 22px Teko', '700 22px Unbounded', '500 22px Unbounded'].map(f => document.fonts.load(f)));
    await document.fonts.ready;
    fit();
    return [...document.querySelectorAll('.asset')].map(el => {
        const r = el.getBoundingClientRect();
        return { id: el.id, x: r.left, y: r.top, width: Math.ceil(r.width), height: Math.ceil(r.height) };
    });
})()`);
const only = process.argv.slice(2); // optional asset ids, e.g. body_text body_text_mobile
for (const { id, x, y, width, height } of assets.filter(a => !only.length || only.includes(a.id))) {
    // body copy is large: 2x (desktop) / 2.5x (mobile) stays sharp at a fraction of the 3x size
    const scale = { body_text: 2 / 3, body_text_mobile: 2.5 / 3 }[id] || 1;
    const shot = await send('Page.captureScreenshot', {
        format: 'png', captureBeyondViewport: true, clip: { x, y, width, height, scale },
    });
    writeFileSync(join(OUT, `margazhi27v6_${id}.png`), Buffer.from(shot.data, 'base64'));
    console.log(`margazhi27v6_${id}.png shows at ${width}x${height}`);
}
await send('Browser.close').catch(() => {});
ws.close();
await new Promise(r => chrome.exitCode === null ? chrome.once('exit', r) : r());
rmSync(temp, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 });
