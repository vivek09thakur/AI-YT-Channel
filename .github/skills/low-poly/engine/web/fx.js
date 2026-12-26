// ---------- effects: bursts, sparks, beams, auras, tags over a head, weather ----------
// Every effect is made when the scene is compiled and is a pure function of the scene's clock: { t0, t1, m, u(k, lt, cam) }.
// A is an actor of the stage (stage.js): A.mid() / A.top() give where it is in the frame being drawn, A.cur its state.
import { THREE, basic, tex, px, col, bitText, box, plane, disc, ball, group, hex, easeOut, backOut } from './ps1.js';

const a = new THREE.Vector3(), b = new THREE.Vector3();
const add = (sc, t, d, m, u) => { m.visible = false; sc.fx.push({ t0: t, t1: t + d, m, u }); };
const frac = (x) => x - Math.floor(x);

export function flash(sc, t, A, color, size = 1.2, d = .36) {
  const m = disc(sc.S, .5, 8, basic({ color: hex(color, 0xffffff), transparent: true, depthWrite: false, depthTest: false, fog: false })); m.renderOrder = 9;
  add(sc, t, d, m, (k, lt, cam) => { m.position.copy(A.mid()); m.quaternion.copy(cam.quaternion); m.scale.setScalar(size * (.25 + easeOut(k) * .75)); m.material.opacity = .85 * (1 - k); });
}
export function sparks(sc, t, A, color, n = 9, d = .7) {
  const g = group(sc.S), m = basic({ color: hex(color, 0xffe14d), fog: false }), bits = [];
  for (let i = 0; i < n; i++) bits.push(box(g, .09, .09, .09, m));
  add(sc, t, d, g, (k, lt) => {
    g.position.copy(A.mid());
    bits.forEach((s, i) => { const an = i * 2.399, r = (1.2 + (i % 3) * .5) * lt; s.position.set(Math.cos(an) * r, Math.sin(an) * r * .8 + 1.2 * lt - 3.5 * lt * lt, Math.sin(an * 1.7) * r * .6); s.scale.setScalar(1 - k); s.rotation.set(lt * 9, lt * 7, 0); });
  });
}
// a soft disc behind the actor; growing = it swells while it charges
export function halo(sc, t, d, A, color, growing = 0) {
  const c = hex(color, 0xfff2a0), g = group(sc.S);
  const m1 = disc(g, .5, 10, basic({ color: c, transparent: true, opacity: .45, depthWrite: false, fog: false })), m2 = disc(g, .78, 10, basic({ color: c, transparent: true, opacity: .2, depthWrite: false, fog: false }));
  add(sc, t, d, g, (k, lt, cam) => {
    const p = A.mid(), w = Math.min(1, lt / .2, (d - lt) / .25), r = Math.max(A.rig.h, A.rig.w) * A.cur.s * (1.2 + .16 * Math.sin(lt * 9)) * (growing ? .5 + k : 1);
    b.copy(p).sub(cam.position).normalize(); g.position.copy(p).addScaledVector(b, .5); g.quaternion.copy(cam.quaternion); g.scale.setScalar(r);
    m1.material.opacity = .45 * w; m2.material.opacity = .2 * w;
  });
}
export function beam(sc, t, d, A, T, color) {
  const g = group(sc.S), core = box(g, 1, 1, 1, basic({ color: 0xffffff, fog: false })), glow = box(g, 1, 1, 1, basic({ color: hex(color, 0x7af0ff), transparent: true, opacity: .55, depthWrite: false, fog: false }));
  add(sc, t, d, g, (k, lt) => {
    a.copy(A.mid()); b.copy(T.mid()); b.lerpVectors(a, b, Math.min(1, lt / .15));
    const L = Math.max(a.distanceTo(b), .01), th = (.08 + .03 * Math.sin(lt * 40)) * Math.min(1, (d - lt) / .2) * Math.max(1, A.cur.s * .7);
    for (const [m, w] of [[core, th], [glow, th * 2.6]]) { m.position.lerpVectors(a, b, .5); m.lookAt(b); m.scale.set(w, w, L); }
  });
}
// something thrown from A to T in an arc
export function shot(sc, t, d, A, T, color) {
  const m = ball(sc.S, .14, basic({ color: hex(color, 0xffe14d), fog: false }), 0, 0, 0, 1, 1, 1, 0);
  add(sc, t, d, m, (k) => { a.copy(A.mid()); b.copy(T.mid()); m.position.lerpVectors(a, b, k); m.position.y += Math.sin(Math.PI * k) * .8; });
}
export function dust(sc, t, A, d = .55) {
  const g = group(sc.S), m = basic({ color: 0xd8d0c0, transparent: true, opacity: .7, depthWrite: false }), bits = [];
  for (let i = 0; i < 6; i++) bits.push(box(g, .16, .16, .16, m));
  add(sc, t, d, g, (k) => {
    g.position.set(A.cur.x, .08, A.cur.z); m.opacity = .7 * (1 - k);
    bits.forEach((s, i) => { const an = i * 1.047, r = .3 + easeOut(k) * (.5 + A.W * .4); s.position.set(Math.cos(an) * r, easeOut(k) * .25, Math.sin(an) * r * .6); s.scale.setScalar(1 - k * .8); });
  });
}

