// ---------- the stage: the scenes of window.REEL, the camera, the finished frame ----------
// REEL = { duration, cast: { id: recipe }, captions: [{ s, e, words: [{ w, s, e }] }],
//   scenes: [{ start, end, place, light, effect, cast: [{ id, mark }], beats: [{ t, who, do, to, text, color }],
//              camera: [{ kind, focus, t0, t1 }] }] }       (times of a scene's beats and camera are seconds into that scene)
// Everything in it was checked and filled in by pipeline/explainer/lowpoly.py; the stage only plays it.
//   window.frame(t, words, poster) -> the frame at t, 360 x 640, as a PNG data URL (the renderer enlarges it)
//   window.probe(t) -> what is where in that frame, for the checks
import { THREE, renderer, RW, RH, disc, basic, bitText, clamp, lerp, ease, reseed, FLAT } from './ps1.js';
import { buildPlace } from './places.js';
import { makePerson } from './people.js';
import { makeCreature } from './creatures.js';
import { makeProp } from './props.js';
import { MARKS, tk, compile, evalActor, facing } from './tracks.js';
import { weather } from './fx.js';

const REEL = window.REEL, FOV = 46, TV = Math.tan(FOV * Math.PI / 360), TH = TV * RW / RH;
const camera = new THREE.PerspectiveCamera(FOV, RW / RH, .1, 140);
const SIZE = { tiny: .5, small: .72, normal: 1, big: 1.5, huge: 2.3, giant: 3.4 }, INDOOR = ['room', 'lab', 'cave'];
// The camera stands still unless the shot is one that moves (orbit, push, follow): a picture of pixel noise that shifts
// as a whole in every frame makes a file three times the size. Where it stands for each kind of shot: turned to the side (yaw), raised (pitch), how much air around the subject (m)
const SETUP = {
  wide: { yaw: .24, pitch: .15, m: 1.15 }, front: { yaw: 0, pitch: .08, m: 1.25 }, close: { yaw: -.3, pitch: .06, m: 1.2, crop: 1 },
  low: { yaw: .22, pitch: -.2, m: 1.3 }, high: { yaw: 0, pitch: .7, m: 1.35 }, orbit: { yaw: 0, pitch: .16, m: 1.35, orbit: .45 },
  push: { yaw: .2, pitch: .14, m: 1.45, push: .78 }, follow: { yaw: .3, pitch: .13, m: 1.8, live: 1 },
};
const V3 = new THREE.Vector3(), pos = new THREE.Vector3(), tgt = new THREE.Vector3();
let POSTER = false;                                    // a poster frame: the cast stands lower, the title goes over it

function actor(sc, c, i) {
  const recipe = REEL.cast[c.id]; if (!recipe) return;
  const rig = recipe.kind === 'person' ? makePerson(recipe) : recipe.kind === 'prop' ? makeProp(recipe) : makeCreature(recipe), base = SIZE[recipe.size] || 1;
  const A = { id: c.id, n: i, rig, base, shape: recipe.shape, sNow: base, H: rig.h * base, W: rig.w * base, mark: MARKS[c.mark] ? c.mark : 'center', ov: [], hold: [], transit: [], cur: {} };
  A.mid = () => V3.set(A.cur.x, A.cur.y + rig.h * A.cur.s * A.cur.sy * .55, A.cur.z);
  A.top = () => V3.set(A.cur.x, A.cur.y + rig.h * A.cur.s * A.cur.sy + .15, A.cur.z);
  sc.S.add(rig.g); A.shadow = disc(sc.S, .5, 10, basic({ color: 0x000000, transparent: true, opacity: .3, depthWrite: false }), 0, .03, 0, FLAT);
  sc.actors[c.id] = A; sc.order.push(A);
}

