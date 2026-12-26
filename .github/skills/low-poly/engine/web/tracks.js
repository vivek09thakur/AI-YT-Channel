// ---------- tracks: what every actor does, compiled from the beats of a scene ----------
// A beat is { t (seconds into the scene), who, do, to, text, color }. Compiling turns the beats into keyed channels
// (x, z, facing, size, squash, hover, shown) plus overlays that last a moment (a jump, a wave), so the state of any
// actor at any time is a pure function of the clock: frames can be drawn in any order and by several workers.
import { clamp, ease, easeOut, easeIn, backOut } from './ps1.js';
import * as FX from './fx.js';

export const MARKS = { 'far-left': [-1.9, 0], left: [-.95, 0], center: [0, 0], right: [.95, 0], 'far-right': [1.9, 0], 'back-left': [-1.4, -1.5], back: [0, -1.6],
  'back-right': [1.4, -1.5], 'front-left': [-.8, 1.0], front: [0, 1.1], 'front-right': [.8, 1.0], air: [0, 0] };
export const VERBS = ['idle', 'enter', 'exit', 'walk', 'run', 'dash', 'fly', 'float', 'land', 'jump', 'cheer', 'spin', 'turn', 'look', 'nod', 'no', 'grow', 'shrink', 'shake',
  'scared', 'glow', 'flash', 'sparks', 'charge', 'melt', 'rise', 'vanish', 'appear', 'swap', 'fall', 'down', 'up', 'hit', 'beam', 'throw', 'hold', 'drop', 'point', 'wave',
  'talk', 'think', 'surprise', 'laugh', 'sad', 'sleep', 'dance', 'explode', 'label', 'count', 'wear'];
const OVER = new Set(['skull', 'helmet', 'cube', 'crate', 'orb', 'bowl', 'egg']);   // what is worn over a head; anything else sits on top of it
const NEAR = 3.2, lin = (k) => k, step = () => 1;   // NEAR: how far outside its mark someone starts who walks in

// ------------------------------------------------------------ keyed channels
export const tk = (v) => ({ v0: v, k: [], dirty: false });
function run(tr, n, t) {
  let v = tr.v0;
  for (let i = 0; i < n; i++) { const k = tr.k[i]; if (t < k.t0) break; v = t >= k.t1 ? k.to : k.from + (k.to - k.from) * k.e(clamp((t - k.t0) / (k.t1 - k.t0))); }
  return v;
}
function settle(tr) { tr.k.sort((p, q) => p.t0 - q.t0); tr.dirty = false; for (let i = 0; i < tr.k.length; i++) tr.k[i].from = run(tr, i, tr.k[i].t0); }
export const at = (tr, t) => { if (tr.dirty) settle(tr); return run(tr, tr.k.length, t); };
export const key = (tr, t0, d, to, e = ease) => { tr.k.push({ t0, t1: t0 + Math.max(d, 1e-4), from: 0, to, e }); tr.dirty = true; };

export const facing = (x) => clamp(-x * .33, -.55, .55);          // an actor turns a little towards the middle of the stage
const ov = (A, t, d, f) => A.ov.push({ t0: t, t1: t + d, f });
const ramp = (lt, d, edge = .15) => clamp(Math.min(lt / edge, (d - lt) / edge));
// where a move ends: next to another actor, on a mark, or null
function spot(sc, A, b) {
  const T = sc.actors[b.to];
  if (T && T !== A) { const tx = at(T.tr.x, b.t), s = at(A.tr.x, b.t) <= tx ? -1 : 1; return [tx + s * ((A.W + T.W) * .45 + .2), at(T.tr.z, b.t) + .05]; }
  const m = MARKS[b.to];
  if (!m) return null;
  // a mark where someone already stands: stop beside them, not inside them
  const x = m[0] * sc.K, O = sc.order.find(O => O !== A && O.rig.float !== 2 && !O.hold.length && at(O.tr.vis, b.t) > .5
    && Math.hypot(at(O.tr.x, b.t) - x, at(O.tr.z, b.t) - m[1]) < (A.W + O.W) * .4);
  return O ? [at(O.tr.x, b.t) + (at(A.tr.x, b.t) <= at(O.tr.x, b.t) ? -1 : 1) * ((A.W + O.W) * .45 + .2), m[1] + .05] : [x, m[1]];
}
function move(sc, A, t, x, z, speed, o = {}) {
  const x0 = at(A.tr.x, t), z0 = at(A.tr.z, t), d = o.d || clamp(Math.hypot(x - x0, z - z0) / speed, .4, 2.6), fly = o.fly || at(A.tr.hov, t) > .3;
  key(A.tr.x, t, d, x, o.e || lin); key(A.tr.z, t, d, z, o.e || lin);
  if (Math.abs(x - x0) > .2) { const dir = Math.sign(x - x0) * 1.15; key(A.tr.ry, t, .15, dir); key(A.tr.ry, t + d - .05, .3, o.keep ? dir : facing(x)); }
  ov(A, t, d, (S, k, lt) => { const w = ramp(lt, d); if (fly) { S.flap = 1; S.rx = .3 * w; } else { S.walk = w; S.ph = lt * (speed > 2.6 ? 12 : 7.4); } });
  return d;
}
const size = (A) => Math.max(1, A.H);

