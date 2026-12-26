// ---------- a low-poly creature from a short recipe ----------
// recipe: { body: ball biped quad snake bird fish blob ghost robot bug, color, belly, eyeColor (hex strings),
//   ears: none pointed round long horns antenna, tail: none short long bolt flame fluffy, wings: none small bat feather insect,
//   arms: none stub long claws, eyes: dot round big slant glow closed one none, mouth: none line smile frown open grin fangs beak,
//   brow: angry sad, pattern: stripes spots, spikes: true }
import { THREE, lam, basic, box, plane, cone, cyl, ball, group, hex } from './ps1.js';
import { INK, BONE, shade, eyesTex, mouthTex, faceM, pattTex } from './people.js';

const EYE_C = { slant: 0xff2a2a, glow: 0x7af0ff, big: 0x4a3020, one: 0xd03030 };
const ARMS = { ball: 'stub', biped: 'stub', robot: 'long', ghost: 'stub' };
const FEEL = { scared: ['round', 'open', 'sad'], sad: ['', 'frown', 'sad'], sleep: ['closed', '', ''] };   // [eyes, mouth, brow] a feeling puts on a face; '' = its own
const HEAD_R = { biped: .36, quad: .3, snake: .3, bird: .25, robot: .25, bug: .24 };   // half the width of a head that is a part of its own
const SIGN = [1, -1, -1, 1];                    // which way a leg swings: two legs alternate, four legs move in diagonal pairs