function build(d, n) {
  const sc = { S: new THREE.Scene(), n, start: d.start, end: d.end, dur: d.end - d.start, actors: {}, order: [], fx: [], shakes: [], moments: [], indoor: INDOOR.includes(d.place),
    beats: [...(d.beats || [])].sort((p, q) => p.t - q.t), setups: d.camera && d.camera.length ? d.camera : [{ kind: 'wide', t0: 0, t1: 1e9 }] };
  reseed(1996 + n * 31);
  sc.place = buildPlace(sc.S, d.place, d.light);
  (d.cast || []).forEach((c, i) => actor(sc, c, i));
  // the row of marks widens until neighbours have room
  let K = 1;
  for (const A of sc.order) for (const B of sc.order) {
    const a = MARKS[A.mark], b = MARKS[B.mark], dx = Math.abs(a[0] - b[0]);
    if (A !== B && dx > .1 && Math.abs(a[1] - b[1]) < 1.2 && A.rig.float !== 2 && B.rig.float !== 2) K = Math.max(K, ((A.W + B.W) / 2 + .45) / dx);
  }
  sc.K = Math.min(K, 3.5);
  for (const A of sc.order) {
    // a thing put in front of someone who stands in the middle goes a step to the side: it must not hide them
    const blocks = A.mark === 'front' && A.rig.kind === 'prop' && sc.order.some(B => B !== A && (B.mark === 'center' || B.mark === 'back'));
    const m = MARKS[A.mark], sky = A.rig.float === 2, x = blocks ? (A.n % 2 ? .85 : -.85) * sc.K : m[0] * sc.K, z = m[1] - (sky ? 2 : 0);
    A.hover = sky ? 2.6 + (A.n % 2) * .5 : A.mark === 'air' ? 1.5 : A.rig.float ? (A.rig.kind === 'prop' ? Math.max(.4, 1.15 - A.H / 2) : .45) : 0;
    A.home = { x, z };
    A.tr = { x: tk(x), z: tk(z), ry: tk(A.rig.kind === 'prop' ? 0 : facing(x)), s: tk(A.base), sy: tk(1), sw: tk(1), vis: tk(1), rz: tk(0), hov: tk(A.hover) };
  }
  compile(sc);
  sc.tick = weather(sc, d.effect);
  for (const su of sc.setups) if (!(SETUP[su.kind] || SETUP.wide).live) {
    const t1 = Math.min(su.t1, sc.dur), times = [0, .17, .33, .5, .67, .83, 1].map(k => lerp(su.t0 + .05, t1 - .05, k));
    su.box = frameBox(sc, su, times.concat(sc.moments.filter(t => t > su.t0 && t < t1)), true);
  }
  return sc;
}

