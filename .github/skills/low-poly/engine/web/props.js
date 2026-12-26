// ---------- props: things of the story, each a few boxes, cones and cylinders ----------
// makeProp({ shape, color, color2, text }) -> rig. A prop stands on the ground at y = 0 and fits a box about 1 unit
// wide. float: 1 = a pickup that hovers at chest height and turns slowly, 2 = hangs high in the sky. face: 1 = keeps
// its front to the viewer instead of turning.
import { THREE, T, lam, basic, box, plane, cone, cyl, ball, disc, group, signTex, hex } from './ps1.js';
import { INK, BONE, shade } from './people.js';

const glow = (c, o = .3) => basic({ color: c, transparent: true, opacity: o, depthWrite: false });
const mesh = (g, geo, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); g.add(o); return o; };
// a flat outline pushed out to a slab: ext(g, [[x, y], ...], depth, material)
const ext = (g, pts, d, m, x = 0, y = 0) => { const s = new THREE.Shape(pts.map(p => new THREE.Vector2(p[0], p[1]))); return mesh(g, new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false }), m, x, y, -d / 2); };
const STAR = Array.from({ length: 10 }, (_, i) => { const r = i % 2 ? .19 : .45, a = Math.PI / 2 + i * Math.PI / 5; return [Math.cos(a) * r, Math.sin(a) * r]; });
const HEART = [[0, -.42], [.34, -.1], [.44, .12], [.38, .32], [.22, .4], [.08, .34], [0, .22], [-.08, .34], [-.22, .4], [-.38, .32], [-.44, .12], [-.34, -.1]];
const BOLT = [[.14, .5], [-.24, -.02], [-.02, -.02], [-.16, -.5], [.26, .08], [.04, .08], [.22, .5]];
const wood = () => lam({ map: T.wood }), metal = (c = 0x8a94a4) => lam({ color: c }), dk = () => lam({ color: INK });

