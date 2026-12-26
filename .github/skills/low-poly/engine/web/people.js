// ---------- a low-poly person from a short recipe, and the pixel faces every actor shares ----------
// recipe: { skin, hair, top, legs, shoes, accent, cape, eyeColor (hex strings), hairStyle: short long spiky bun bald cap hat
//   hood helmet, face: neutral happy angry scared sad evil none, build: slim normal bulky, extras: [cape mask glasses crown
//   horns ears backpack armor scarf belt emblem wings tail antenna beard halo gloves boots] }
import { THREE, lam, basic, tex, px, col, noise, box, plane, cone, cyl, ball, group, hex, clamp } from './ps1.js';

export const INK = 0x1c1420, BONE = 0xf1ead8;
export const shade = (c, k) => (clamp(((c >> 16) & 255) * k, 0, 255) << 16) | (clamp(((c >> 8) & 255) * k, 0, 255) << 8) | clamp((c & 255) * k, 0, 255);
const CACHE = {};
let born = 0;
const cached = (key, make) => CACHE[key] || (CACHE[key] = make());

// two eyes on a clear 16 x 8 tile: dot round big slant glow closed one none
export const eyesTex = (kind, c, brow) => cached(`e${kind}${c}${brow}`, () => tex(16, 8, (g) => {
  g.clearRect(0, 0, 16, 8);
  const ink = col(INK), W = '#ffffff', ec = col(c);
  for (const s of [-1, 1]) {
    const x = s < 0 ? 3 : 9;                      // each eye has a cell of 4 columns: 3..6 and 9..12
    if (kind === 'dot') px(g, x + 1, 2, ink, 2, 4);
    else if (kind === 'round') { px(g, x, 2, W, 4, 5); px(g, x + 1, 3, ec, 2, 3); }
    else if (kind === 'big') { px(g, x, 1, W, 4, 7); px(g, x, 2, ec, 4, 5); px(g, x + 1, 3, ink, 2, 3); px(g, x, 2, W, 1, 2); }
    else if (kind === 'slant') { for (let i = 0; i < 5; i++) { const top = 5 - Math.round(i * .7); px(g, s < 0 ? 6 - i : 9 + i, top, ec, 1, 7 - top); } px(g, s < 0 ? 5 : 10, 5, ink, 1, 2); }
    else if (kind === 'glow') px(g, x, 3, ec, 4, 2);
    else if (kind === 'closed') px(g, x, 4, ink, 4, 1);
  }
  if (kind === 'one') { px(g, 5, 1, W, 6, 6); px(g, 6, 0, W, 4, 8); px(g, 4, 2, W, 8, 4); px(g, 6, 2, ec, 4, 4); px(g, 7, 3, ink, 2, 2); }   // a round white eye
  if (brow === 'angry') { px(g, 2, 0, ink, 3, 1); px(g, 4, 1, ink, 3, 1); px(g, 11, 0, ink, 3, 1); px(g, 9, 1, ink, 3, 1); }
  if (brow === 'sad') { px(g, 2, 1, ink, 3, 1); px(g, 4, 0, ink, 3, 1); px(g, 11, 1, ink, 3, 1); px(g, 9, 0, ink, 3, 1); }
}, false));
// a mouth on a clear 16 x 6 tile: line smile frown open grin fangs none
export const mouthTex = (kind) => cached('m' + kind, () => tex(16, 6, (g) => {
  g.clearRect(0, 0, 16, 6);
  const ink = col(INK), W = '#ffffff';
  if (kind === 'line') px(g, 6, 2, ink, 4, 1);
  else if (kind === 'smile') { px(g, 5, 1, ink); px(g, 10, 1, ink); px(g, 6, 2, ink, 4, 1); }
  else if (kind === 'frown') { px(g, 6, 1, ink, 4, 1); px(g, 5, 2, ink); px(g, 10, 2, ink); }
  else if (kind === 'open') { px(g, 6, 0, ink, 4, 4); px(g, 7, 2, '#c8445a', 2, 2); }
  else if (kind === 'grin') { px(g, 2, 0, ink, 12, 5); px(g, 3, 1, W, 10, 3); for (let x = 5; x < 12; x += 3) px(g, x, 1, ink, 1, 3); g.clearRect(2, 0, 1, 1); g.clearRect(13, 0, 1, 1); g.clearRect(2, 3, 2, 2); g.clearRect(12, 3, 2, 2); }
  else if (kind === 'fangs') { px(g, 5, 1, ink, 6, 1); px(g, 5, 2, W, 1, 3); px(g, 10, 2, W, 1, 3); }
}, false));
export const faceM = (map) => basic({ map, alphaTest: .5 });
export const pattTex = (kind, c) => cached(kind + c, () => tex(16, 16, (g) => {
  noise(g, 0, 0, 16, 16, c, .04); const d = col(c, .55);
  if (kind === 'stripes') for (let y = 2; y < 16; y += 5) px(g, 0, y, d, 16, 2);
  else for (const [x, y] of [[2, 3], [10, 1], [6, 9], [13, 11], [1, 13]]) px(g, x, y, d, 3, 3);
}));
const MOOD = { neutral: ['dot', 'line', ''], happy: ['dot', 'smile', ''], angry: ['dot', 'line', 'angry'], scared: ['round', 'open', 'sad'], sad: ['dot', 'frown', 'sad'], evil: ['dot', 'grin', 'angry'],
  sleep: ['closed', 'line', ''] };