// the box the camera has to hold: the actors of a shot over the times it lasts
function grow(B, A, lt, crop, live) {
  const S = A.cur;
  if (!S.vis || S.s < .05 || (!live && A.transit.some(w => lt >= w[0] && lt < w[1])) || A.hold.some(h => lt >= h.t0 && lt < h.t1)) return;
  const cr = Math.abs(Math.cos(S.ry)), sr = Math.abs(Math.sin(S.ry)), deep = (A.rig.d || A.rig.w) * S.s;   // a long body turned sideways is wide, turned to the camera it reaches towards it
  B.dz = Math.max(B.dz, (deep * cr + A.rig.w * S.s * sr) / 2);
  const c = Math.abs(Math.cos(S.rz)), s = Math.abs(Math.sin(S.rz)), w0 = (A.rig.w * cr + (A.rig.d || A.rig.w) * sr) * S.s * S.sw, h0 = A.rig.h * S.s * Math.max(S.sy, .15), w = w0 * c + h0 * s, h = h0 * c + w0 * s;
  B.x0 = Math.min(B.x0, S.x - w / 2); B.x1 = Math.max(B.x1, S.x + w / 2); B.y0 = Math.min(B.y0, S.y + (crop ? h * .42 : 0)); B.y1 = Math.max(B.y1, S.y + h * (crop ? 1.06 : 1)); B.z += S.z; B.n++;
}
function frameBox(sc, su, times, fresh) {
  const P = SETUP[su.kind] || SETUP.wide, F = (P.crop || P.live) && sc.actors[su.focus], one = F ? (F.becomes ? [F, F.becomes] : [F]) : null;   // a shot on someone stays on what he turns into
  for (const list of [one, sc.order]) {
    if (!list) continue;
    const B = { x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9, z: 0, dz: 0, n: 0, seen: 0 };
    for (const lt of times) {
      if (fresh) for (const A of sc.order) evalActor(A, lt, sc.start + lt);
      const n = B.n;
      for (const A of list) grow(B, A, lt, P.crop && list === one && (A.rig.kind === 'person' || A.rig.h > A.rig.w * 1.3), P.live);
      if (B.n > n) B.seen++;
    }
    if (B.n && (list !== one || B.seen * 2 >= times.length)) { B.z /= B.n; return B; }   // whoever is gone for most of a shot is not its subject
  }
  return { x0: -1.2, x1: 1.2, y0: 0, y1: 1.8, z: 0, dz: 0 };
}
function aim(sc, lt, t) {
  const su = sc.setups.find(s => lt < s.t1) || sc.setups[sc.setups.length - 1], P = SETUP[su.kind] || SETUP.wide, B = su.box || frameBox(sc, su, [lt], false);
  const k = clamp((lt - su.t0) / Math.max(.1, Math.min(su.t1, sc.dur) - su.t0)), sgn = sc.n % 2 ? -1 : 1;
  const cx = (B.x0 + B.x1) / 2, cy = (B.y0 + B.y1) / 2, w = Math.max(B.x1 - B.x0, 1), h = Math.max(B.y1 - B.y0, 1);
  const yaw = (P.yaw + (P.orbit ? lerp(-P.orbit, P.orbit, k) : 0)) * sgn, m = P.m * (P.push ? lerp(1, P.push, ease(k)) : 1), cp = Math.cos(P.pitch);
  const d = (Math.max(h / 2 / TV, (w / 2 * Math.cos(yaw) + .5 * Math.abs(Math.sin(yaw))) / TH, 1.9) * m + Math.max(0, B.dz - .45)) * (POSTER ? 1.15 : 1);
  pos.set(cx + Math.sin(yaw) * cp * d, Math.max(.35, cy + Math.sin(P.pitch) * d), B.z + Math.cos(yaw) * cp * d);
  if (sc.indoor) { pos.x = clamp(pos.x, -6, 6); pos.y = Math.min(pos.y, 4.6); }
  tgt.set(cx, cy - d * TV * (POSTER ? -.28 : .12), B.z);                              // the subject sits a little above the middle: the words go below it
  for (const [t0, amp] of sc.shakes) if (lt >= t0 && lt < t0 + .4) { const f = amp * (1 - (lt - t0) / .4) * d / 6; pos.x += Math.sin(lt * 70) * f; pos.y += Math.cos(lt * 61) * f; }
  camera.position.copy(pos); camera.lookAt(tgt); camera.updateMatrixWorld();
  return su;
}

const scenes = REEL.scenes.map(build);
let setup = null;
function renderAt(t) {
  const sc = scenes.find(s => t < s.end) || scenes[scenes.length - 1], lt = clamp(t - sc.start, 0, sc.dur);
  sc.place.tick(t); sc.tick(t);
  for (const A of sc.order) evalActor(A, lt, t);
  setup = aim(sc, lt, t);
  for (const f of sc.fx) { const on = lt >= f.t0 && lt < f.t1; f.m.visible = on; if (on) f.u((lt - f.t0) / (f.t1 - f.t0), lt - f.t0, camera); }
  renderer.render(sc.S, camera);
  return sc;
}