const SHAPES = {
  orb: (g, c) => { ball(g, .32, basic({ color: c }), 0, .42, 0); ball(g, .42, glow(c), 0, .42, 0); return { h: .84, w: .84, float: 1 }; },
  capsule: (g, c, c2) => {
    mesh(g, new THREE.SphereGeometry(.36, 10, 5, 0, Math.PI * 2, 0, Math.PI / 2), lam({ color: c }), 0, .38); mesh(g, new THREE.SphereGeometry(.36, 10, 5, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), lam({ color: c2 }), 0, .38);
    cyl(g, .37, .37, .05, 10, dk(), 0, .38, 0); cyl(g, .09, .09, .06, 8, lam({ color: 0xf4f4f4 }), 0, .38, .35, Math.PI / 2); return { h: .76, w: .76, float: 1 };
  },
  crystal: (g, c) => { const m = mesh(g, new THREE.OctahedronGeometry(.3), lam({ color: c, self: .7 }), 0, .5); m.scale.y = 1.6; ball(g, .5, glow(c, .18), 0, .5, 0); return { h: 1, w: .6, float: 1 }; },
  cube: (g, c) => { box(g, .56, .56, .56, lam({ color: c, self: .6 }), 0, .4, 0); box(g, .7, .7, .7, glow(c, .2), 0, .4, 0); return { h: .8, w: .7, float: 1 }; },
  crate: (g) => { box(g, .8, .8, .8, wood(), 0, .4, 0); for (const y of [.08, .72]) box(g, .84, .1, .84, lam({ color: 0x4a2e18 }), 0, y, 0); return { h: .8, w: .84 }; },
  chest: (g, c) => { box(g, .9, .46, .6, wood(), 0, .23, 0); box(g, .94, .22, .64, lam({ color: c }), 0, .56, 0); box(g, .14, .2, .04, lam({ color: 0xf2c84a }), 0, .44, .32); return { h: .68, w: .94 }; },
  sword: (g, c, c2) => { box(g, .11, .92, .03, lam({ color: c, self: .55 }), 0, .78, 0); box(g, .42, .07, .09, lam({ color: c2 }), 0, .3, 0); box(g, .07, .26, .07, dk(), 0, .14, 0); return { h: 1.25, w: .42, float: 1, face: 1 }; },
  shield: (g, c, c2) => { disc(g, .46, 14, lam({ color: c }), 0, .5, 0); disc(g, .33, 14, lam({ color: c2 }), 0, .5, .01); disc(g, .2, 14, lam({ color: c }), 0, .5, .02); ext(g, STAR.map(p => [p[0] * .36, p[1] * .36]), .02, basic({ color: 0xffffff }), 0, .5).position.z = .03; return { h: .96, w: .92, float: 1, face: 1 }; },
  hammer: (g, c, c2) => { cyl(g, .045, .045, .8, 6, lam({ color: c2 }), 0, .4, 0); box(g, .56, .32, .32, lam({ color: c }), 0, .9, 0); return { h: 1.06, w: .56, float: 1 }; },
  staff: (g, c, c2) => { cyl(g, .035, .035, 1.4, 5, lam({ color: c2 }), 0, .7, 0); ball(g, .13, basic({ color: c }), 0, 1.5, 0, 1, 1, 1, 0); ball(g, .2, glow(c), 0, 1.5, 0, 1, 1, 1, 0); return { h: 1.7, w: .4, float: 1 }; },
  gauntlet: (g, c, c2) => {
    const m = lam({ color: c }); box(g, .32, .4, .3, m, 0, .22, 0); box(g, .36, .3, .2, m, 0, .56, 0); for (let i = 0; i < 4; i++) box(g, .075, .22, .09, m, -.135 + i * .09, .82, 0); box(g, .09, .2, .09, m, .24, .52, 0, 0, 0, -.5);
    [0xb04adf, 0x3a8ee0, 0xe0503c, 0xf2c84a].forEach((k, i) => ball(g, .04, basic({ color: k }), -.135 + i * .09, .68, .11, 1, 1, 1, 0)); ball(g, .07, basic({ color: c2 }), 0, .54, .11, 1, 1, 1, 0); return { h: .95, w: .5, float: 1, face: 1 };
  },
  ring: (g, c, c2) => { mesh(g, new THREE.TorusGeometry(.26, .06, 5, 12), lam({ color: c, self: .5 }), 0, .4); ball(g, .09, basic({ color: c2 }), 0, .7, 0, 1, 1, 1, 0); return { h: .8, w: .64, float: 1 }; },
  watch: (g, c, c2) => {
    box(g, .34, .2, .56, dk(), 0, .4, 0); cyl(g, .27, .27, .12, 10, metal(c2), 0, .5, 0); cyl(g, .2, .2, .13, 10, basic({ color: c }), 0, .51, 0);
    for (const s of [-1, 1]) { const t = cone(g, .1, .16, 3, dk(), 0, .58, s * .08, s * Math.PI / 2); t.scale.y = 1; } g.rotation.x = .9; return { h: .9, w: .6, float: 1, face: 1 };
  },
  helmet: (g, c, c2) => { ball(g, .36, lam({ color: c }), 0, .42, 0, 1, 1, 1.05); box(g, .5, .13, .1, basic({ color: c2 }), 0, .44, .32); return { h: .8, w: .74, float: 1 }; },
  crown: (g, c) => { cyl(g, .3, .26, .22, 8, lam({ color: c, self: .4 }), 0, .3, 0); for (let i = 0; i < 8; i++) cone(g, .06, .2, 4, lam({ color: c, self: .4 }), Math.cos(i * .785) * .28, .5, Math.sin(i * .785) * .28); return { h: .62, w: .66, float: 1 }; },
  book: (g, c) => { box(g, .52, .68, .12, lam({ color: c }), 0, .45, 0); box(g, .46, .62, .1, lam({ color: 0xf4eedc }), .03, .45, .02); box(g, .3, .08, .02, basic({ color: 0xf2c84a }), 0, .6, .07); return { h: .82, w: .52, float: 1, face: 1 }; },
  screen: (g, c, c2, o) => {
    box(g, .5, .06, .3, dk(), 0, .03, 0); box(g, .08, .4, .08, dk(), 0, .25, 0); box(g, 1.16, .76, .08, dk(), 0, .82, 0);
    plane(g, 1.04, .64, basic({ map: o.text ? signTex(o.text, { bg: 0x0c2a34, fg: c, edge: 0x0c2a34 }) : T.screen }), 0, .82, .045); return { h: 1.2, w: 1.16, face: 1 };
  },
  phone: (g, c) => { box(g, .36, .64, .05, dk(), 0, .42, 0); plane(g, .3, .52, basic({ color: c }), 0, .44, .03); return { h: .76, w: .36, float: 1, face: 1 }; },
  card: (g, c, c2) => { box(g, .52, .72, .03, lam({ color: c2 }), 0, .46, 0); plane(g, .42, .3, basic({ color: c }), 0, .58, .02); for (const y of [.36, .28, .2]) plane(g, .4, .04, basic({ color: INK }), 0, y, .02); return { h: .84, w: .52, float: 1, face: 1 }; },
  sign: (g, c, c2, o) => { box(g, .1, 1.0, .1, wood(), 0, .5, 0); box(g, 1.5, .5, .06, wood(), 0, 1.2, 0); plane(g, 1.4, .44, basic({ map: signTex(o.text || '?', { bg: c2, fg: INK }) }), 0, 1.2, .035); return { h: 1.46, w: 1.5, face: 1 }; },
  text: (g, c, c2, o) => { plane(g, 1.6, .5, basic({ map: signTex(o.text || '?', { bg: INK, fg: c, edge: c }) }), 0, .45, 0); return { h: .7, w: 1.6, float: 1, face: 1 }; },
  rocket: (g, c, c2) => {
    cyl(g, .26, .3, 1.2, 8, lam({ color: c }), 0, .95, 0); cone(g, .26, .5, 8, lam({ color: c2 }), 0, 1.8, 0); for (let i = 0; i < 3; i++) box(g, .06, .44, .34, lam({ color: c2 }), Math.cos(i * 2.094) * .32, .5, Math.sin(i * 2.094) * .32, 0, -i * 2.094, 0);
    cone(g, .2, .5, 6, basic({ color: 0xff8a2a }), 0, .12, 0, Math.PI); disc(g, .09, 8, basic({ color: 0x9adcf8 }), 0, 1.2, .285); return { h: 2.05, w: .9 };
  },
  ufo: (g, c, c2) => { cyl(g, .5, .95, .22, 12, metal(c), 0, .3, 0); cyl(g, .95, .6, .14, 12, metal(shade(c, .7)), 0, .12, 0); ball(g, .4, glow(c2, .7), 0, .46, 0, 1, .8, 1); for (let i = 0; i < 8; i++) box(g, .1, .06, .1, basic({ color: 0xffe14d }), Math.cos(i * .785) * .8, .22, Math.sin(i * .785) * .8); return { h: .8, w: 1.9, float: 2 }; },
  car: (g, c) => { box(g, 1.5, .4, .72, lam({ color: c }), 0, .4, 0); box(g, .8, .34, .64, lam({ color: 0x9adcf8 }), -.05, .76, 0); for (const x of [-.48, .48]) for (const z of [-.38, .38]) cyl(g, .19, .19, .12, 8, dk(), x, .19, z, Math.PI / 2); for (const z of [-.2, .2]) box(g, .04, .1, .16, basic({ color: 0xfff2a0 }), .76, .42, z); return { h: .94, w: 1.5 }; },
  planet: (g, c, c2) => { ball(g, .6, lam({ color: c, self: .45 }), 0, .7, 0); const r = cyl(g, 1.0, 1.0, .03, 14, lam({ color: c2, self: .5 }), 0, .7, 0, .35, 0, .2); r.scale.z = 1; return { h: 1.4, w: 2, float: 2 }; },
  moon: (g) => { ball(g, .6, lam({ map: T.moon, self: .5 }), 0, .7, 0); return { h: 1.4, w: 1.2, float: 2 }; },
  sun: (g, c) => { ball(g, .5, basic({ color: c }), 0, .7, 0); for (let i = 0; i < 8; i++) cone(g, .1, .3, 4, basic({ color: c }), Math.cos(i * .785) * .72, .7 + Math.sin(i * .785) * .72, 0, 0, 0, i * .785 - Math.PI / 2); ball(g, .8, glow(c, .22), 0, .7, 0); return { h: 1.5, w: 1.5, float: 2, face: 1 }; },
  cloud: (g) => { const m = lam({ color: 0xffffff, self: .6 }); box(g, 1.5, .4, .7, m, 0, .3, 0); box(g, .9, .4, .6, m, .15, .6, 0); box(g, .6, .3, .5, m, -.5, .5, 0); return { h: .9, w: 1.5, float: 2 }; },
  star: (g, c) => { ext(g, STAR, .14, lam({ color: c, self: .7 }), 0, .5); return { h: 1, w: .9, float: 1 }; },
  heart: (g, c) => { ext(g, HEART, .16, lam({ color: c, self: .6 }), 0, .5); return { h: 1, w: .9, float: 1 }; },
  bolt: (g, c) => { ext(g, BOLT, .1, basic({ color: c }), 0, .55); return { h: 1.1, w: .6, float: 1, face: 1 }; },
  skull: (g) => { const m = lam({ color: BONE }); ball(g, .32, m, 0, .52, 0, 1, 1, 1.05); box(g, .3, .18, .26, m, 0, .24, .06); for (const s of [-1, 1]) plane(g, .12, .12, basic({ color: INK }), s * .12, .54, .325); plane(g, .05, .07, basic({ color: INK }), 0, .42, .33); for (let i = 0; i < 4; i++) plane(g, .04, .08, basic({ color: INK }), -.09 + i * .06, .24, .192); return { h: .86, w: .64, float: 1, face: 1 }; },
  bomb: (g, c) => { ball(g, .36, lam({ color: c }), 0, .4, 0); cyl(g, .08, .08, .1, 6, metal(), 0, .78, 0); cyl(g, .015, .015, .2, 4, lam({ color: 0xc8a070 }), .04, .9, 0, 0, 0, -.4); ball(g, .06, basic({ color: 0xffb02a }), .09, 1.0, 0, 1, 1, 1, 0); return { h: 1.05, w: .72, float: 1 }; },
  fire: (g, c) => {
    for (const r of [.5, -.5]) box(g, .9, .14, .14, lam({ map: T.bark }), 0, .07, 0, 0, r, 0);
    cone(g, .3, .95, 5, basic({ color: 0xe8421c }), 0, .6, -.06); cone(g, .2, .6, 5, basic({ color: 0xe8421c }), -.24, .42, 0, 0, 0, .25); cone(g, .2, .66, 5, basic({ color: 0xe8421c }), .24, .45, 0, 0, 0, -.25);
    cone(g, .2, .62, 5, basic({ color: c }), 0, .42, .12); cone(g, .1, .34, 5, basic({ color: 0xfff2a0 }), 0, .3, .24); return { h: 1.1, w: .9, flicker: 1 };
  },
  tree: (g, c) => { cyl(g, .16, .22, 1.1, 6, lam({ map: T.bark }), 0, .55, 0); cone(g, .8, 1.2, 6, lam({ map: T.leaves }), 0, 1.5, 0); cone(g, .58, 1.0, 6, lam({ map: T.leaves }), 0, 2.2, 0); return { h: 2.7, w: 1.6 }; },
  rock: (g, c) => { const r = ball(g, .5, lam({ map: T.rock }), 0, .32, 0, 1.2, .8, 1, 0); r.rotation.y = 1; return { h: .72, w: 1.2 }; },
  house: (g, c) => { box(g, 1.5, 1.0, 1.2, lam({ map: T.plaster }), 0, .5, 0); const r = cone(g, 1.2, .7, 4, lam({ color: c }), 0, 1.35, 0); r.rotation.y = Math.PI / 4; box(g, .34, .6, .04, wood(), -.3, .3, .61); plane(g, .36, .36, basic({ map: T.winLit }), .35, .55, .605); return { h: 1.7, w: 1.7 }; },
  tower: (g, c) => { cyl(g, .5, .62, 2.4, 8, lam({ map: T.rock, color: 0xc8c4d0 }), 0, 1.2, 0); cone(g, .68, .9, 8, lam({ color: c }), 0, 2.85, 0); for (const y of [1.0, 1.8]) plane(g, .22, .34, basic({ map: T.winLit }), 0, y, .57); return { h: 3.3, w: 1.36 }; },
  door: (g, c) => { box(g, 1.0, 1.9, .14, lam({ color: shade(c, .6) }), 0, .95, 0); box(g, .8, 1.7, .1, lam({ color: c }), 0, .87, .04); ball(g, .05, lam({ color: 0xf2c84a }), .28, .85, .12, 1, 1, 1, 0); return { h: 1.9, w: 1, face: 1 }; },
  portal: (g, c, c2) => { mesh(g, new THREE.TorusGeometry(.8, .1, 5, 14), basic({ color: c }), 0, 1.0); disc(g, .74, 14, glow(c2, .55), 0, 1.0, 0); disc(g, .4, 10, glow(0xffffff, .5), 0, 1.0, .01); return { h: 1.9, w: 1.8, face: 1, pulse: 1 }; },
  egg: (g, c, c2) => { ball(g, .3, lam({ color: c }), 0, .42, 0, 1, 1.35, 1); for (const [x, y] of [[-.12, .5], [.1, .3], [.02, .66]]) disc(g, .06, 6, lam({ color: c2 }), x, y, .31); return { h: .84, w: .6, float: 1 }; },
  potion: (g, c) => { cyl(g, .2, .26, .4, 8, basic({ color: c, transparent: true, opacity: .85 }), 0, .24, 0); cyl(g, .08, .08, .2, 6, lam({ color: 0xd8f2ff }), 0, .54, 0); cyl(g, .1, .1, .06, 6, lam({ color: 0x8a5a34 }), 0, .67, 0); return { h: .7, w: .52, float: 1 }; },
  coin: (g, c) => { cyl(g, .34, .34, .06, 12, lam({ color: c, self: .5 }), 0, .4, 0, Math.PI / 2); ext(g, STAR.map(p => [p[0] * .4, p[1] * .4]), .08, lam({ color: shade(c, .7) }), 0, .4); return { h: .8, w: .68, float: 1 }; },
  trophy: (g, c) => { const m = lam({ color: c, self: .45 }); cyl(g, .3, .14, .4, 8, m, 0, .66, 0); cyl(g, .05, .05, .22, 6, m, 0, .36, 0); box(g, .36, .14, .36, dk(), 0, .18, 0); for (const s of [-1, 1]) mesh(g, new THREE.TorusGeometry(.12, .03, 4, 8), m, s * .3, .68); return { h: .9, w: .84, float: 1 }; },
  key: (g, c) => { const m = lam({ color: c, self: .5 }); mesh(g, new THREE.TorusGeometry(.16, .05, 4, 10), m, 0, .72); box(g, .07, .5, .06, m, 0, .34, 0); box(g, .16, .06, .06, m, .1, .16, 0); box(g, .12, .06, .06, m, .08, .28, 0); return { h: .94, w: .44, float: 1, face: 1 }; },
  clock: (g, c) => { cyl(g, .42, .42, .1, 12, lam({ color: c }), 0, .46, 0, Math.PI / 2); disc(g, .34, 12, basic({ color: 0xf4f0e4 }), 0, .46, .055); box(g, .04, .26, .02, dk(), 0, .57, .07); box(g, .2, .04, .02, dk(), .09, .46, .07); return { h: .9, w: .84, float: 1, face: 1 }; },
  bone: (g) => { const m = lam({ color: BONE }); box(g, .7, .12, .12, m, 0, .4, 0); for (const s of [-1, 1]) for (const y of [.33, .47]) ball(g, .09, m, s * .36, y, 0, 1, 1, 1, 0); return { h: .5, w: .9, float: 1 }; },
  cage: (g) => { const m = metal(0x5a6474); cyl(g, .6, .6, .08, 10, m, 0, .04, 0); cyl(g, .6, .6, .08, 10, m, 0, 1.5, 0); for (let i = 0; i < 10; i++) cyl(g, .025, .025, 1.46, 4, m, Math.cos(i * .628) * .55, .77, Math.sin(i * .628) * .55); return { h: 1.55, w: 1.2 }; },
  table: (g) => { box(g, 1.3, .08, .8, wood(), 0, .72, 0); for (const x of [-.56, .56]) for (const z of [-.32, .32]) box(g, .08, .7, .08, wood(), x, .35, z); return { h: .76, w: 1.3 }; },
  bed: (g, c) => { box(g, 1.0, .3, 1.9, wood(), 0, .2, 0); box(g, .96, .14, 1.4, lam({ color: c }), 0, .42, .22); box(g, .7, .12, .36, lam({ color: 0xf4f4f4 }), 0, .43, -.72); box(g, 1.0, .7, .08, wood(), 0, .5, -.94); return { h: .86, w: 1 }; },
  throne: (g, c) => { const m = lam({ color: c, self: .35 }); box(g, .8, .5, .7, m, 0, .25, 0); box(g, .8, 1.3, .14, m, 0, 1.0, -.28); for (const s of [-1, 1]) box(g, .12, .3, .6, m, s * .34, .64, .02); box(g, .56, .08, .5, lam({ color: 0xb8303a }), 0, .54, .06); return { h: 1.65, w: .8 }; },
  mountain: (g, c) => { cone(g, 2.0, 2.8, 6, lam({ map: T.rock }), 0, 1.4, 0); cone(g, .72, 1.0, 6, lam({ color: 0xf4f8fc }), 0, 2.32, 0); return { h: 2.8, w: 4 }; },
  pyramid: (g, c) => { const p = cone(g, 1.3, 1.5, 4, lam({ map: T.sand, color: 0xf0d090 }), 0, .75, 0); p.rotation.y = Math.PI / 4; return { h: 1.5, w: 1.9 }; },
  flag: (g, c) => { cyl(g, .03, .03, 1.9, 5, metal(), 0, .95, 0); box(g, .8, .5, .03, lam({ color: c, self: .4 }), .42, 1.6, 0); return { h: 1.9, w: 1.0, face: 1 }; },
  mirror: (g, c) => { box(g, .8, 1.5, .08, lam({ color: c }), 0, .85, 0); plane(g, .64, 1.3, basic({ color: 0xcfeeff }), 0, .87, .045); plane(g, .1, .9, basic({ color: 0xffffff }), -.14, .95, .05, 0, 0, .3); return { h: 1.6, w: .8, face: 1 }; },
  machine: (g, c) => { box(g, 1.1, 1.3, .7, lam({ map: T.metal }), 0, .65, 0); disc(g, .26, 10, basic({ color: c }), 0, .85, .36); ball(g, .34, glow(c), 0, .85, .36, 1, 1, .3); for (let i = 0; i < 4; i++) box(g, .1, .06, .04, basic({ color: [0xff5a5a, 0x5af0d0, 0xffd46a, 0x5af0d0][i] }), -.3 + i * .2, .3, .36); cyl(g, .06, .06, .5, 6, metal(), .4, 1.5, 0); return { h: 1.75, w: 1.1, face: 1, pulse: 1 }; },
  statue: (g, c) => { const m = lam({ color: c }); box(g, .8, .3, .8, m, 0, .15, 0); box(g, .36, .7, .26, m, 0, .65, 0); box(g, .3, .3, .28, m, 0, 1.15, 0); for (const s of [-1, 1]) box(g, .1, .5, .12, m, s * .24, .72, 0); return { h: 1.3, w: .8 }; },
  drop: (g, c) => { ball(g, .26, basic({ color: c }), 0, .32, 0, 1, 1, 1, 1); cone(g, .22, .42, 8, basic({ color: c }), 0, .68, 0); return { h: .9, w: .52, float: 1 }; },
  mushroom: (g, c) => { cyl(g, .12, .16, .4, 6, lam({ color: BONE }), 0, .2, 0); mesh(g, new THREE.SphereGeometry(.38, 8, 4, 0, Math.PI * 2, 0, Math.PI / 2), lam({ color: c }), 0, .38); for (const [x, z] of [[.16, .2], [-.2, .1], [0, -.24]]) ball(g, .07, lam({ color: 0xffffff }), x, .64, z, 1, .5, 1, 0); return { h: .78, w: .76, float: 1 }; },
  apple: (g, c) => { ball(g, .3, lam({ color: c }), 0, .36, 0, 1, .92, 1); cyl(g, .02, .02, .14, 4, lam({ color: 0x6b4427 }), 0, .68, 0); box(g, .16, .02, .08, lam({ color: 0x3f9a4a }), .08, .7, 0, 0, 0, .4); return { h: .76, w: .6, float: 1 }; },
  bowl: (g, c, c2) => { cyl(g, .4, .2, .28, 10, lam({ color: c }), 0, .3, 0); disc(g, .37, 10, lam({ color: c2 }), 0, .445, 0, -Math.PI / 2); for (const s of [-1, 1]) cyl(g, .012, .012, .7, 4, wood(), s * .04 + .2, .6, 0, 0, 0, -.5); return { h: .8, w: .8, float: 1 }; },
  eye: (g, c) => { ball(g, .34, lam({ color: 0xf8f8f8, self: .5 }), 0, .42, 0); disc(g, .17, 10, basic({ color: c }), 0, .42, .335); disc(g, .08, 8, basic({ color: INK }), 0, .42, .34); return { h: .84, w: .68, float: 1, face: 1 }; },
};
export const SHAPE_NAMES = Object.keys(SHAPES);

export function makeProp(o = {}) {
  const g = group(null), body = group(g), c = hex(o.color, 0xf2c84a), c2 = hex(o.color2, 0xf4f4f4);
  const d = (SHAPES[o.shape] || SHAPES.cube)(group(body), c, c2, o);
  return { kind: 'prop', g, body, h: d.h, w: d.w, hop: 0, float: d.float || 0, spin: d.float === 1 && !d.face ? 1 : 0, face: d.face || 0, pulse: d.pulse || 0, flicker: d.flicker || 0,
    hand: new THREE.Vector3(0, d.h, 0), pose: () => {} };
}
