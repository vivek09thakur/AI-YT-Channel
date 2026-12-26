// ---------- kit: camera, backgrounds, the figure by name, drawn objects, words and numbers ----------
// Ours (AI-YT-Channel), on top of lib.js + chars.js of the stick-figure skill. The frame is 1080 x 1920.
// Faces, objects and words stay inside x 100-980, y 220-1240: the captions are drawn at y 1290-1400 by main.js.
var SHOTS = [], SFX = [];                               // filled by the reel's shots.js
const GROUND = 1215;                                    // the y a figure stands on in the land backgrounds and the room
const SAFE = { x0: 100, x1: 980, y0: 220, y1: 1240 };

// ---------- time (t = seconds of the narration) ----------
const pop = (t, at, d = .3) => t < at ? 0 : backOut(clamp((t - at) / d));     // 0 -> 1 with a little overshoot from second `at`
const ramp = (t, a, b) => clamp((t - a) / (b - a));                            // 0 -> 1 between two seconds
const pulse = (t, at, d = .4) => t < at || t > at + d ? 0 : Math.sin((t - at) / d * Math.PI);   // 0 -> 1 -> 0

// ---------- camera ----------
// applyCam, drawSky, drawSun and drawSea are from the skill's env.js
function hex2rgb(h) { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
function mix(a, b, t) { const A = hex2rgb(a), B = hex2rgb(b); return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], t))).join(',')})`; }
function applyCam(ctx, cam, depth = 1) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const z = 1 + (cam.z - 1) * depth;
  ctx.translate(W / 2, H / 2); ctx.rotate((cam.r || 0) * depth); ctx.scale(z, z);
  ctx.translate(-(540 + (cam.x - 540) * depth), -(960 + (cam.y - 960) * depth));
}
// a hand-held camera that slowly pushes in: drift(t, lt, {x, y, z, push, amp}); add to cam.x / cam.y / cam.z for a move
function drift(t, lt, o = {}) {
  const h = shake(t * .35, o.amp == null ? 3 : o.amp, 1, 2);
  return { x: (o.x == null ? 540 : o.x) + h[0], y: (o.y == null ? 960 : o.y) + h[1], z: (o.z || 1) + lt * (o.push == null ? .02 : o.push), r: Math.sin(t * .5) * .004 };
}
// a hit: add its [dx, dy] to cam.x / cam.y for half a second after second `at`
const jolt = (t, at, amp = 26) => t < at ? [0, 0] : shake((t - at) * 3, amp * Math.exp(-(t - at) * 5), 2);

// ---------- what a frame drew (read by the pipeline's checks and by the poster) ----------
const REG = [];
function screenBox(ctx, x0, y0, x1, y1) {
  const m = ctx.getTransform(), P = [[x0, y0], [x1, y0], [x0, y1], [x1, y1]].map(([x, y]) => [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f]);
  return [Math.min(...P.map(p => p[0])), Math.min(...P.map(p => p[1])), Math.max(...P.map(p => p[0])), Math.max(...P.map(p => p[1]))].map(Math.round);
}
function note(kind, name, box, extra) { if (window.PROBE) REG.push(Object.assign({ kind, name, box }, extra || {})); }

// ---------- backgrounds: call one first; it paints the whole frame and leaves the camera applied ----------
function drawSky(ctx, top = '#3ea6ee', bot = '#c9ecfb', y0 = -400, y1 = 1100) {
  const g = ctx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, top); g.addColorStop(1, bot);
  ctx.fillStyle = g; ctx.fillRect(-2000, y0 - 2000, 5080, y1 - y0 + 4000);
}
function drawSun(ctx, x, y, r, t, power = 1) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const g = ctx.createRadialGradient(x, y, r * .2, x, y, r * 4.5);
  g.addColorStop(0, `rgba(255,250,210,${.9 * power})`); g.addColorStop(.25, `rgba(255,230,150,${.35 * power})`); g.addColorStop(1, 'rgba(255,220,150,0)');
  ctx.fillStyle = g; ctx.fillRect(x - r * 5, y - r * 5, r * 10, r * 10);
  ctx.translate(x, y); ctx.rotate(t * .15);
  for (let i = 0; i < 12; i++) { ctx.rotate(TAU / 12); ctx.beginPath(); ctx.moveTo(-r * .18, r * 1.2); ctx.lineTo(r * .18, r * 1.2); ctx.lineTo(0, r * (2.6 + (i % 2) * .8)); ctx.closePath(); ctx.fillStyle = `rgba(255,240,170,${.22 * power})`; ctx.fill(); }
  ctx.restore();
  circle(ctx, x, y, r); ctx.fillStyle = '#fffbe6'; ctx.fill();
  circle(ctx, x, y, r * .82); ctx.fillStyle = '#fff6c4'; ctx.fill();
}
function drawSea(ctx, horizon, t, depthTo = 2600, palette = ['#7fd3e0', '#18a3c0', '#0d7fa6']) {
  const g = ctx.createLinearGradient(0, horizon, 0, horizon + 900);
  g.addColorStop(0, palette[0]); g.addColorStop(.25, palette[1]); g.addColorStop(1, palette[2]);
  ctx.fillStyle = g; ctx.fillRect(-2000, horizon, 5080, depthTo);
  const R = rng(42);
  ctx.strokeStyle = 'rgba(210,250,255,.55)'; ctx.lineCap = 'round';
  for (let i = 0; i < 90; i++) {
    const d = R(), y = horizon + 10 + d * d * 900, sc = .3 + d * 1.6, x = ((R() * 2400 + t * 12 * sc) % 2400) - 650;
    ctx.lineWidth = 2 + sc * 3; ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + 22 * sc, y - 6 * sc, x + 44 * sc, y); ctx.stroke();
  }
  ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.fillRect(-2000, horizon - 2, 5080, 5);
}
function drawStars(ctx, t, n = 90, seed = 5, y1 = 2000) {
  const R = rng(seed);
  for (let i = 0; i < n; i++) { const x = -200 + R() * 1480, y = -200 + R() * (y1 + 200), r = 1.5 + R() * 3, tw = .55 + .45 * Math.sin(t * (1 + R() * 2) + i); circle(ctx, x, y, r); ctx.fillStyle = `rgba(255,255,255,${(.25 + R() * .6) * tw})`; ctx.fill(); }
}
function drawMoon(ctx, x, y, r) {
  circle(ctx, x, y, r * 1.6); ctx.fillStyle = 'rgba(255,244,200,.12)'; ctx.fill();
  circle(ctx, x, y, r); fillStroke(ctx, '#fff3c4', r * .06);
  for (const [dx, dy, k] of [[-.35, -.25, .2], [.3, -.05, .16], [-.05, .4, .24], [.42, .42, .1]]) { circle(ctx, x + dx * r, y + dy * r, k * r); ctx.fillStyle = '#e6d49a'; ctx.fill(); }
}
// the sky part of every outdoor background: o.top / o.bot colours, o.sun [x, y, r], o.moon [x, y, r], o.stars, o.clouds false or [[x, y, size, seed], ...]
function skyLayers(ctx, t, cam, o, y1) {
  applyCam(ctx, cam, .08); drawSky(ctx, o.top, o.bot, -300, y1);
  if (o.stars) drawStars(ctx, t, 90, 5, y1);
  if (o.sun) { applyCam(ctx, cam, .1); drawSun(ctx, o.sun[0], o.sun[1], o.sun[2] || 80, t, o.sunPow || 1); }
  if (o.moon) { applyCam(ctx, cam, .1); drawMoon(ctx, o.moon[0], o.moon[1], o.moon[2] || 80); }
  if (o.clouds !== false) { applyCam(ctx, cam, .18); (Array.isArray(o.clouds) ? o.clouds : [[130, 380, 80, 1], [950, 300, 60, 2], [820, 760, 48, 3]]).forEach(([x, y, s, seed]) => drawCloud(ctx, x + t * 5, y, s, seed || 1, o.stars ? .35 : .9)); }
}
const LANDS = {
  meadow: { top: '#3ea6ee', bot: '#d4f0fc', hill: '#8ad672', ground: ['#5fc24c', '#2f8f3d'], tuft: '#2c7d36' },
  desert: { top: '#f29a3e', bot: '#fde6b0', hill: '#e8b96a', ground: ['#f0c878', '#d49a48'], tuft: '#b97f34', clouds: false },
  snow: { top: '#8fc4ee', bot: '#eef8ff', hill: '#e6f1fa', ground: ['#ffffff', '#cfe0ee'], tuft: '#a9c3d8' },
  night: { top: '#0e1840', bot: '#3a4a8c', hill: '#2f5a4a', ground: ['#2a6a4a', '#143a2c'], tuft: '#0f2c22', stars: true },
};
function land(ctx, t, cam, kind, o = {}) {
  const P = Object.assign({}, LANDS[kind], o), h = P.horizon || 1130;
  note('bg', 'bg' + kind[0].toUpperCase() + kind.slice(1), null, { o });
  skyLayers(ctx, t, cam, P, 1250);
  applyCam(ctx, cam, .5);
  ctx.beginPath(); ctx.moveTo(-900, h + 60); ctx.quadraticCurveTo(-100, h - 190, 520, h - 10); ctx.quadraticCurveTo(1050, h - 210, 2000, h + 60); ctx.lineTo(2000, 2700); ctx.lineTo(-900, 2700); ctx.closePath(); fillStroke(ctx, P.hill, 6);
  applyCam(ctx, cam, 1);
  ctx.beginPath(); ctx.moveTo(-900, h + 70); ctx.quadraticCurveTo(540, h + 20, 2000, h + 80); ctx.lineTo(2000, 2700); ctx.lineTo(-900, 2700); ctx.closePath();
  const g = ctx.createLinearGradient(0, h, 0, h + 900); g.addColorStop(0, P.ground[0]); g.addColorStop(1, P.ground[1]); fillStroke(ctx, g, 6);
  const R = rng(21);
  for (let i = 0; i < 22; i++) { const x = -300 + R() * 1700, y = h + 120 + R() * 700, s = 14 + R() * 10; for (const a of [-.5, 0, .5]) line(ctx, x, y, x + Math.sin(a) * s, y - Math.cos(a) * s, 5, P.tuft); }
}
// bgMeadow / bgDesert / bgSnow / bgNight (ctx, t, cam, o): sky, a far hill and the ground a figure stands on (y = GROUND).
// o: top, bot (sky colours), sun [x, y, r], moon [x, y, r], stars, clouds, horizon
const bgMeadow = (ctx, t, cam, o) => land(ctx, t, cam, 'meadow', o);
const bgDesert = (ctx, t, cam, o) => land(ctx, t, cam, 'desert', o);
const bgSnow = (ctx, t, cam, o) => land(ctx, t, cam, 'snow', o);
const bgNight = (ctx, t, cam, o) => land(ctx, t, cam, 'night', o);
// open sky from top to bottom, nothing to stand on: for things that fly, fall or float. o as above
function bgSky(ctx, t, cam, o = {}) {
  note('bg', 'bgSky', null, { o });
  skyLayers(ctx, t, cam, Object.assign({ top: '#3f9be6', bot: '#c7eafb', clouds: [[90, 470, 120, 4], [1000, 760, 100, 5], [170, 1640, 150, 6], [930, 1760, 130, 7]] }, o), 1900);
  applyCam(ctx, cam, 1);
}
// the sea under a sky: o.horizon (default 900), o.sun, o.top, o.bot
function bgSea(ctx, t, cam, o = {}) {
  note('bg', 'bgSea', null, { o });
  skyLayers(ctx, t, cam, Object.assign({ top: '#3ea6ee', bot: '#d4f0fc' }, o), o.horizon || 900);
  applyCam(ctx, cam, .45); drawSea(ctx, o.horizon || 900, t);
  applyCam(ctx, cam, 1);
}
// a flat card for numbers, diagrams and close looks at one thing: o.top / o.bot (default navy), o.dots false for none
function bgCard(ctx, t, cam, o = {}) {
  note('bg', 'bgCard', null, { o });
  applyCam(ctx, cam, .3);
  const g = ctx.createLinearGradient(0, -200, 0, 2100); g.addColorStop(0, o.top || '#2b3a8c'); g.addColorStop(1, o.bot || o.top || '#141c52');
  ctx.fillStyle = g; ctx.fillRect(-1500, -1500, 4080, 4920);
  if (o.dots !== false) { const R = rng(5); ctx.fillStyle = 'rgba(255,255,255,.2)'; for (let i = 0; i < 70; i++) { circle(ctx, -200 + R() * 1480, -200 + R() * 2300, 1.5 + R() * 2.5); ctx.fill(); } }
  applyCam(ctx, cam, 1);
}
// outer space: stars, o.top / o.bot
function bgSpace(ctx, t, cam, o = {}) {
  note('bg', 'bgSpace', null, { o });
  applyCam(ctx, cam, .1);
  const g = ctx.createLinearGradient(0, -200, 0, 2100); g.addColorStop(0, o.top || '#070b24'); g.addColorStop(1, o.bot || '#1d1550');
  ctx.fillStyle = g; ctx.fillRect(-1500, -1500, 4080, 4920);
  drawStars(ctx, t, 140, 9);
  applyCam(ctx, cam, 1);
}
// a room: o.wall, o.floor colours, o.window false for none; the floor starts at y 1130, figures stand on GROUND
function bgRoom(ctx, t, cam, o = {}) {
  note('bg', 'bgRoom', null, { o });
  applyCam(ctx, cam, .85);
  ctx.fillStyle = o.wall || '#f3d9b1'; ctx.fillRect(-1500, -1500, 4080, 2640);
  if (o.window !== false) {
    rrect(ctx, 640, 330, 300, 380, 14); fillStroke(ctx, '#bfe6f8', 12);
    drawCloud(ctx, 760 + Math.sin(t * .3) * 20, 520, 60, 3); line(ctx, 790, 330, 790, 710, 10); line(ctx, 640, 520, 940, 520, 10);
    rrect(ctx, 610, 706, 360, 30, 8); fillStroke(ctx, '#fff', 8);
  }
  applyCam(ctx, cam, 1);
  ctx.fillStyle = o.floor || '#b5793f'; ctx.fillRect(-1500, 1130, 4080, 1600);
  ctx.fillStyle = 'rgba(40,10,0,.12)'; for (let i = 0; i < 7; i++) ctx.fillRect(-1500, 1130 + 60 + i * i * 22, 4080, 5);
  ctx.fillStyle = '#fff7ea'; ctx.fillRect(-1500, 1092, 4080, 38); line(ctx, -1500, 1092, 2580, 1092, 6); line(ctx, -1500, 1130, 2580, 1130, 6);
}
const BGS = { bgMeadow, bgDesert, bgSnow, bgNight, bgSky, bgSea, bgCard, bgSpace, bgRoom };

// ---------- the figure, by name ----------
// figure(ctx, {x, y, s, pose, face, t, ...}) draws a stick person standing on (x, y). s = size: about 0.95 * s px tall, the head
// 0.38 * s wide, its centre 0.765 * s above the feet. Standing with something beside it: s 380-460 at y = GROUND. Two
// people: s 330. A close-up: s 700-900 with y 1500-1650 (the legs leave the frame, the head stays above y 1240).
//   pose   idle hips point pointUp think shrug cheer wave scared facepalm explain dance walk run
//   then, at   a second pose and the second it is taken (it bends into it): pose: 'walk', then: 'think', at: 1.6
//   face   happy grin wow think sad worried smirk laugh dizzy sleepy     look [x, y] each -1..1 where the eyes look
//   flip -1 mirrors it (it then points and looks to the left)     who = a look other than the host's: { cols: PAL.red }
//   t = the second, always pass it: breathing, blinking and every moving pose run on it
const HOST = { cols: ['#2f63c9', '#2f63c9'] };
const walkLegs = (t, sp = 9, amp = .55) => ({ L: [Math.sin(t * sp) * amp + .05, -Math.max(0, Math.sin(t * sp + 1)) * .7], R: [-Math.sin(t * sp) * amp + .05, -Math.max(0, -Math.sin(t * sp + 1)) * .7] });
const walkArms = (t, sp = 9, amp = .6) => ({ L: [.3 - Math.sin(t * sp) * amp, -.3], R: [.3 + Math.sin(t * sp) * amp, -.3] });
const POSES = {
  idle: () => ({ arms: { L: [.3, -.1], R: [.3, -.1] } }),
  hips: () => ({ arms: { L: [.9, -2.2], R: [.9, -2.2] } }),
  point: () => ({ arms: { L: [.3, -.1], R: [1.5, .05] } }),
  pointUp: () => ({ arms: { L: [.3, -.1], R: [2.5, .1] }, headTilt: -.06 }),
  think: () => ({ arms: { L: [.5, -1.6], R: { ik: [.06, -.6] } }, headTilt: .08 }),
  shrug: () => ({ arms: { L: [1.0, 1.3], R: [1.0, 1.3] }, bob: -.012 }),
  cheer: (t) => ({ arms: { L: [2.6 + Math.sin(t * 9) * .12, .3], R: [2.6 - Math.sin(t * 9) * .12, .3] }, bob: -.03 * Math.abs(Math.sin(t * 6)) }),
  wave: (t) => ({ arms: { L: [.3, -.1], R: [2.55 + Math.sin(t * 11) * .25, .5] } }),
  scared: (t) => ({ arms: { L: [2.6, .3], R: [2.6, .3] }, bob: Math.sin(t * 38) * .003 }),
  facepalm: () => ({ arms: { L: [.3, -.1], R: { ik: [.03, -.79] } }, headTilt: .14 }),
  explain: (t) => ({ arms: { L: [.3, -.1], R: [1.15 + Math.sin(t * 4) * .15, -.9] } }),
  dance: (t) => ({ arms: { L: [1.6 + Math.sin(t * 8) * .9, .4], R: [1.6 - Math.sin(t * 8) * .9, .4] }, lean: Math.sin(t * 8) * .08, bob: -.025 * Math.abs(Math.sin(t * 8)),
    legs: { L: [.2 + Math.max(0, Math.sin(t * 8)) * .3, -.3 * Math.max(0, Math.sin(t * 8))], R: [.2 + Math.max(0, -Math.sin(t * 8)) * .3, -.3 * Math.max(0, -Math.sin(t * 8))] } }),
  walk: (t) => ({ arms: walkArms(t), legs: walkLegs(t), bob: -.012 * Math.abs(Math.sin(t * 9)) }),
  run: (t) => ({ arms: walkArms(t, 14, .9), legs: walkLegs(t, 14, .8), lean: .12, bob: -.02 * Math.abs(Math.sin(t * 14)) }),
};
const FACES = {
  happy: { eyes: 'normal', mouth: 'smile' }, grin: { eyes: 'happy', mouth: 'grin' }, wow: { eyes: 'wide', mouth: 'o', browUp: 1 },
  think: { eyes: 'normal', mouth: 'flat', browOne: 1, look: [.5, -.6] }, sad: { eyes: 'normal', mouth: 'frown', browAng: -.3 },
  worried: { eyes: 'wide', mouth: 'teeth', browUp: 1, browAng: -.3 }, smirk: { eyes: 'half', mouth: 'smirk', browOne: 1 },
  laugh: { eyes: 'squint', mouth: 'grin' }, dizzy: { eyes: 'spiral', mouth: 'o' }, sleepy: { eyes: 'half', mouth: 'flat' },
};
const REST_LEGS = { L: [.12, -.05], R: [.12, -.05] }, REST_ARMS = { L: [.35, -.15], R: [.35, -.15] };
function mixPose(a, b, k) {
  const out = {};
  for (const part of ['arms', 'legs']) {
    const A = a[part] || (part === 'arms' ? REST_ARMS : REST_LEGS), B = b[part] || (part === 'arms' ? REST_ARMS : REST_LEGS); out[part] = {};
    for (const s of ['L', 'R']) out[part][s] = Array.isArray(A[s]) && Array.isArray(B[s]) ? [lerp(A[s][0], B[s][0], k), lerp(A[s][1], B[s][1], k)] : (k < .5 ? A[s] : B[s]);
  }
  for (const f of ['bob', 'lean', 'headTilt']) out[f] = lerp(a[f] || 0, b[f] || 0, k);
  return out;
}
function figure(ctx, o) {
  const t = o.t || 0, first = (POSES[o.pose] || POSES.idle)(t);
  const p = o.then && o.at != null ? mixPose(first, (POSES[o.then] || POSES.idle)(t), ease(clamp((t - o.at) / .3))) : first;
  const f = Object.assign({ blink: (t + (o.x || 0) * .01) % 2.9 < .11 ? 1 : 0 }, FACES[o.face] || FACES.happy, o.look ? { look: o.look } : {});
  drawStick(ctx, Object.assign({}, o.who || HOST, p, { x: o.x, y: o.y, s: o.s || 420, flip: o.flip || 1, face: f, t, alpha: o.alpha, shadow: o.shadow,
    bob: (p.bob || 0) + Math.sin(t * 3 + (o.x || 0)) * .004 }));
}
// the skill's own drawStick(ctx, {...}) stays available for anything figure() cannot do (an arm that reaches a point:
// arms: { L: [.3, -.1], R: { ik: [.26, -.62] } }, in units of s from the feet). Every figure is noted for the checks.
const stickRaw = drawStick;
drawStick = function (ctx, o) {
  const q = Object.assign({ hat: 'none', belt: false }, o);
  stickRaw(ctx, q);
  if (!window.PROBE || (q.alpha != null && q.alpha < .15)) return;
  const s = q.s || 400, k = q.squash || 1;
  ctx.save(); ctx.translate(q.x, q.y);
  note('figure', q.sil ? 'shadow' : 'person', screenBox(ctx, -.2 * s, -.96 * s * k, .2 * s, 0), { head: screenBox(ctx, -.19 * s, -.955 * s * k, .19 * s, -.575 * s * k), s });
  ctx.restore();
};

// ---------- drawn objects ----------
// drawObj(ctx, name, x, y, w, o) shows one of the reel's objects (objects.json), w px wide and tall, centred on (x, y).
//   o.k 0..1 scales it in (use pop(t, sec)), o.loop float | pulse | sway | spin | shake, o.t the second (needed for a loop),
//   o.rot radians, o.flip -1 mirrors, o.alpha
//   o.tint '#rrggbb' washes it in a colour, o.tintAmt 0..1 how much (default .5): a building at dawn, a hot or frozen thing
//   o.sil true shows it as a dark silhouette: the thing nobody may recognise yet. The colour comes back with
//   { tint: SIL, tintAmt: 1 - ramp(t, 9.3, 9.7) }
const SIL = '#1b1722';
const OBJ_IMG = {}, OBJ_FIT = {};     // the drawings, and how much of its box each one fills [across, down]
// An illustrator often draws a thing small in the middle of its box. The drawing is cut to what is really there and
// laid out again so that it fills the box, so `w` means the same for every object.
function fitted(im, name) {
  const cv = document.createElement('canvas'); cv.width = cv.height = 800;
  const g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0, 800, 800);
  const d = g.getImageData(0, 0, 800, 800).data; let x0 = 800, y0 = 800, x1 = -1, y1 = -1;
  for (let y = 0; y < 800; y += 2) for (let x = 0; x < 800; x += 2) if (d[(y * 800 + x) * 4 + 3] > 24) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  const bw = x1 - x0, bh = y1 - y0;
  if (bw < 40 || bh < 40) return cv;                                     // nothing drawn
  if (Math.max(bw, bh) > 720) { OBJ_FIT[name] = [bw / 800, bh / 800]; return cv; }   // it fills the box already
  const out = document.createElement('canvas'); out.width = out.height = 800;
  const k = 744 / Math.max(bw, bh);
  out.getContext('2d').drawImage(im, 0, 0, 800, 800, 400 - (x0 + bw / 2) * k, 400 - (y0 + bh / 2) * k, 800 * k, 800 * k);
  OBJ_FIT[name] = [bw * k / 800, bh * k / 800];
  return out;
}
const tintCanvas = document.createElement('canvas'); tintCanvas.width = tintCanvas.height = 800;
function tinted(im, col, amt) {
  const g = tintCanvas.getContext('2d');
  g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, 800, 800); g.drawImage(im, 0, 0);
  g.globalCompositeOperation = 'source-atop'; g.globalAlpha = clamp(amt); g.fillStyle = col; g.fillRect(0, 0, 800, 800);
  return tintCanvas;
}
window.READY = Promise.all(Object.entries(window.OBJECTS || {}).map(([name, markup]) => new Promise((done) => {
  if (!markup) return done();
  const im = new Image();
  im.onload = () => { OBJ_IMG[name] = fitted(im, name); done(); };
  im.onerror = () => done();
  im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="800" height="800">${markup}</svg>`);
})));
function drawObj(ctx, name, x, y, w, o = {}) {
  const k = o.k == null ? 1 : o.k, t = o.t || 0;
  if (k <= 0.01 || (o.alpha != null && o.alpha <= 0.02)) return;
  let dy = 0, rot = o.rot || 0, sc = k;
  if (o.loop === 'float') dy = Math.sin(t * 2.2 + x) * w * .03;
  else if (o.loop === 'pulse') sc *= 1 + Math.sin(t * 5) * .04;
  else if (o.loop === 'sway') rot += Math.sin(t * 2.4 + x) * .08;
  else if (o.loop === 'spin') rot += t * 1.2;
  else if (o.loop === 'shake') { dy = Math.sin(t * 40) * w * .012; rot += Math.sin(t * 33) * .02; }
  ctx.save(); ctx.translate(x, y + dy); ctx.rotate(rot); ctx.scale(sc * (o.flip || 1), sc);
  if (o.alpha != null) ctx.globalAlpha *= o.alpha;
  const im = OBJ_IMG[name], col = o.sil ? SIL : o.tint, amt = o.sil ? 1 : (o.tintAmt == null ? .5 : o.tintAmt);
  if (im) ctx.drawImage(col && amt > .01 ? tinted(im, col, amt) : im, -w / 2, -w / 2, w, w);
  else { rrect(ctx, -w * .42, -w * .18, w * .84, w * .36, w * .07); fillStroke(ctx, '#ffd23a', Math.max(4, w * .015)); textRaw(ctx, String(name).replace(/-/g, ' ').toUpperCase().slice(0, 14), 0, 0, w * .11, INK); }   // a card with its name, for an object nobody could draw
  const fit = OBJ_FIT[name] || [.76, .76];     // where the drawing really is (a little less: things may touch); a guess until it is drawn
  note('obj', name, screenBox(ctx, -w * fit[0] * .47, -w * fit[1] * .47, w * fit[0] * .47, w * fit[1] * .47), { w: Math.round(w * sc), known: !!im || name in (window.OBJECTS || {}), hidden: !!(col === SIL && amt > .9) });
  ctx.restore();
}