// ------------------------------------------------------------ a tag of pixel letters over a head
const TAGS = {};
function tagTex(text, fg, bg) {
  const s = String(text).toUpperCase().replace(/[^A-Z0-9 .\-<>?!:%+\/,']/g, '').slice(0, 14) || '?', k = s + fg + bg;
  if (TAGS[k]) return TAGS[k];
  const w = s.length * 12 + 8, h = 24;
  const t = tex(w, h, (g) => { px(g, 0, 0, col(fg), w, h); px(g, 1, 1, col(bg), w - 2, h - 2); bitText(g, s, 5, 5, 2, col(fg)); }, false);
  t.userData = { w, h };
  return (TAGS[k] = t);
}
function board(sc, t, d, A, pick, big) {
  const m = plane(sc.S, 1, 1, basic({ map: pick(0, 0), transparent: true, depthTest: false, depthWrite: false, fog: false })); m.renderOrder = 10;
  add(sc, t, d, m, (k, lt, cam) => {
    const map = pick(k, lt), p = A.top(), hgt = cam.position.distanceTo(p) * (big ? .062 : map.userData.w < 50 ? .075 : .05), pop = backOut(Math.min(1, lt / .22)) * Math.min(1, (d - lt) / .15);
    if (m.material.map !== map) { m.material.map = map; m.material.needsUpdate = true; }
    m.position.set(p.x, p.y + hgt * .6 + Math.sin(lt * 3) * .03, p.z); m.quaternion.copy(cam.quaternion);
    // the whole tag stays in the frame: no wider than it, and pushed in from an edge it would cross
    const depth = -a.copy(m.position).applyMatrix4(cam.matrixWorldInverse).z, halfH = depth * Math.tan(cam.fov * Math.PI / 360), halfW = halfH * cam.aspect;
    const fit = Math.min(1, .9 * 2 * halfW / (hgt * map.userData.w / map.userData.h)), w = hgt * fit * map.userData.w / map.userData.h, h = hgt * fit;
    const dx = Math.max(-halfW * .96 + w / 2, Math.min(halfW * .96 - w / 2, a.x)) - a.x, dy = Math.min(halfH * .94 - h / 2, a.y) - a.y;
    m.position.addScaledVector(b.set(1, 0, 0).applyQuaternion(cam.quaternion), dx).addScaledVector(b.set(0, 1, 0).applyQuaternion(cam.quaternion), dy);
    m.scale.set(w * pop, h * pop, 1);
  });
}
export function tag(sc, t, d, A, text, color = '#ffffff', big = 0) { const map = tagTex(text, hex(color, 0xffffff), 0x1c1420); board(sc, t, d, A, () => map, big); }
// counts up to n in 1.2 s, then shows the text as it was written ("150 KG")
export function counter(sc, t, d, A, n, raw, color) {
  const fg = hex(color, 0xfff21a), whole = Number.isInteger(n);
  board(sc, t, d, A, (k, lt) => tagTex(lt >= 1.2 ? raw : (whole ? String(Math.round(n * easeOut(lt / 1.2))) : (n * easeOut(lt / 1.2)).toFixed(1)), fg, 0x1c1420), 1);
}

// ------------------------------------------------------------ weather over the whole place
const WEATHER = { rain: [90, 0xa8d0ff], snow: [70, 0xffffff], embers: [40, 0xff9a3a], leaves: [30, 0xe8a23c], bubbles: [30, 0xcfeeff], dust: [40, 0xe6d8b8], stars: [50, 0xffffff] };
export function weather(sc, kind) {
  if (kind === 'fog') { sc.S.fog = new THREE.Fog(sc.S.background ? sc.S.background.getHex() : 0x888888, 7, 34); return () => {}; }
  const W = WEATHER[kind]; if (!W) return () => {};
  const m = basic({ color: W[1], fog: false }), rain = kind === 'rain', bits = [];
  for (let i = 0; i < W[0]; i++) bits.push(box(sc.S, rain ? .025 : .07, rain ? .5 : .07, rain ? .025 : .07, m));
  return (t) => bits.forEach((s, i) => {
    const h1 = frac(i * .6180339), h2 = frac(i * .7548777), h3 = frac(i * .5698403);
    let y = .3 + h3 * 2.6, sway = Math.sin(t * 1.3 + i) * .35;
    if (rain) { y = 8 - ((t * 11 + h3 * 8) % 8); sway = 0; }
    else if (kind === 'snow') y = 7 - ((t * 1.1 + h3 * 7) % 7);
    else if (kind === 'leaves') { y = 6 - ((t * .9 + h3 * 6) % 6); s.rotation.set(t * 2 + i, t * 1.5, 0); }
    else if (kind === 'embers' || kind === 'bubbles') y = (t * 1.2 * (.5 + h3) + h3 * 6) % 6;
    else if (kind === 'stars') { y = 1.5 + h3 * 5; sway = 0; s.scale.setScalar(.5 + .5 * Math.sin(t * 3 + i * 1.7)); }
    s.position.set(h1 * 14 - 7 + sway, y, h2 * 9 - 5);
  });
}