const V = {
  idle() {},
  enter(sc, A, b) {
    const p = spot(sc, A, b) || [A.home.x, A.home.z], s = p[0] < -.05 ? -1 : p[0] > .05 ? 1 : (A.n % 2 ? 1 : -1);
    key(A.tr.x, b.t, 0, p[0] + s * (NEAR + A.W / 2), step); key(A.tr.z, b.t, 0, p[1], step); key(A.tr.vis, b.t, 0, 1, step);
    const d = move(sc, A, b.t, p[0], p[1], 3.4, { d: 1.1 }); A.transit.push([b.t - .01, b.t + d * .45]); sc.moments.push(b.t + d * .5);
  },
  exit(sc, A, b) {
    const x0 = at(A.tr.x, b.t), s = x0 < -.05 ? -1 : x0 > .05 ? 1 : (A.n % 2 ? -1 : 1), d = move(sc, A, b.t, x0 + s * (NEAR + A.W / 2), at(A.tr.z, b.t), 3.4, { d: 1.1, keep: 1 });
    key(A.tr.vis, b.t + d, 0, 0, step); A.transit.push([b.t + d * .55, b.t + d + .01]); sc.moments.push(b.t + d * .5);
  },
  walk(sc, A, b) { const p = spot(sc, A, b) || [at(A.tr.x, b.t) * .35, at(A.tr.z, b.t)]; move(sc, A, b.t, p[0], p[1], 1.7); },
  run(sc, A, b) { const p = spot(sc, A, b) || [-at(A.tr.x, b.t), at(A.tr.z, b.t)]; move(sc, A, b.t, p[0], p[1], 3.8); },
  dash(sc, A, b) { const p = spot(sc, A, b) || [-at(A.tr.x, b.t), at(A.tr.z, b.t)]; move(sc, A, b.t, p[0], p[1], 9, { d: .32, e: easeOut }); FX.dust(sc, b.t, A); },
  fly(sc, A, b) {
    const p = spot(sc, A, b) || [-at(A.tr.x, b.t) || .95 * sc.K, at(A.tr.z, b.t)];
    key(A.tr.hov, b.t, .5, Math.max(at(A.tr.hov, b.t), 1.1 + .2 * A.H), easeOut); move(sc, A, b.t + .15, p[0], p[1], 3.2, { fly: 1 });
  },
  float(sc, A, b) { key(A.tr.hov, b.t, .9, Math.max(at(A.tr.hov, b.t), .8 + .2 * A.H), easeOut); },
  land(sc, A, b) { key(A.tr.hov, b.t, .5, 0, easeIn); FX.dust(sc, b.t + .5, A); },
  jump(sc, A, b) { const h = .45 + .3 * A.H; ov(A, b.t, .62, (S, k) => { S.y += Math.sin(Math.PI * k) * h; S.sy *= 1 + .14 * Math.sin(Math.PI * k); }); },
  cheer(sc, A, b) { ov(A, b.t, 1.5, (S, k, lt) => { S.mood = 'happy'; S.aL = S.aR = ramp(lt, 1.5); S.y += Math.abs(Math.sin(k * Math.PI * 3)) * .26 * A.base; }); },
  spin(sc, A, b) { ov(A, b.t, .8, (S, k) => { S.ry += Math.PI * 2 * ease(k); }); },
  // to someone: turns to face them and stays so; to nobody: turns round on the spot and comes back to the viewer
  turn(sc, A, b, T) {
    if (T) key(A.tr.ry, b.t, .3, Math.sign(at(T.tr.x, b.t) - at(A.tr.x, b.t) || 1) * 1.2);
    else { const s = at(A.tr.x, b.t) >= 0 ? 1 : -1; ov(A, b.t, 1.6, (S, k, lt) => { S.ry += s * 1.5 * ramp(lt, 1.6, .3); }); }
  },
  look(sc, A, b, T) { const dir = T ? Math.sign(at(T.tr.x, b.t) - at(A.tr.x, b.t) || 1) : 0; ov(A, b.t, 1.6, (S, k, lt) => { const w = ramp(lt, 1.6, .2); if (dir) S.hy = dir * .7 * w; else S.hx = -.4 * w; }); },
  nod(sc, A, b) { ov(A, b.t, .8, (S, k) => { S.hx = Math.sin(k * Math.PI * 4) * .28; }); },
  no(sc, A, b) { ov(A, b.t, .9, (S, k) => { S.hy = Math.sin(k * Math.PI * 4) * .45; }); },
  grow(sc, A, b) { A.sNow = Math.min(at(A.tr.s, b.t) * 1.8, 6); key(A.tr.s, b.t, .7, A.sNow, backOut); },
  shrink(sc, A, b) { A.sNow = at(A.tr.s, b.t) * .45; key(A.tr.s, b.t, .6, A.sNow, ease); },
  shake(sc, A, b) { ov(A, b.t, .8, (S, k, lt) => { S.x += Math.sin(lt * 47) * .05 * (1 - k); S.rz += Math.sin(lt * 39) * .06 * (1 - k); }); },
  scared(sc, A, b) {
    const x = at(A.tr.x, b.t); key(A.tr.x, b.t, .25, x + (x >= 0 ? .3 : -.3), easeOut);
    ov(A, b.t, 1.4, (S, k, lt) => { const w = ramp(lt, 1.4); S.mood = 'scared'; S.aL = S.aR = .8 * w; S.x += Math.sin(lt * 50) * .03 * w; S.rx = -.12 * w; });
  },
  glow(sc, A, b) { FX.halo(sc, b.t, 1.6, A, b.color); },
  flash(sc, A, b) { FX.flash(sc, b.t, A, b.color, 1.3 * size(A)); },
  sparks(sc, A, b) { FX.sparks(sc, b.t, A, b.color); },
  charge(sc, A, b) { FX.halo(sc, b.t, 1.3, A, b.color, 1); ov(A, b.t, 1.3, (S, k, lt) => { S.mood = 'angry'; S.x += Math.sin(lt * 50) * .03 * k; }); FX.flash(sc, b.t + 1.3, A, b.color, 1.6 * size(A)); },
  melt(sc, A, b) { key(A.tr.sy, b.t, .8, .06, easeIn); key(A.tr.sw, b.t, .8, 1.45, ease); key(A.tr.hov, b.t, .5, 0, ease); },
  rise(sc, A, b) { if (A.lying) A.lying.t1 = Math.min(A.lying.t1, b.t); key(A.tr.sy, b.t, .6, 1, backOut); key(A.tr.sw, b.t, .6, 1, ease); key(A.tr.rz, b.t, .5, 0, ease); },
  vanish(sc, A, b) { FX.flash(sc, b.t, A, b.color, 1.2 * size(A)); key(A.tr.s, b.t, .22, .001, easeIn); key(A.tr.vis, b.t + .22, 0, 0, step); key(A.tr.s, b.t + .24, 0, A.sNow, step); },
  appear(sc, A, b) {
    const p = spot(sc, A, b); if (p) { key(A.tr.x, b.t, 0, p[0], step); key(A.tr.z, b.t, 0, p[1], step); key(A.tr.ry, b.t, 0, facing(p[0]), step); }
    key(A.tr.vis, b.t, 0, 1, step); key(A.tr.s, b.t, 0, .001, step); key(A.tr.s, b.t, .4, A.sNow, backOut); FX.flash(sc, b.t, A, b.color, 1.2 * size(A));
  },
  // A turns into T: one goes in a flash and the other stands where it stood
  swap(sc, A, b, T) {
    if (!T) return V.flash(sc, A, b);
    const t = b.t + .12, x = at(A.tr.x, b.t), z = at(A.tr.z, b.t), ry = at(A.tr.ry, b.t);
    A.becomes = T; V.vanish(sc, A, b); key(T.tr.x, t, 0, x, step); key(T.tr.z, t, 0, z, step); key(T.tr.ry, t, 0, ry, step); V.appear(sc, T, { t, color: b.color });
  },
  // from the sky when it is not on stage yet; otherwise it drops to the ground, or falls over
  fall(sc, A, b) {
    if (at(A.tr.vis, b.t) > .5) { if (at(A.tr.hov, b.t) <= .3) return V.down(sc, A, b); key(A.tr.hov, b.t, .35, 0, easeIn); }
    else { key(A.tr.vis, b.t, 0, 1, step); ov(A, b.t, .5, (S, k) => { S.y += (1 - easeIn(k)) * 8; }); }
    const t = b.t + (at(A.tr.vis, b.t - .01) > .5 ? .35 : .5);
    ov(A, t, .3, (S, k) => { S.sy *= 1 - .25 * Math.sin(Math.PI * k); S.sw *= 1 + .2 * Math.sin(Math.PI * k); }); FX.dust(sc, t, A); sc.shakes.push([t, .12]);
  },
  down(sc, A, b) { A.lying = { t0: b.t + .3, t1: 1e9, f: (S) => { S.mood = 'sleep'; } }; A.ov.push(A.lying); key(A.tr.rz, b.t, .45, (at(A.tr.x, b.t) >= 0 ? -1 : 1) * 1.5, easeIn); key(A.tr.hov, b.t, .4, 0, easeIn); FX.dust(sc, b.t + .45, A); },
  up(sc, A, b) { V.rise(sc, A, b); },
  hit(sc, A, b, T) {
    if (!T) return V.jump(sc, A, b);
    const dx = at(T.tr.x, b.t) - at(A.tr.x, b.t), dz = at(T.tr.z, b.t) - at(A.tr.z, b.t), L = Math.hypot(dx, dz) || 1, reach = Math.max(0, L - (A.W + T.W) * .4), ti = b.t + .22, s = Math.sign(dx || 1);
    ov(A, b.t, .55, (S, k) => { const m = k < .4 ? easeOut(k / .4) : 1 - ease((k - .4) / .6); S.x += dx / L * reach * m; S.z += dz / L * reach * m; S.aR = .55 * m; S.rx = .2 * m; S.mood = 'angry'; });
    FX.flash(sc, ti, T, b.color, 1.1 * size(T)); FX.sparks(sc, ti, T, b.color); sc.shakes.push([ti, .1]);
    ov(T, ti, .7, (S, k) => { S.mood = 'scared'; S.x += s * .35 * (1 - ease(k)); S.rz += -s * .3 * Math.sin(Math.PI * k); });
  },
  beam(sc, A, b, T) {
    if (!T) return V.glow(sc, A, b);
    FX.beam(sc, b.t, 1.0, A, T, b.color); ov(A, b.t, 1.1, (S, k, lt) => { S.aL = S.aR = .52 * ramp(lt, 1.1); });
    ov(T, b.t + .15, .95, (S, k, lt) => { S.mood = 'scared'; S.x += Math.sin(lt * 50) * .04; }); FX.flash(sc, b.t + .15, T, b.color, 1.0 * size(T)); sc.shakes.push([b.t + .15, .06]);
  },
  throw(sc, A, b, T) {
    ov(A, b.t, .5, (S, k) => { S.aR = Math.sin(Math.PI * k) * .9; });
    if (T) { FX.shot(sc, b.t + .2, .5, A, T, b.color); FX.flash(sc, b.t + .7, T, b.color, .9 * size(T)); ov(T, b.t + .7, .4, (S, k, lt) => { S.x += Math.sin(lt * 50) * .04 * (1 - k); }); }
  },
  // who holds the thing named in "to" (the other way round is understood too)
  hold(sc, A, b, T) {
    if (!T) return;
    if (A.rig.kind === 'prop' && T.rig.kind !== 'prop') [A, T] = [T, A];
    const o = { t0: b.t, t1: 1e9, f: (S) => { S.aR = Math.max(S.aR, .46); } }; A.ov.push(o);
    T.hold.push({ t0: b.t, t1: 1e9, by: A, o }); key(T.tr.s, b.t, .2, Math.min(T.sNow, .62 * A.base), ease);
  },
  // the thing named in "to" goes on who's head and stays there: a helmet or a skull over it, a crown or a star on top
  wear(sc, A, b, T) {
    if (!T) return;
    if (A.rig.kind === 'prop' && T.rig.kind !== 'prop') [A, T] = [T, A];
    if (A.rig.crown) T.hold.push({ t0: b.t, t1: 1e9, by: A, o: {}, worn: 1 });
  },
  drop(sc, A, b) {
    for (const P of sc.order) for (const h of P.hold) if (h.t1 > b.t && (h.by === A || P === A)) {
      h.t1 = h.o.t1 = b.t; const x = at(h.by.tr.x, b.t);
      key(P.tr.x, b.t, 0, x + (x >= 0 ? -.6 : .6), step); key(P.tr.z, b.t, 0, at(h.by.tr.z, b.t) + .2, step); key(P.tr.s, b.t, .2, P.sNow, ease); key(P.tr.hov, b.t, 0, .6, step); key(P.tr.hov, b.t, .4, P.hover, easeIn);
    }
  },
  point(sc, A, b) { ov(A, b.t, 1.4, (S, k, lt) => { S.aR = .52 * ramp(lt, 1.4); }); },
  wave(sc, A, b) { ov(A, b.t, 1.4, (S, k, lt) => { const w = ramp(lt, 1.4); S.mood = 'happy'; S.aR = .95 * w; S.wave = w; }); },
  talk(sc, A, b) { ov(A, b.t, 1.6, (S, k, lt) => { S.hx = Math.sin(lt * 9) * .07; S.aR = .3 * ramp(lt, 1.6); }); FX.tag(sc, b.t, 1.6, A, b.text || '...'); },
  think(sc, A, b) { FX.tag(sc, b.t, 1.8, A, '?'); ov(A, b.t, 1.8, (S, k, lt) => { const w = ramp(lt, 1.8, .25); S.hx = -.15 * w; S.hy = .25 * w; }); },
  surprise(sc, A, b) { FX.tag(sc, b.t, 1.2, A, '!', '#ff5a3c'); ov(A, b.t, 1.2, (S) => { S.mood = 'scared'; }); ov(A, b.t, .4, (S, k) => { const m = Math.sin(Math.PI * k); S.y += m * .25; S.aL = S.aR = .4 * m; }); },
  laugh(sc, A, b) { ov(A, b.t, 1.4, (S, k, lt) => { S.mood = 'happy'; S.y += Math.abs(Math.sin(lt * 13)) * .05; S.hx = -.2 * ramp(lt, 1.4); }); },
  sad(sc, A, b) { ov(A, b.t, 1.8, (S, k, lt) => { S.mood = 'sad'; S.hx = .45 * ramp(lt, 1.8, .3); }); },
  sleep(sc, A, b) { V.down(sc, A, b); FX.tag(sc, b.t + .5, 2.2, A, 'ZZZ', '#9adcf8'); },
  dance(sc, A, b) {
    ov(A, b.t, 2.2, (S, k, lt) => { const w = ramp(lt, 2.2); S.mood = 'happy'; S.y += Math.abs(Math.sin(lt * 7)) * .12 * w; S.ry += Math.sin(lt * 3.5) * .5 * w; S.aL = (.5 + .4 * Math.sin(lt * 7)) * w; S.aR = (.5 - .4 * Math.sin(lt * 7)) * w; });
  },
  explode(sc, A, b) {
    const c = b.color || '#ffb02a'; FX.flash(sc, b.t, A, c, 2.4 * size(A)); FX.sparks(sc, b.t, A, c, 14); sc.shakes.push([b.t, .22]);
    key(A.tr.s, b.t, .15, .001, easeIn); key(A.tr.vis, b.t + .15, 0, 0, step); key(A.tr.s, b.t + .17, 0, A.sNow, step);
  },
  label(sc, A, b) { if (b.text) FX.tag(sc, b.t, 2.4, A, b.text, b.color || '#fff21a', 1); },
  count(sc, A, b) {
    const n = parseFloat(String(b.text || '').replace(/,/g, '').replace(/[^0-9.]+/g, ' '));
    if (!isFinite(n)) return V.label(sc, A, b);
    FX.counter(sc, b.t, 2.6, A, n, String(b.text), b.color || '#fff21a');
  },
};