// ---------- words and numbers (on-screen text is short: the captions carry the sentence) ----------
const textRaw = text;
text = function (ctx, str, x, y, size, fill, stroke, sw, font, weight, align) {
  textRaw(ctx, str, x, y, size, fill, stroke, sw, font, weight, align);
  if (!window.PROBE || ctx.globalAlpha < .15) return;
  const w = ctx.measureText(String(str)).width, x0 = align === 'left' ? x : align === 'right' ? x - w : x - w / 2;
  note('text', String(str), screenBox(ctx, x0, y - size * .5, x0 + w, y + size * .5));
};
function drawWords(ctx, str, x, y, size, fill, stroke, sw, o = {}) {
  const k = o.k == null ? 1 : o.k; if (k <= 0.01) return;
  const rows = String(str).split('\n');
  ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); ctx.scale(k, k);
  rows.forEach((r, i) => text(ctx, r, 0, (i - (rows.length - 1) / 2) * size * 1.12, size, fill, stroke, sw));
  ctx.restore();
}
// a headline, 1-3 words: yellow capitals with a dark outline. o.k pops it in, o.fill, o.rot; '\n' breaks the line
const big = (ctx, str, x, y, size = 110, o = {}) => drawWords(ctx, String(str).toUpperCase(), x, y, size, o.fill || '#ffd23a', INK, size * .12, o);
// a short note next to a thing: white with a dark outline
const label = (ctx, str, x, y, size = 58, o = {}) => drawWords(ctx, str, x, y, size, o.fill || '#fff', INK, size * .18, o);
// a number that can count: counter(ctx, lerp(0, 1e6, ramp(t, 3, 4)), 540, 800, 120, {suffix: ' lb'}). Thousands are
// separated from 10,000 on, so a year stays 1920
const counter = (ctx, v, x, y, size = 120, o = {}) => drawWords(ctx, (o.prefix || '') + Number(v).toLocaleString('en-US', { maximumFractionDigits: o.decimals || 0, useGrouping: Math.abs(v) >= 10000 }) + (o.suffix || ''), x, y, size, o.fill || '#ffd23a', INK, size * .12, o);
// the answer, slammed on like a sticker: white capitals on a tilted plate. o.k, o.col, o.rot
function stamp(ctx, str, x, y, size = 110, o = {}) {
  const k = o.k == null ? 1 : o.k; if (k <= 0.01) return;
  const s = String(str).toUpperCase(); ctx.font = `700 ${size}px Poppins`; const w = ctx.measureText(s).width, slam = k < 1 ? 1.7 - .7 * k : 1;
  ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot == null ? -.07 : o.rot); ctx.scale(slam, slam); ctx.globalAlpha *= Math.min(1, k * 1.5);
  rrect(ctx, -w / 2 - size * .32, -size * .66, w + size * .64, size * 1.32, size * .2); fillStroke(ctx, o.col || '#e0392f', size * .09);
  text(ctx, s, 0, size * .03, size, '#fff');
  ctx.restore();
}
function qmark(ctx, x, y, size = 220, k = 1, t = 0) { if (k <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.rotate(Math.sin(t * 3) * .1); text(ctx, '?', 0, 0, size, '#ffd23a', INK, size * .09); ctx.restore(); }
// an arrow from (x1, y1) to (x2, y2); o.k draws it along its way, o.col, o.w
function arrow(ctx, x1, y1, x2, y2, o = {}) {
  const k = o.k == null ? 1 : clamp(o.k); if (k <= 0.01) return;
  const ex = lerp(x1, x2, k), ey = lerp(y1, y2, k), a = Math.atan2(y2 - y1, x2 - x1), w = o.w || 16, h = w * 2.6;
  line(ctx, x1, y1, ex, ey, w + 10, INK); line(ctx, x1, y1, ex, ey, w, o.col || '#ffd23a');
  ctx.save(); ctx.translate(ex, ey); ctx.rotate(a); path(ctx, [[h, 0], [-h * .35, -h * .75], [-h * .35, h * .75]]); fillStroke(ctx, o.col || '#ffd23a', 7); ctx.restore();
}
// a dimension line from x1 to x2 at height y, growing from the middle with o.k
function ruler(ctx, x1, x2, y, o = {}) {
  const k = o.k == null ? 1 : clamp(o.k); if (k <= 0.01) return;
  const c = (x1 + x2) / 2, h = (x2 - x1) / 2 * k, col = o.col || '#ffd23a';
  line(ctx, c - h, y, c + h, y, 9, col);
  for (const s of [-1, 1]) { path(ctx, [[c + s * h, y], [c + s * (h - 34), y - 22], [c + s * (h - 34), y + 22]]); ctx.fillStyle = col; ctx.fill(); line(ctx, c + s * (h + 4), y - 34, c + s * (h + 4), y + 34, 8, col); }
}
// comparison bars standing on y: bars(ctx, 300, 1100, 480, 500, [3, 12], {k, cols, labels})
function bars(ctx, x, y, w, h, vals, o = {}) {
  const k = o.k == null ? 1 : clamp(o.k), n = vals.length, bw = w / n * .62, max = Math.max(...vals), cols = o.cols || ['#2f63c9', '#e0392f', '#3fa35b', '#f2b52a'];
  vals.forEach((v, i) => {
    const bx = x + (i + .5) * w / n - bw / 2, bh = Math.max(6, h * v / max * k);
    rrect(ctx, bx, y - bh, bw, bh, 12); fillStroke(ctx, cols[i % cols.length], 7);
    if (o.labels && o.labels[i] != null && k > .6) text(ctx, String(o.labels[i]), bx + bw / 2, y - bh - 44, 54, '#fff', INK, 10);
  });
  line(ctx, x - 20, y, x + w + 20, y, 8);
}
// the follow button of the last shot: o.k pops it, o.t makes it breathe
function button(ctx, str, x, y, o = {}) {
  const k = o.k == null ? 1 : o.k; if (k <= 0.01) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(k * (1 + Math.sin((o.t || 0) * 6) * .02), k);
  rrect(ctx, -280, -86, 560, 172, 86); fillStroke(ctx, o.col || '#e0392f', 11); text(ctx, String(str), 0, 6, 104, '#fff');
  ctx.restore();
}
// small badges: a heart, a tick, a cross; k pops them
function heart(ctx, x, y, s = 80, k = 1) { if (k <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(k * s / 100, k * s / 100); ctx.beginPath(); ctx.moveTo(0, 38); ctx.bezierCurveTo(-70, -10, -40, -70, 0, -32); ctx.bezierCurveTo(40, -70, 70, -10, 0, 38); ctx.closePath(); fillStroke(ctx, '#ff4d6d', 9); ctx.restore(); }
function check(ctx, x, y, s = 90, k = 1) { if (k <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(k * s / 100, k * s / 100); circle(ctx, 0, 0, 50); fillStroke(ctx, '#3fa35b', 9); path(ctx, [[-24, 2], [-6, 22], [26, -18]], false); ctx.lineWidth = 13; ctx.strokeStyle = '#fff'; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke(); ctx.restore(); }
function cross(ctx, x, y, s = 90, k = 1) { if (k <= 0.01) return; ctx.save(); ctx.translate(x, y); ctx.scale(k * s / 100, k * s / 100); circle(ctx, 0, 0, 50); fillStroke(ctx, '#e0392f', 9); line(ctx, -20, -20, 20, 20, 13, '#fff'); line(ctx, 20, -20, -20, 20, 13, '#fff'); ctx.restore(); }
// paper falling from the top of the frame from second `from`
function confetti(ctx, t, from, n = 70) {
  if (t < from) return; const R = rng(17), cols = ['#ffd23a', '#e0392f', '#2f63c9', '#3fa35b', '#ff9ecb', '#fff'];
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  for (let i = 0; i < n; i++) { const x = R() * W, sp = 500 + R() * 600, y = -60 - R() * 500 + (t - from) * sp, rot = t * (2 + R() * 6) + i; if (y > H + 40) continue; ctx.save(); ctx.translate(x + Math.sin(t * 2 + i) * 30, y); ctx.rotate(rot); ctx.fillStyle = cols[i % cols.length]; ctx.fillRect(-13, -7, 26, 14); ctx.restore(); }
  ctx.restore();
}
// a ball in space: drawPlanet(ctx, x, y, r, {col, ring, bands, t})
function drawPlanet(ctx, x, y, r, o = {}) {
  const col = o.col || '#e8a23c';
  if (o.ring) { ctx.save(); ctx.translate(x, y); ctx.rotate(-.35); ellipse(ctx, 0, 0, r * 1.75, r * .42); ctx.lineWidth = r * .16; ctx.strokeStyle = INK; ctx.stroke(); ellipse(ctx, 0, 0, r * 1.75, r * .42); ctx.lineWidth = r * .1; ctx.strokeStyle = o.ring === true ? '#f1dca6' : o.ring; ctx.stroke(); ctx.restore(); }
  circle(ctx, x, y, r); fillStroke(ctx, col, Math.max(5, r * .045));
  ctx.save(); circle(ctx, x, y, r); ctx.clip();
  if (o.bands !== false) { ctx.fillStyle = 'rgba(255,255,255,.16)'; for (let i = -2; i <= 2; i++) ctx.fillRect(x - r, y + i * r * .36 + Math.sin((o.t || 0) * .6 + i) * r * .03, r * 2, r * .13); }
  ctx.fillStyle = 'rgba(20,5,40,.26)'; ctx.beginPath(); ctx.arc(x + r * .55, y + r * .1, r * 1.05, 0, TAU); ctx.arc(x - r * .12, y - r * .08, r * 1.02, 0, TAU, true); ctx.fill();
  ctx.restore();
  circle(ctx, x, y, r); fillStroke(ctx, null, Math.max(5, r * .045));
}
// a water drop with or without a face: drawDrop(ctx, x, y, s, 'happy' | 'wow' | null)
function drawDrop(ctx, x, y, s, face) {
  if (s <= 0) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  const shape = () => { ctx.beginPath(); ctx.moveTo(0, -1.25); ctx.bezierCurveTo(.25, -.75, .7, -.35, .7, .05); ctx.bezierCurveTo(.7, .47, .38, .7, 0, .7); ctx.bezierCurveTo(-.38, .7, -.7, .47, -.7, .05); ctx.bezierCurveTo(-.7, -.35, -.25, -.75, 0, -1.25); ctx.closePath(); };
  shape(); fillStroke(ctx, '#7fd0ff', .075);
  ctx.save(); shape(); ctx.clip(); ctx.fillStyle = 'rgba(20,90,170,.2)'; ctx.fillRect(.25, -1.3, 1, 2.2); ctx.restore();
  ellipse(ctx, -.32, -.2, .1, .22, .35); ctx.fillStyle = 'rgba(255,255,255,.8)'; ctx.fill();
  shape(); fillStroke(ctx, null, .075);
  if (face) {
    for (const sd of [-1, 1]) {
      if (face === 'happy') { ctx.beginPath(); ctx.arc(sd * .24, .1, .11, Math.PI * 1.1, Math.PI * 1.9); ctx.lineWidth = .05; ctx.strokeStyle = INK; ctx.lineCap = 'round'; ctx.stroke(); }
      else { circle(ctx, sd * .24, .06, .14); fillStroke(ctx, '#fff', .04); circle(ctx, sd * .24, .08, .06); ctx.fillStyle = INK; ctx.fill(); }
    }
    if (face === 'happy') { ctx.beginPath(); ctx.arc(0, .28, .17, .15, Math.PI - .15); ctx.closePath(); fillStroke(ctx, '#7a2630', .045); }
    else { ellipse(ctx, 0, .38, .07, .09); fillStroke(ctx, '#5a1e24', .04); }
  }
  ctx.restore();
}
// light: a soft halo behind a thing, beams turning around a point, twinkles around a thing
function glow(ctx, x, y, r, col = '#fff3b0', a = .7) {
  if (a <= 0.01) return; ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const g = ctx.createRadialGradient(x, y, r * .1, x, y, r), [R, G, B] = hex2rgb(col);
  g.addColorStop(0, `rgba(${R},${G},${B},${a})`); g.addColorStop(1, `rgba(${R},${G},${B},0)`); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2); ctx.restore();
}
function rays(ctx, x, y, r, t, col = '#fff3b0', a = .35) {
  if (a <= 0.01) return; const [R, G, B] = hex2rgb(col);
  const g = ctx.createRadialGradient(x, y, r * .2, x, y, r); g.addColorStop(0, `rgba(${R},${G},${B},${a})`); g.addColorStop(1, `rgba(${R},${G},${B},0)`);
  ctx.save(); ctx.fillStyle = g; ctx.translate(x, y); ctx.rotate(t * .25);
  const g2 = ctx.createRadialGradient(0, 0, r * .2, 0, 0, r); g2.addColorStop(0, `rgba(${R},${G},${B},${a})`); g2.addColorStop(1, `rgba(${R},${G},${B},0)`); ctx.fillStyle = g2;
  for (let i = 0; i < 12; i++) { ctx.rotate(TAU / 12); ctx.beginPath(); ctx.moveTo(-r * .05, r * .25); ctx.lineTo(r * .05, r * .25); ctx.lineTo(r * (.1 + (i % 2) * .04), r); ctx.lineTo(-r * (.1 + (i % 2) * .04), r); ctx.closePath(); ctx.fill(); }
  ctx.restore();
}
function sparkles(ctx, x, y, w, t, n = 6) {
  const R = rng(13);
  for (let i = 0; i < n; i++) { const a = R() * TAU, d = w * (.45 + R() * .2), ph = R() * 6; sparkle(ctx, x + Math.cos(a) * d, y + Math.sin(a) * d * .9, w * .07 * (.6 + .4 * Math.sin(t * 5 + ph)), .5 + .5 * Math.sin(t * 4 + ph)); }
}
// a soft shadow on the ground under something that hangs or flies
function groundShadow(ctx, x, y, rx, a = .16) { ctx.save(); ellipse(ctx, x, y, rx, rx * .13); ctx.fillStyle = `rgba(20,40,30,${a})`; ctx.fill(); ctx.restore(); }

// ---------- probe: what shot i draws at second t, and how long it takes (pipeline checks) ----------
function probe(i, t) {
  const s = SHOTS[i], c = probe.ctx || (probe.ctx = (() => { const cv = document.createElement('canvas'); cv.width = W; cv.height = H; return cv.getContext('2d'); })());
  REG.length = 0; window.PROBE = true; let error = null; const t0 = performance.now();
  c.reset(); c.fillStyle = '#000'; c.fillRect(0, 0, W, H);
  try { s.draw(c, t - s.start, t); } catch (e) {   // the message, and the line of shots.js it came from (the page wraps the file in one line)
    const at = /shots\.js:(\d+)/.exec(String((e && e.stack) || ''));
    error = String(e).slice(0, 300) + (at ? ` (shots.js line ${at[1] - 1})` : '');
  }
  window.PROBE = false;
  return { items: JSON.parse(JSON.stringify(REG)), ms: Math.round(performance.now() - t0), error };
}
// grey levels of the picture zone of shot i at second t, 135 x 127 (pipeline checks: flat frames, motion)
function greys(i, t) {
  const r = probe(i, t); if (r.error) return null;
  const cv = greys.cv || (greys.cv = (() => { const c = document.createElement('canvas'); c.width = 135; c.height = 240; return c; })()), g = cv.getContext('2d', { willReadFrequently: true });
  g.drawImage(probe.ctx.canvas, 0, 0, 135, 240);
  const d = g.getImageData(0, 28, 135, 127).data, out = new Array(135 * 127);
  for (let p = 0; p < out.length; p++) out[p] = Math.round(.299 * d[p * 4] + .587 * d[p * 4 + 1] + .114 * d[p * 4 + 2]);
  return out;
}