export function makePerson(o = {}) {
  const C = (k, d) => hex(o[k], d), ex = new Set(Array.isArray(o.extras) ? o.extras : []);
  const accC = C('accent', 0xf2c84a), eyeC = C('eyeColor', INK);
  const skin = lam({ color: C('skin', 0xe8b48a) }), top = lam({ color: C('top', 0xe0503c) }), legM = lam({ color: C('legs', 0x34407e) }),
    shoe = lam({ color: C('shoes', 0x2a2a34) }), hair = lam({ color: C('hair', 0x3a2a22) }), acc = lam({ color: accC }), dark = lam({ color: INK });
  const bw = o.build === 'bulky' ? 1.3 : o.build === 'slim' ? .86 : 1, sx = .25 * bw + .08;
  const g = group(null), body = group(g), hips = group(body, 0, .8, 0), wings = [];
  const legs = [-1, 1].map(s => {
    const p = group(hips, s * .115 * bw, 0, 0); box(p, .18 * bw, .74, .2, legM, 0, -.37, 0); box(p, .2 * bw, .1, .32, ex.has('boots') ? acc : shoe, 0, -.75, .05);
    if (ex.has('boots')) box(p, .2 * bw, .22, .22, acc, 0, -.6, 0);
    return p;
  });
  box(hips, .5 * bw, .62, .3, top, 0, .31, 0);
  const arms = [-1, 1].map(s => { const p = group(hips, s * sx, .56, 0); box(p, .15 * bw, .5, .17, top, 0, -.23, 0); box(p, .13 * bw, .13, .15, ex.has('gloves') ? acc : skin, 0, -.55, 0); return p; });
  const head = group(hips, 0, .83, 0), hs = o.hairStyle || 'short', helmet = hs === 'helmet';
  box(head, .36, .36, .34, helmet ? acc : skin);
  if (['short', 'long', 'spiky', 'bun'].includes(hs)) { box(head, .4, .14, .38, hair, 0, .21, -.01); box(head, .4, .3, .1, hair, 0, .06, -.18); }
  if (hs === 'long') { box(head, .42, .5, .1, hair, 0, -.2, -.19); for (const s of [-1, 1]) box(head, .06, .4, .2, hair, s * .2, -.1, -.06); }
  if (hs === 'spiky') for (const [x, z, r] of [[0, .02, 0], [-.13, .02, .5], [.13, .02, -.5], [0, -.14, 0], [-.11, -.12, .4], [.11, -.12, -.4]]) cone(head, .09, .26, 4, hair, x, .36, z, -.2, 0, r);
  if (hs === 'bun') ball(head, .12, hair, 0, .2, -.24, 1, 1, 1, 0);
  if (hs === 'cap') { box(head, .4, .14, .38, acc, 0, .21, -.01); box(head, .36, .04, .2, acc, 0, .16, .26); }
  if (hs === 'hat') { cyl(head, .36, .36, .04, 8, acc, 0, .2, 0); cyl(head, .19, .21, .22, 8, acc, 0, .32, 0); }
  if (hs === 'hood') { box(head, .44, .44, .3, top, 0, .03, -.06); box(head, .44, .1, .4, top, 0, .22, 0); }
  if (helmet) { box(head, .4, .12, .38, acc, 0, .2, 0); box(head, .3, .08, .02, basic({ color: o.eyeColor ? eyeC : 0x7af0ff }), 0, .03, .175); }
  const mood = MOOD[o.face] || MOOD.neutral;
  let eyesM = null, mouthM = null, shown = mood;
  if (!helmet && o.face !== 'none') {
    if (ex.has('mask')) { box(head, .37, .11, .36, lam({ color: C('maskColor', INK) }), 0, .03, .003); plane(head, .3, .15, faceM(eyesTex('glow', 0xffffff, '')), 0, .03, .19); }
    else if (ex.has('glasses')) { for (const s of [-1, 1]) box(head, .13, .09, .02, dark, s * .085, .03, .178); box(head, .06, .02, .02, dark, 0, .04, .178); }
    else eyesM = plane(head, .3, .15, faceM(eyesTex(o.eyes || mood[0], eyeC, mood[2])), 0, .03, .172).material;
    mouthM = plane(head, .3, .1125, faceM(mouthTex(mood[1])), 0, -.1, .172).material;
  }
  let cape = null;
  if (ex.has('cape')) { cape = group(hips, 0, .6, -.16); box(cape, .5 * bw, .95, .04, lam({ color: C('cape', accC) }), 0, -.46, -.02); cape.rotation.x = .12; }
  if (ex.has('crown')) { cyl(head, .17, .17, .09, 6, lam({ color: 0xf2c84a }), 0, .3, 0); for (let i = 0; i < 6; i++) cone(head, .04, .1, 4, lam({ color: 0xf2c84a }), Math.cos(i * 1.047) * .15, .39, Math.sin(i * 1.047) * .15); }
  if (ex.has('horns')) for (const s of [-1, 1]) cone(head, .06, .24, 5, lam({ color: BONE }), s * .15, .28, 0, 0, 0, -s * .4);
  if (ex.has('ears')) for (const s of [-1, 1]) cone(head, .05, .2, 4, skin, s * .24, .05, 0, 0, 0, -s * 1.2);
  if (ex.has('antenna')) { cyl(head, .012, .012, .26, 4, dark, 0, .36, 0); ball(head, .045, basic({ color: accC }), 0, .5, 0, 1, 1, 1, 0); }
  if (ex.has('beard')) box(head, .3, .16, .06, hair, 0, -.17, .16);
  if (ex.has('halo')) { const h = new THREE.Mesh(new THREE.TorusGeometry(.16, .022, 4, 10), basic({ color: 0xffe14d })); h.rotation.x = Math.PI / 2; h.position.y = .36; head.add(h); }
  if (ex.has('backpack')) box(hips, .36, .44, .16, acc, 0, .34, -.23);
  if (ex.has('armor')) { box(hips, .54 * bw, .3, .34, acc, 0, .45, 0); for (const s of [-1, 1]) box(hips, .2, .12, .24, acc, s * sx, .64, 0); }
  if (ex.has('scarf')) { box(hips, .4, .1, .36, acc, 0, .63, 0); box(hips, .1, .34, .04, acc, .12, .44, -.19); }
  if (ex.has('belt')) { box(hips, .52 * bw, .08, .32, acc, 0, .04, 0); box(hips, .1, .1, .02, lam({ color: BONE }), 0, .04, .165); }
  if (ex.has('emblem')) box(hips, .2, .2, .02, basic({ color: accC }), 0, .38, .155);
  if (ex.has('tail')) box(hips, .07, .07, .55, top, 0, .06, -.38, .5);
  if (ex.has('wings')) for (const s of [-1, 1]) { const w = group(hips, s * .1, .46, -.17); box(w, .52, .28, .04, lam({ color: C('wingColor', 0xf4f4f4) }), s * .28, .06, 0); box(w, .34, .2, .04, lam({ color: C('wingColor', 0xf4f4f4) }), s * .6, -.02, 0); wings.push(w); }
  const me = born++;
  const rig = { kind: 'person', g, body, h: hs === 'hat' || hs === 'spiky' || ex.has('crown') || ex.has('horns') ? 1.98 : 1.84, w: .8 * bw, hop: 0, float: 0, spin: 0,
    hand: new THREE.Vector3(sx + .12, 1.2, .24), crown: { p: new THREE.Vector3(0, 1.63, 0), r: .2, top: 1.84 } };   // crown: the head, for what is worn on it
  // p: walk 0..1, ph (stride phase), aL / aR (0 = arm down, .52 = pointing ahead, 1 = straight up), wave, hx / hy (head), flap
  rig.pose = (p, t) => {
    const a = Math.sin(p.ph) * .62 * p.walk, f = MOOD[p.mood] || mood;
    if (f !== shown && mouthM) { shown = f; mouthM.map = mouthTex(f[1]); if (eyesM) eyesM.map = eyesTex(f === mood && o.eyes ? o.eyes : f[0], eyeC, f[2]); }
    legs[0].rotation.x = a; legs[1].rotation.x = -a;
    arms[0].rotation.set(-a * .8 - p.aL * 2.95, 0, -p.aL * .22);
    arms[1].rotation.set(a * .8 - p.aR * 2.95, 0, p.aR * .22 + Math.sin(t * 13) * .32 * p.wave);
    hips.position.y = .8 + Math.abs(Math.cos(p.ph)) * .035 * p.walk;
    head.rotation.set(p.hx, p.hy + Math.sin(t * .8 + me * 2.4) * .12 * (1 - p.walk), 0);
    if (cape) cape.rotation.x = .12 + p.walk * .3 + p.flap * .5 + Math.sin(t * 2.2) * .04;
    wings.forEach((w, i) => { w.rotation.y = (i ? -1 : 1) * (.25 + (.5 + .5 * Math.sin(t * (5 + 11 * p.flap))) * (.2 + .6 * p.flap)); });
  };
  return rig;
}
