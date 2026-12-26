// Headless Chrome driver of the stick-figure engine. Run from a reel folder (the one that holds web/):
//   node render.js stills 1.5,3.2 [out-dir]     frames at those seconds -> <out-dir>/s_1.50.jpg (default stills/)
//   node render.js segments 0,4,8               those shots -> seg/shot_00.mp4 ... (one worker of a parallel render)
//   node render.js check report.json [dir]      what every shot draws, how long it takes, whether it moves -> report.json, a still per shot in dir
//   node render.js poster props.json out.png    the cover (web/poster.html)
// Based on tools/render.js of the stick-figure skill (github.com/artemnovitckii/claude-animation-skills, MIT); the check
// and poster modes, the object loading and the Windows file URL are ours.
// Chrome: the CHROME environment variable (a system Chrome on the runner), else the one Playwright has installed.
const { spawn } = require('child_process');
const { pathToFileURL } = require('url');
const fs = require('fs');
const path = require('path');
let chromium;
try { ({ chromium } = require('playwright-core')); } catch (e) { ({ chromium } = require('playwright')); }
const FPS = 30;

async function open(file) {
  const browser = await chromium.launch({ ...(process.env.CHROME ? { executablePath: process.env.CHROME } : {}), args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  const errors = [];
  page.on('console', m => { if (m.type() === 'error') { if (!/^shot \d+ at /.test(m.text())) errors.push(m.text().slice(0, 400)); console.log('[page]', m.text()); } });
  page.on('pageerror', e => { errors.push(String(e.message).slice(0, 400)); console.log('[err]', e.message); });
  await page.goto(pathToFileURL(path.resolve(file)).href);
  await page.evaluate(async () => { await document.fonts.load('700 40px Poppins'); if (window.READY) await window.READY; });
  return { browser, page, errors };
}
const jpeg = (dataUrl) => Buffer.from(dataUrl.split(',')[1], 'base64');
function encoder(out) {
  return spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
    '-crf', '19', '-pix_fmt', 'yuv420p', '-r', String(FPS), out], { stdio: ['pipe', 'inherit', 'inherit'] });
}

(async () => {
  const mode = process.argv[2];
  if (mode === 'poster') {
    const { browser, page, errors } = await open('web/poster.html');
    const props = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
    const d = await page.evaluate(p => { drawPoster(p); return document.getElementById('c').toDataURL('image/png'); }, props);
    fs.writeFileSync(process.argv[4], jpeg(d));
    await browser.close();
    if (errors.length) { console.log('poster: the page reported errors'); process.exit(1); }
    return;
  }
  const { browser, page, errors } = await open('web/index.html');
  const total = await page.evaluate(() => window.TOTAL_FRAMES || 0);
  if (mode === 'stills') {
    const dir = process.argv[4] || 'stills';
    fs.mkdirSync(dir, { recursive: true });
    for (const t of process.argv[3].split(',').map(Number)) {
      const d = await page.evaluate(f => { renderFrame(f); return grab(.9); }, Math.min(total - 1, Math.round(t * FPS)));
      fs.writeFileSync(path.join(dir, `s_${t.toFixed(2)}.jpg`), jpeg(d));
    }
  } else if (mode === 'segments') {
    const ids = process.argv[3].split(',').map(Number);
    const shots = await page.evaluate(() => window.SHOT_SPANS);
    fs.mkdirSync('seg', { recursive: true });
    for (const id of ids) {
      const f0 = Math.round(shots[id][0] * FPS), f1 = id === shots.length - 1 ? total : Math.round(shots[id][1] * FPS);
      const tmp = `seg/shot_${String(id).padStart(2, '0')}.part.mp4`, fin = tmp.replace('.part', ''), ff = encoder(tmp);
      for (let f = f0; f < f1; f++) {
        const d = await page.evaluate(f => { renderFrame(f); return grab(.93); }, f);
        if (!ff.stdin.write(jpeg(d))) await new Promise(r => ff.stdin.once('drain', r));
      }
      ff.stdin.end();
      if (await new Promise(r => ff.on('close', r)) === 0) fs.renameSync(tmp, fin); else console.log('ffmpeg failed', id);
      console.log('done shot', id, f1 - f0, 'frames');
    }
    const bad = await page.evaluate(() => window.DRAW_ERRORS || 0);
    if (bad) console.log('draw errors', bad);
  } else if (mode === 'check') {
    const dir = process.argv[4] || 'check';
    fs.mkdirSync(dir, { recursive: true });
    const report = await page.evaluate(() => {
      const have = typeof SHOTS !== 'undefined' && Array.isArray(SHOTS) ? SHOTS : [];
      const out = { total: window.DUR || null, shots: have.map(s => ({ start: s.start, end: s.end, tr: s.tr || 'cut', draws: typeof s.draw === 'function' })),
        sfx: Array.isArray(window.SFX) ? window.SFX : [], objects: Object.keys(window.OBJECTS || {}),
        undrawn: Object.keys(window.OBJECTS || {}).filter(n => !OBJ_IMG[n]), samples: [], motion: [] };
      have.forEach((s, i) => {
        if (typeof s.draw !== 'function' || !(s.end > s.start)) return;
        const n = Math.max(5, Math.min(40, Math.round((s.end - s.start) / .2)));
        for (let k = 0; k < n; k++) { const t = s.start + (s.end - s.start) * (k + .5) / n, r = probe(i, t); out.samples.push({ i, t: +t.toFixed(2), ms: r.ms, error: r.error, items: r.items }); }
        const ta = s.start + (s.end - s.start) * .3, tb = s.start + (s.end - s.start) * .7, a = greys(i, ta), b = greys(i, tb);
        if (!a || !b) return;
        const sd = g => { const m = g.reduce((x, y) => x + y, 0) / g.length; return Math.sqrt(g.reduce((x, y) => x + (y - m) * (y - m), 0) / g.length); };
        out.motion.push({ i, sdA: +sd(a).toFixed(1), sdB: +sd(b).toFixed(1), pct: +(100 * a.filter((v, p) => Math.abs(v - b[p]) > 24).length / a.length).toFixed(2) });
      });
      return out;
    });
    report.errors = errors;
    if (total) for (let i = 0; i < report.shots.length; i++) {
      const s = report.shots[i], d = await page.evaluate(f => { renderFrame(f); return grab(.8); }, Math.min(total - 1, Math.round((s.start + s.end) / 2 * FPS)));
      fs.writeFileSync(path.join(dir, `s_${String(i).padStart(2, '0')}.jpg`), jpeg(d));
    }
    fs.writeFileSync(process.argv[3], JSON.stringify(report));
    console.log(`checked ${report.shots.length} shots, ${report.samples.length} samples, ${errors.length} page errors`);
  } else {
    console.log('usage: render.js stills | segments | check | poster');
    process.exitCode = 2;
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