// sc: { S, K, actors: {id: A}, order: [A], beats (sorted by t), fx: [], shakes: [], moments: [] }
export function compile(sc) {
  const first = {};
  for (const b of sc.beats) { if (!(b.who in first)) first[b.who] = b.do; if (b.do === 'swap' && b.to && !(b.to in first)) first[b.to] = 'appear'; }
  for (const A of sc.order) if (['enter', 'appear', 'fall'].includes(first[A.id])) A.tr.vis.v0 = 0;
  for (const b of sc.beats) { const A = sc.actors[b.who], T = sc.actors[b.to]; if (A && V[b.do]) V[b.do](sc, A, b, T && T !== A ? T : null); }
  sc.order.sort((p, q) => p.hold.length - q.hold.length);         // what is held is placed after who holds it
}

// the state of an actor at lt seconds into its scene (t = the reel's clock, for what never stops moving), put on its rig
export function evalActor(A, lt, t) {
  const tr = A.tr, S = A.cur, hov = at(tr.hov, lt);
  S.vis = at(tr.vis, lt) > .5; S.x = at(tr.x, lt); S.z = at(tr.z, lt); S.ry = at(tr.ry, lt); S.s = at(tr.s, lt); S.sy = at(tr.sy, lt); S.sw = at(tr.sw, lt); S.rz = at(tr.rz, lt);
  S.y = hov + (hov > .02 ? Math.sin(t * 2.1 + A.n) * .06 : 0); S.rx = 0; S.walk = 0; S.ph = 0; S.aL = 0; S.aR = 0; S.wave = 0; S.hx = 0; S.hy = 0; S.mood = ''; S.flap = hov > .3 ? .6 : 0;
  for (const o of A.ov) if (lt >= o.t0 && lt < o.t1) o.f(S, (lt - o.t0) / (o.t1 - o.t0), lt - o.t0);
  const h = A.hold.find(h => lt >= h.t0 && lt < h.t1), rig = A.rig;
  if (h && h.worn) {                                              // on a head: as wide as the head, whatever size its wearer is now
    const B = h.by.cur, cr = h.by.rig.crown, over = OVER.has(A.shape) && !cr.whole, c = Math.cos(B.ry), s = Math.sin(B.ry);
    S.s = 2 * cr.r * B.s * (over ? 1.32 : 1.05) / rig.w;
    S.x = B.x + (cr.p.x * c + cr.p.z * s) * B.s; S.z = B.z + (-cr.p.x * s + cr.p.z * c) * B.s;
    S.y = B.y + (over ? cr.p.y : cr.top) * B.s * B.sy - rig.h * S.s * (over ? .5 : .1); S.ry = B.ry; S.vis = S.vis && B.vis;
  } else if (h) {
    const B = h.by.cur, hd = h.by.rig.hand, c = Math.cos(B.ry), s = Math.sin(B.ry);
    S.x = B.x + (hd.x * c + hd.z * s) * B.s; S.z = B.z + (-hd.x * s + hd.z * c) * B.s; S.y = B.y + hd.y * B.s * B.sy - rig.h * S.s * .35; S.ry = B.ry; S.vis = S.vis && B.vis;
  }
  if (rig.hop) S.y += Math.abs(Math.sin(S.ph)) * .1 * S.walk * S.s;
  S.y += Math.abs(Math.sin(S.rz)) * rig.w * S.s * .28;
  rig.g.visible = S.vis && S.s > .01;
  rig.g.position.set(S.x, S.y, S.z); rig.g.scale.setScalar(Math.max(S.s, .001));
  rig.g.rotation.set(0, S.ry + (h ? 0 : rig.spin ? t * .9 : rig.face ? Math.sin(t * 1.3 + A.n) * .16 : 0), 0);
  rig.body.rotation.set(S.rx, 0, S.rz);
  const pulse = rig.pulse ? 1 + Math.sin(t * 4) * .04 : rig.flicker ? 1 + Math.sin(t * 17) * .06 : 1;
  rig.body.scale.set(S.sw * pulse, S.sy * (rig.flicker ? 1 + Math.sin(t * 23 + 1) * .1 : pulse), S.sw * pulse);
  rig.pose(S, t);
  A.shadow.visible = rig.g.visible && rig.float !== 2;
  if (A.shadow.visible) { const r = rig.w * S.s * S.sw * clamp(1 - S.y / 5, .3, 1) * 1.1; A.shadow.position.set(S.x, .03, S.z); A.shadow.scale.set(r, r * .8, 1); }
}