// ------------------------------------------------------------ the finished frame: the picture 3x, the spoken words, the fades
// The frame leaves the page as it was rendered, 360 x 640, and the renderer (pipeline/explainer/lowpoly.py) enlarges it
// three times with hard pixels. Enlarging it here and sending 1080 x 1920 cost four times the work for the same picture.
// So the words are pixel letters too: the bitmap font at 3x (2x for a long phrase), the word being spoken in yellow.
const out = document.createElement('canvas'); out.width = RW; out.height = RH;
const g2 = out.getContext('2d', { willReadFrequently: true }), CAP_Y = 432, LINES = new Map();   // kept in memory: it is read out in every frame
const plain = (w) => w.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"').replace(/[\u2013\u2014]/g, '-').toUpperCase();
function line(c, now) {
  const key = c.s + '|' + now; let cv = LINES.get(key); if (cv) return cv;
  const ws = c.words.map(w => plain(w.w)), n = ws.join(' ').length, s = n * 18 - 3 <= RW - 26 ? 3 : 2, pad = 5;
  cv = document.createElement('canvas'); cv.width = n * 6 * s - s + 1 + 2 * pad; cv.height = 7 * s + 2 * pad;
  const g = cv.getContext('2d');
  g.fillStyle = 'rgba(8,6,18,.62)'; g.fillRect(1, 0, cv.width - 2, cv.height); g.fillRect(0, 1, cv.width, cv.height - 2);   // a dark plate, as under the text of a game: the words read on any floor
  const put = (text, x, c) => { bitText(g, text, x, pad, s, c); bitText(g, text, x + 1, pad, s, c); };                     // each letter twice, a pixel apart: bold
  for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [1, 1]]) { bitText(g, ws.join(' '), pad + dx, pad + dy, s, '#000'); bitText(g, ws.join(' '), pad + dx + 1, pad + dy, s, '#000'); }
  let x = pad; ws.forEach((w, i) => { put(w, x, i === now ? '#fff21a' : '#ffffff'); x += (w.length + 1) * 6 * s; });
  LINES.set(key, cv); return cv;
}
function captions(t) {
  const c = (REEL.captions || []).find(c => t >= c.s && t < c.e); if (!c) return;
  let now = -1; c.words.forEach((w, i) => { if (t >= w.s) now = i; });
  const cv = line(c, now); g2.drawImage(cv, Math.round((RW - cv.width) / 2), CAP_Y);
}
window.frame = (t, words = true, poster = false) => {
  POSTER = poster; renderAt(t); POSTER = false;
  g2.drawImage(renderer.domElement, 0, 0);
  if (words) {
    captions(t);
    const f = Math.min(1, (t + .02) / .3, (REEL.duration - t) / .5);
    if (f < 1) { g2.fillStyle = `rgba(0,0,0,${(1 - Math.max(0, f)).toFixed(3)})`; g2.fillRect(0, 0, RW, RH); }
  }
  return out.toDataURL('image/png');
};
// for the checks: which scene and shot, where every visible actor is on screen (0..1, y down), and the picture as 18 x 32 greys
const small = document.createElement('canvas'); small.width = 18; small.height = 32;
const gs = small.getContext('2d', { willReadFrequently: true });
window.probe = (t) => {
  const sc = renderAt(t), actors = {};
  for (const A of sc.order) {
    if (!A.rig.g.visible) continue;
    const S = A.cur, w = A.rig.w * S.s * S.sw / 2, h = A.rig.h * S.s * S.sy; let x0 = 9, x1 = -9, y0 = 9, y1 = -9;
    for (const dx of [-w, w]) for (const dy of [0, h]) { V3.set(S.x + dx, S.y + dy, S.z).project(camera); x0 = Math.min(x0, V3.x); x1 = Math.max(x1, V3.x); y0 = Math.min(y0, V3.y); y1 = Math.max(y1, V3.y); }
    actors[A.id] = [(x0 + 1) / 2, (1 - y1) / 2, (x1 + 1) / 2, (1 - y0) / 2].map(v => +v.toFixed(3));
  }
  gs.drawImage(renderer.domElement, 0, 0, 18, 32);
  const p = gs.getImageData(0, 0, 18, 32).data, grey = [];
  for (let i = 0; i < p.length; i += 4) grey.push(Math.round(p[i] * .3 + p[i + 1] * .59 + p[i + 2] * .11));
  return { scene: sc.n, shot: sc.setups.indexOf(setup), kind: setup.kind, actors, grey };
};
window.READY = Promise.resolve().then(() => { renderAt(0); return true; });
// index.html?play in a browser plays the reel without sound
if (location.search.includes('play')) { const t0 = performance.now(), loop = () => { window.frame(((performance.now() - t0) / 1000) % REEL.duration); requestAnimationFrame(loop); }; document.body.appendChild(out); out.style.cssText = 'height:96vh;image-rendering:pixelated;display:block;margin:0 auto'; document.getElementById('c').style.display = 'none'; loop(); }