export function makeCreature(o = {}) {
  const c = hex(o.color, 0x7a54c0), c2 = hex(o.belly, shade(c, 1.4)), kind = o.body || 'biped';
  const M = lam(o.pattern === 'stripes' || o.pattern === 'spots' ? { map: pattTex(o.pattern, c) } : { color: c }), M2 = lam({ color: c2 }), dark = lam({ color: shade(c, .55) });
  const g = group(null), body = group(g), legs = [], arms = [], wings = [], ears = [];
  let head = body, tail = null, A, float = 0, hop = 1, eyesM = null, mouthM = null, shown = '';
  // A: where things go. face / top are measured in the head, back / side / tail in the body; fs = size of the face
  if (kind === 'ball') {
    ball(body, .62, M, 0, .68, 0, 1, .95, .9);
    for (const s of [-1, 1]) legs.push(box(body, .28, .18, .36, M, s * .28, .09, .1));
    A = { face: [0, .8, .575], fs: 1, top: [0, 1.2, 0], ex: .38, back: [0, .85, -.5], side: [.58, .7, .08], h: 1.34, w: 1.3 };
  } else if (kind === 'quad') {
    ball(body, .42, M, 0, .66, -.1, .9, .82, 1.5); ball(body, .3, M2, 0, .56, -.08, .8, .6, 1.3);
    for (const [sx, sz] of [[-1, 1], [1, 1], [-1, -1], [1, -1]]) { const l = group(body, sx * .22, .5, -.1 + sz * .42); box(l, .15, .5, .15, M, 0, -.25, 0); legs.push(l); }
    head = group(body, 0, 1.0, .56); ball(head, .3, M, 0, 0, 0, 1, .95, 1.05); box(head, .24, .16, .2, M2, 0, -.1, .27);
    A = { face: [0, .06, .305], fs: .56, mouth: [0, -.1, .375], top: [0, .25, -.04], ex: .19, back: [0, 1.0, -.25], tail: [0, .74, -.72], side: [.38, .7, 0], h: 1.34, w: .9, d: 1.9 };
  } else if (kind === 'snake') {
    let hx = 0, hy = 0, hz = 0;
    for (let i = 0; i < 9; i++) { const u = i / 8; hx = Math.sin(u * 5) * .26 * (1 - u * .4); hy = .2 + u * u * 1.45; hz = -.95 + u * 1.05; ball(body, .2 + .1 * Math.sin(Math.PI * Math.min(1, u * 1.25)), i % 2 ? M2 : M, hx, hy, hz, 1, 1, 1.25, 0); }
    head = group(body, hx, hy + .12, hz + .14); ball(head, .3, M, 0, 0, 0, 1, .82, 1.2);
    A = { face: [0, .04, .35], fs: .56, top: [0, .22, -.02], ex: .18, back: [0, 1.0, -.3], tail: [0, .2, -1.0], side: [.3, 1.1, .1], h: 2.05, w: 1.0, d: 1.9 }; hop = 0;
  } else if (kind === 'bird') {
    ball(body, .36, M, 0, .72, 0, .9, 1, 1.15); ball(body, .26, M2, 0, .66, .14, .8, .9, .8); box(body, .3, .05, .4, dark, 0, .64, -.48, .45);
    head = group(body, 0, 1.12, .2); ball(head, .25, M, 0, 0, 0);
    for (const s of [-1, 1]) { const l = group(body, s * .12, .42, 0); cyl(l, .03, .03, .42, 4, lam({ color: 0xf2a23a }), 0, -.21, 0); box(l, .1, .03, .16, lam({ color: 0xf2a23a }), 0, -.41, .04); legs.push(l); }
    A = { face: [0, .04, .245], fs: .5, top: [0, .22, 0], ex: .13, back: [0, .82, -.2], side: [.32, .8, 0], h: 1.4, w: .8 };
  } else if (kind === 'fish') {
    ball(body, .45, M, 0, .5, 0, .6, .85, 1.35); ball(body, .34, M2, 0, .4, .05, .5, .6, 1.2);
    const fin = cone(body, .3, .5, 3, dark, 0, .5, -.82, -Math.PI / 2); fin.scale.x = .15; const top = cone(body, .18, .34, 3, dark, 0, .96, -.1); top.scale.x = .15;
    for (const s of [-1, 1]) wings.push(group(body, s * .22, .42, .15)), box(wings[wings.length - 1], .26, .04, .2, dark, s * .13, 0, 0);
    A = { face: [0, .56, .6], fs: .56, top: [0, .9, .2], ex: .14, back: [0, .9, -.3], side: [.26, .45, .1], h: 1.0, w: .7, d: 1.7 }; float = 1; hop = 0;
  } else if (kind === 'blob') {
    ball(body, .6, M, 0, .32, 0, 1.15, .9, 1.05);
    A = { face: [0, .5, .6], fs: .9, top: [0, .84, 0], ex: .3, back: [0, .55, -.5], side: [.62, .4, .1], h: .9, w: 1.4 };
  } else if (kind === 'ghost') {
    ball(body, .5, M, 0, .78, 0, 1, 1.15, .9);
    for (let i = 0; i < 5; i++) cone(body, .16, .34, 4, M, Math.cos(i * 1.257) * .3, .26, Math.sin(i * 1.257) * .26, Math.PI);
    A = { face: [0, .9, .44], fs: .8, top: [0, 1.34, 0], ex: .28, back: [0, .85, -.42], side: [.48, .78, .05], h: 1.4, w: 1.05 }; float = 1; hop = 0;
  } else if (kind === 'robot') {
    box(body, .62, .6, .42, M, 0, .8, 0); box(body, .32, .24, .04, M2, 0, .82, .22);
    for (const s of [-1, 1]) { const l = group(body, s * .17, .5, 0); box(l, .18, .5, .2, dark, 0, -.25, 0); box(l, .22, .08, .3, dark, 0, -.46, .04); legs.push(l); }
    head = group(body, 0, 1.32, 0); box(head, .46, .36, .4, M);
    A = { face: [0, .01, .205], fs: .7, top: [0, .2, 0], ex: .17, back: [0, .85, -.24], side: [.39, 1.02, 0], h: 1.58, w: .98 }; hop = 0;
  } else if (kind === 'bug') {
    ball(body, .4, M, 0, .44, -.15, 1.05, .7, 1.3); head = group(body, 0, .52, .45); ball(head, .24, M, 0, 0, 0);
    for (const s of [-1, 1]) for (let k = 0; k < 3; k++) { const l = group(body, s * .3, .4, -.42 + k * .28); box(l, .5, .05, .05, dark, s * .24, -.12, 0, 0, 0, -s * .55); legs.push(l); }
    A = { face: [0, .03, .235], fs: .46, top: [0, .2, 0], ex: .12, back: [0, .72, -.2], side: [.4, .45, .2], h: .86, w: 1.3, d: 1.4 }; hop = 0;
  } else {
    ball(body, .4, M, 0, .56, 0, 1, 1.12, .9); ball(body, .3, M2, 0, .52, .14, .9, 1, .75);
    for (const s of [-1, 1]) legs.push(box(body, .2, .2, .32, M, s * .2, .1, .06));
    head = group(body, 0, 1.16, .02); ball(head, .36, M, 0, 0, 0, 1, .95, .95);
    A = { face: [0, .02, .348], fs: .66, top: [0, .3, 0], ex: .22, back: [0, .72, -.36], side: [.38, .72, .02], h: 1.56, w: .96 };
  }
  const k = Math.max(.8, A.fs / .66), [fx, fy, fz] = A.face, [tx, ty, tz] = A.top;
  let top = 0;
  // ears and horns
  for (const s of [-1, 1]) {
    if (o.ears === 'pointed') { ears.push(cone(head, .13 * k, .42 * k, 4, M, s * A.ex, ty + .08 * k, tz, 0, 0, -s * .35)); top = .3 * k; }
    else if (o.ears === 'round') { ears.push(ball(head, .15 * k, M, s * A.ex * 1.15, ty, tz, 1, 1, .5, 0)); top = .14 * k; }
    else if (o.ears === 'long') { ears.push(cone(head, .09 * k, .66 * k, 4, M, s * A.ex * .8, ty + .22 * k, tz, 0, 0, -s * .2)); cone(head, .05 * k, .2 * k, 4, lam({ color: INK }), s * (A.ex * .8 + .09 * k), ty + .46 * k, tz, 0, 0, -s * .2); top = .56 * k; }
    else if (o.ears === 'horns') { ears.push(cone(head, .07 * k, .36 * k, 5, lam({ color: BONE }), s * A.ex, ty + .08 * k, tz, 0, 0, -s * .5)); top = .26 * k; }
    else if (o.ears === 'antenna') { ears.push(cyl(head, .014, .014, .36 * k, 4, dark, s * A.ex * .6, ty + .14 * k, tz, 0, 0, -s * .25)); ball(head, .05 * k, basic({ color: c2 }), s * (A.ex * .6 + .05 * k), ty + .33 * k, tz, 1, 1, 1, 0); top = .36 * k; }
  }
  ears.forEach(e => { e.userData.rz = e.rotation.z; });
  // the face: beak or pixel mouth, then the eyes
  const eyes = o.eyes || 'round', [mx, my, mz] = A.mouth || [fx, fy - .2 * A.fs, fz];
  if (o.mouth === 'beak' || (kind === 'bird' && !o.mouth)) cone(head, .1 * k, .3 * k, 4, lam({ color: 0xf2a23a }), fx, fy - .08 * A.fs, fz + .1 * k, Math.PI / 2);
  else if (o.mouth && o.mouth !== 'none') mouthM = plane(head, .64 * A.fs, .24 * A.fs, faceM(mouthTex(o.mouth)), mx, my, mz + .004).material;
  const eyeC = o.eyeColor ? hex(o.eyeColor) : (EYE_C[eyes] || INK);
  if (eyes !== 'none') eyesM = plane(head, .86 * A.fs, .43 * A.fs, faceM(eyesTex(eyes, eyeC, o.brow || '')), fx, fy + .06 * A.fs, fz + .004).material;
  // arms
  const armKind = o.arms || ARMS[kind] || 'none';
  if (armKind !== 'none') for (const s of [-1, 1]) {
    const a = group(body, s * A.side[0], A.side[1], A.side[2]);
    if (armKind === 'stub') { const dn = kind === 'ball' || kind === 'ghost' ? 1.35 : 2.05; cone(a, .11 * k, .3 * k, 4, M, s * .1 * k * Math.sin(dn), .1 * k * Math.cos(dn), 0, 0, 0, -s * dn); }
    else { box(a, .14, .5, .15, M, s * .07, -.2, 0); ball(a, .1, armKind === 'claws' ? lam({ color: BONE }) : M2, s * .07, -.48, 0, 1, 1, 1, 0); if (armKind === 'claws') for (let i = -1; i < 2; i++) cone(a, .03, .16, 4, lam({ color: BONE }), s * .07 + i * .06, -.6, .04, Math.PI); }
    arms.push(a);
  }
  // wings, tail, spikes
  if (o.wings && o.wings !== 'none') for (const s of [-1, 1]) {
    const w = group(body, s * .12, A.back[1], A.back[2]);
    if (o.wings === 'bat') { const m = cone(w, .36, .8, 3, dark, s * .46, .1, 0, 0, 0, -s * 1.2); m.scale.z = .1; }
    else if (o.wings === 'small') box(w, .4, .24, .04, M2, s * .22, .05, 0);
    else if (o.wings === 'insect') box(w, .56, .22, .02, basic({ color: 0xd8f2ff, transparent: true, opacity: .6, depthWrite: false }), s * .3, .1, 0);
    else { box(w, .56, .22, .05, M, s * .3, .08, 0); box(w, .4, .16, .05, M2, s * .66, 0, 0); }
    wings.push(w);
  }
  if (o.tail && o.tail !== 'none') {
    tail = group(body, ...(A.tail || [0, A.back[1] * .55, A.back[2]]));
    if (o.tail === 'short') cone(tail, .1, .3, 4, M, 0, .05, -.12, -1.9);
    else if (o.tail === 'long') { box(tail, .09, .09, .4, M, 0, 0, -.2, .2); box(tail, .08, .08, .36, M, 0, .12, -.52, .5); box(tail, .07, .07, .3, M, 0, .32, -.76, .9); }
    else if (o.tail === 'bolt') { box(tail, .06, .34, .14, M, 0, .15, -.1, -.5); box(tail, .06, .3, .16, M, 0, .42, -.22, .6); box(tail, .06, .34, .3, M, 0, .7, -.3, -.3); }
    else if (o.tail === 'flame') { box(tail, .07, .07, .5, M, 0, .05, -.25, .3); cone(tail, .13, .32, 5, basic({ color: 0xff7a1a }), 0, .3, -.52); cone(tail, .07, .2, 5, basic({ color: 0xffe14d }), 0, .27, -.52); }
    else if (o.tail === 'fluffy') ball(tail, .2, M2, 0, .05, -.15, 1, 1, 1, 0);
  }
  if (o.spikes) for (let i = 0; i < 4; i++) cone(body, .1 * k, .28 * k, 4, dark, 0, A.h * .93 - i * .19 * k, A.back[2] * (.25 + i * .32), -.35 - i * .4);
  const rig = { kind: 'creature', g, body, h: A.h + top, w: A.w + (wings.length && kind !== 'fish' ? .5 : 0), d: A.d || A.w, hop, float, spin: 0, hand: new THREE.Vector3(A.side[0] + .3, A.side[1], .25) };
  // the head, for what is worn on it; a creature that is all head (ball, blob, ghost, fish) can only carry things on top
  rig.crown = head !== body ? { p: head.position.clone(), r: HEAD_R[kind] || .3, top: head.position.y + A.top[1] }
    : { p: new THREE.Vector3(A.top[0], A.top[1], A.top[2]), r: A.fs * .42, top: A.top[1], whole: true };
  rig.pose = (p, t) => {
    const a = Math.sin(p.ph) * .5 * p.walk, f = FEEL[p.mood] ? p.mood : '';
    if (f !== shown) {
      shown = f; const F = FEEL[f] || [eyes, o.mouth, o.brow || ''];
      if (eyesM) eyesM.map = eyesTex(F[0] || eyes, F[0] === 'round' && eyes !== 'round' ? INK : eyeC, F[2] == null ? o.brow || '' : F[2]);
      if (mouthM) mouthM.map = mouthTex(F[1] || o.mouth);
    }
    legs.forEach((l, i) => { l.rotation.x = SIGN[i % 4] * a; });
    arms.forEach((m, i) => { const s = i ? 1 : -1; m.rotation.z = s * ((i ? p.aR : p.aL) * 1.5 + Math.sin(t * 5 + i) * .1 + Math.sin(t * 13) * .3 * (i ? p.wave : 0)); });
    wings.forEach((w, i) => { const s = i ? 1 : -1, beat = .5 + .5 * Math.sin(t * (5 + 12 * p.flap)); if (kind === 'fish') w.rotation.z = s * (.2 + beat * .4); else w.rotation.z = s * (.2 + beat * (.25 + .7 * p.flap)); });
    if (tail) tail.rotation.y = Math.sin(t * 3.1) * .3;
    ears.forEach((e, i) => { e.rotation.z = e.userData.rz + Math.sin(t * 2.3 + i * 2) * .04; });
    if (head !== body) head.rotation.set(p.hx, p.hy, 0);
  };
  return rig;
}
