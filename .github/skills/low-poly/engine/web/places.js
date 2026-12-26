// ---------- places: where a scene of the reel is played ----------
// buildPlace(scene, name, light) lays the ground, the backdrop, the set pieces, the lights and the fog, and returns
// { tick(t) } for what moves in it (clouds, water, screens). The cast stands around (0, 0, 0), the camera looks from +z.
// name: street room lab forest field desert snow beach city space arena cave void      light: day dusk night
import { THREE, T, lam, basic, box, plane, cone, cyl, ball, disc, group, skyTex, uvs, rnd, reseed, FLAT } from './ps1.js';

export const PLACES = ['street', 'room', 'lab', 'forest', 'field', 'desert', 'snow', 'beach', 'city', 'space', 'arena', 'cave', 'void'];
const LIGHTS = {
  day: { sky: [0x4aa8ee, 0xd4f0fc], fog: 0xcdeaf8, hemi: [0xffffff, 0x8a9a70, 2.3], sun: [0xfff2d0, 1.7, [4, 8, 6]] },
  dusk: { sky: [0x4f4490, 0xf6a868], fog: 0xd89a80, hemi: [0xffc8a0, 0x4a3a50, 1.8], sun: [0xff9a5a, 1.4, [-6, 3, 5]] },
  night: { sky: [0x0a0e2c, 0x2c2c64], fog: 0x1b1a3c, hemi: [0x7a80d0, 0x241c38, 1.7], sun: [0x9aa6ff, 1.0, [-4, 8, 5]] },
};

// the open sky behind an outdoor place: gradient, sun or moon, stars at night, drifting clouds by day
function sky(S, light, ticks) {
  const L = LIGHTS[light];
  S.background = new THREE.Color(L.sky[1]); S.fog = new THREE.Fog(L.fog, 14, 46);
  plane(S, 90, 44, basic({ map: skyTex(L.sky[0], L.sky[1]), fog: false }), 0, 14, -30);
  S.add(new THREE.HemisphereLight(L.hemi[0], L.hemi[1], L.hemi[2]));
  const sun = new THREE.DirectionalLight(L.sun[0], L.sun[1]); sun.position.set(...L.sun[2]); S.add(sun);
  if (light === 'night') {
    disc(S, 1.5, 12, basic({ color: 0xfff3c4, fog: false }), -6.5, 13.5, -29);
    const sm = basic({ color: 0xffffff, fog: false }); for (let i = 0; i < 70; i++) plane(S, 0.14, 0.14, sm, -30 + rnd() * 60, 5 + rnd() * 24, -29.5);
  } else {
    disc(S, light === 'dusk' ? 2.2 : 1.6, 12, basic({ color: light === 'dusk' ? 0xffd08a : 0xfff6c4, fog: false }), light === 'dusk' ? -7 : 8, light === 'dusk' ? 5.5 : 15, -29);
    const cm = basic({ color: light === 'dusk' ? 0xffd9c0 : 0xffffff, fog: false }), clouds = [];
    for (let i = 0; i < 6; i++) { const c = group(S, -26 + i * 10 + rnd() * 4, 9 + rnd() * 9, -27 + rnd() * 3); box(c, 4.2, 1.1, 1, cm); box(c, 2.4, 1.0, 1, cm, 0.6, 0.9, 0); box(c, 1.8, 0.8, 1, cm, -1.4, 0.6, 0); clouds.push(c); }
    ticks.push((t) => clouds.forEach((c, i) => { c.position.x = ((-26 + i * 10 + t * 0.25 + 40) % 60) - 30; }));
  }
  return L;
}
const ground = (S, map, size = 70, rep = 34, y = 0) => plane(S, size, size, lam({ map }), 0, y, 0, FLAT, 0, 0, rep, rep);
function tree(S, x, z, h = 3.2) { cyl(S, .16, .22, h * .5, 6, lam({ map: T.bark }), x, h * .25, z); cone(S, h * .36, h * .55, 6, lam({ map: T.leaves }), x, h * .62, z); cone(S, h * .27, h * .45, 6, lam({ map: T.leaves }), x, h * .9, z); }
function pine(S, x, z, h = 3.4, snowy = false) { cyl(S, .14, .18, h * .3, 6, lam({ map: T.bark }), x, h * .15, z); for (let i = 0; i < 3; i++) cone(S, h * (.34 - i * .08), h * .36, 6, lam(snowy && i === 2 ? { color: 0xf4f8fc } : { map: T.pine }), x, h * (.42 + i * .22), z); }
function rock(S, x, z, s = 1, m = null) { const r = ball(S, .5 * s, m || lam({ map: T.rock }), x, .3 * s, z, 1.2, .8, 1, 0); r.rotation.y = x * 3; return r; }
const lampLight = (S, x, y, z, col = 0xffc878, power = 26, reach = 11) => { const l = new THREE.PointLight(col, power, reach, 1.5); l.position.set(x, y, z); S.add(l); return l; };

const BUILD = {
  street(S, light, ticks) {
    sky(S, light, ticks);
    plane(S, 70, 44, lam({ map: T.asphalt }), 0, 0, 20, FLAT, 0, 0, 35, 22);
    plane(S, 70, 2.9, lam({ map: T.pave }), 0, 0.006, -1.1, FLAT, 0, 0, 52, 2);
    plane(S, 70, 0.14, basic({ color: 0xb4b0cc }), 0, 0.009, 0.4, FLAT);
    plane(S, 70, 4.3, lam({ map: T.brick }), 0, 2.15, -2.55, 0, 0, 0, 35, 2.15);
    box(S, 70, 0.3, 0.3, lam({ color: 0x3a2f48 }), 0, 4.4, -2.5);
    const lit = basic({ map: T.winLit }), dark = light === 'night' ? basic({ map: T.winDark }) : lam({ map: T.winDark });
    for (let x = -16, i = 0; x < 17; x += 2.9, i++) plane(S, 1.0, 1.25, light !== 'day' && (i * 7 + 3) % 5 < 2 ? lit : dark, x, 2.55, -2.53);
    for (const x of [-4.6, 4.6]) {
      const metal = lam({ color: 0x2c2a3c });
      cyl(S, .06, .08, 3.5, 6, metal, x, 1.75, -2.1); box(S, .07, .07, 1.05, metal, x, 3.5, -1.6); box(S, .34, .12, .46, metal, x, 3.44, -1.1);
      if (light !== 'day') { plane(S, .28, .4, basic({ color: 0xfff0b8 }), x, 3.375, -1.1, Math.PI / 2); lampLight(S, x, 3.1, -1.0); disc(S, 1.7, 10, basic({ color: 0xffdf8a, transparent: true, opacity: .14, depthWrite: false }), x, 0.02, -0.9, FLAT); }
    }
  },
  room(S, light, ticks) {
    S.background = new THREE.Color(0x2a2030);
    S.add(new THREE.HemisphereLight(0xfff0d8, 0x6a5038, light === 'night' ? 1.3 : 2.1)); lampLight(S, 0, 4.0, 1.5, 0xffe2b0, light === 'night' ? 34 : 18, 14);
    plane(S, 16, 32, lam({ map: T.wood }), 0, 0, 11, FLAT, 0, 0, 8, 16);
    plane(S, 16, 5.2, lam({ map: T.plaster }), 0, 2.6, -3.2, 0, 0, 0, 8, 2.6);
    for (const s of [-1, 1]) plane(S, 32, 5.2, lam({ map: T.plaster, color: 0xe6dccb }), s * 7, 2.6, 11, 0, -s * Math.PI / 2, 0, 16, 2.6);
    box(S, 16, .22, .12, lam({ color: 0xf4ead8 }), 0, .11, -3.14);
    const L = { day: [0x4aa8ee, 0xd4f0fc], dusk: [0x4f4490, 0xf6a868], night: [0x0a0e2c, 0x2c2c64] }[light];
    plane(S, 1.9, 1.7, basic({ map: skyTex(L[0], L[1]) }), 2.4, 2.75, -3.17); box(S, 2.1, .12, .14, lam({ color: 0xfaf4e6 }), 2.4, 1.86, -3.12); box(S, .08, 1.7, .1, lam({ color: 0xfaf4e6 }), 2.4, 2.75, -3.14); box(S, 1.9, .08, .1, lam({ color: 0xfaf4e6 }), 2.4, 2.75, -3.14);
    box(S, 2.4, .12, .5, lam({ map: T.wood }), -2.7, 2.2, -2.95);
    [0xe0503c, 0x4a8ee0, 0xf2c84a, 0x5ac878, 0x9a6ad0].forEach((c, i) => box(S, .2, .5 + (i % 2) * .12, .34, lam({ color: c }), -3.6 + i * .32, 2.52 + (i % 2) * .06, -2.95));
    plane(S, 4.4, 2.6, lam({ color: 0xb8485a }), 0, .012, .2, FLAT); plane(S, 3.8, 2.0, lam({ color: 0xe8c9a0 }), 0, .016, .2, FLAT);
  },
  lab(S, light, ticks) {
    S.background = new THREE.Color(0x10141e);
    S.add(new THREE.HemisphereLight(0xdcecff, 0x30384a, 2.0)); lampLight(S, 0, 4.2, 2, 0xeaf6ff, 22, 14);
    plane(S, 16, 32, lam({ map: T.tile }), 0, 0, 11, FLAT, 0, 0, 8, 16);
    plane(S, 16, 5.2, lam({ map: T.metal }), 0, 2.6, -3.2, 0, 0, 0, 8, 2.6);
    for (const s of [-1, 1]) plane(S, 32, 5.2, lam({ map: T.metal }), s * 7, 2.6, 11, 0, -s * Math.PI / 2, 0, 16, 2.6);
    const scr = basic({ map: T.screen }), screens = [];
    for (const x of [-2.6, 0, 2.6]) { box(S, 1.9, 1.3, .12, lam({ color: 0x232a36 }), x, 2.7, -3.12); screens.push(plane(S, 1.7, 1.1, scr, x, 2.7, -3.05)); }
    ticks.push((t) => { T.screen.offset.y = Math.floor(t * 3) / 16; });
    for (const x of [-4.4, 4.4]) { cyl(S, .7, .7, .3, 8, lam({ color: 0x3a4454 }), x, .15, -2); cyl(S, .7, .7, .3, 8, lam({ color: 0x3a4454 }), x, 3.25, -2); cyl(S, .6, .6, 2.8, 8, basic({ color: 0x7af0c0, transparent: true, opacity: .32, depthWrite: false }), x, 1.7, -2); lampLight(S, x, 1.7, -1.6, 0x7af0c0, 8, 6); }
    box(S, 3.2, .9, .8, lam({ color: 0x4a5464 }), 0, .45, -2.6); for (let i = 0; i < 6; i++) box(S, .16, .06, .16, basic({ color: [0xff5a5a, 0x5af0d0, 0xffd46a][i % 3] }), -1.1 + i * .44, .94, -2.5);
  },
  forest(S, light, ticks) {
    sky(S, light, ticks); ground(S, T.grass);
    reseed(41); for (let i = 0; i < 26; i++) { const a = -2.6 + rnd() * 5.2, d = 5 + rnd() * 9; tree(S, Math.sin(a) * d * 1.5, -2.6 - Math.abs(Math.cos(a)) * d, 2.8 + rnd() * 2.2); }
    for (const [x, z] of [[-4.2, -1.2], [4.4, -.6], [-5.6, 1.6], [5.8, 2.2]]) tree(S, x, z, 3.6);
    for (const [x, z, s] of [[-2.8, -2.2, .9], [3.1, -2.6, 1.2], [1.2, -3.4, .7]]) rock(S, x, z, s);
    for (let i = 0; i < 8; i++) ball(S, .45, lam({ map: T.leaves }), -6 + rnd() * 12, .3, -3 - rnd() * 3, 1.4, .8, 1, 0);
  },
  field(S, light, ticks) {
    sky(S, light, ticks); ground(S, T.grass);
    for (const [x, z, r] of [[-12, -22, 9], [6, -26, 12], [20, -20, 8]]) ball(S, r, lam({ color: light === 'night' ? 0x2f5a4a : 0x6cba58 }), x, -r * .55, z, 1.6, .7, 1, 1);
    tree(S, -4.6, -3.2, 3.8); tree(S, 5.2, -4.4, 3.2); tree(S, 8.5, -8, 4.2);
    reseed(7); for (let i = 0; i < 26; i++) box(S, .09, .09, .09, basic({ color: [0xffe14d, 0xff7a9a, 0xffffff][i % 3] }), -7 + rnd() * 14, .06, -4 + rnd() * 6.5);
  },
  desert(S, light, ticks) {
    sky(S, light, ticks); ground(S, T.sand);
    for (const [x, z, r] of [[-10, -18, 8], [8, -22, 11], [22, -16, 7], [-24, -24, 10]]) ball(S, r, lam({ color: light === 'night' ? 0x7a6a58 : 0xe6c486 }), x, -r * .62, z, 1.8, .6, 1, 1);
    for (const [x, z, h] of [[-3.8, -2.6, 2.2], [4.6, -3.4, 2.8], [7.5, -6, 2.0]]) { const m = lam({ color: 0x4f9a4a }); cyl(S, .22, .24, h, 6, m, x, h / 2, z); box(S, .7, .18, .18, m, x + .4, h * .55, z); box(S, .18, .6, .18, m, x + .72, h * .7, z); box(S, .5, .18, .18, m, x - .3, h * .4, z); box(S, .18, .5, .18, m, x - .5, h * .52, z); }
    for (const [x, z, s] of [[-2.2, -3.2, 1.1], [2.6, -2.2, .7], [-5.5, -1, .8]]) rock(S, x, z, s, lam({ color: 0xb08a5a }));
  },
  snow(S, light, ticks) {
    sky(S, light, ticks); ground(S, T.snow);
    reseed(23); for (let i = 0; i < 18; i++) { const a = -2.4 + rnd() * 4.8, d = 5 + rnd() * 9; pine(S, Math.sin(a) * d * 1.5, -2.8 - Math.abs(Math.cos(a)) * d, 2.8 + rnd() * 2, true); }
    pine(S, -4.4, -1.6, 3.6, true); pine(S, 4.8, -1.2, 3.2, true);
    for (const [x, z, r] of [[-11, -20, 8], [9, -24, 11]]) ball(S, r, lam({ color: 0xe9f1f8 }), x, -r * .58, z, 1.7, .7, 1, 1);
  },
  beach(S, light, ticks) {
    sky(S, light, ticks);
    plane(S, 70, 44, lam({ map: T.sand }), 0, 0, 19.4, FLAT, 0, 0, 34, 22);
    const sea = plane(S, 90, 40, lam({ map: T.water, self: .35 }), 0, -0.03, -22.5, FLAT, 0, 0, 30, 14);
    plane(S, 70, 0.5, basic({ color: 0xf2fbff }), 0, 0.004, -2.6, FLAT);
    ticks.push((t) => { T.water.offset.set(Math.sin(t * .4) * .08, t * .05); });
    for (const x of [-5.2, 5.6]) { const g = group(S, x, 0, -1.4); cyl(g, .13, .18, 3.4, 6, lam({ map: T.bark }), 0, 1.7, 0, 0, 0, x < 0 ? .12 : -.12); for (let i = 0; i < 6; i++) { const f = group(g, x < 0 ? -.2 : .2, 3.4, 0); f.rotation.y = i * 1.05; box(f, 1.3, .1, .4, lam({ map: T.leaves }), .6, -.18, 0, 0, 0, -.42); } }
    rock(S, 3.2, -1.6, 1); rock(S, -2.6, -1.9, .7);
  },
  city(S, light, ticks) {
    sky(S, light, ticks);
    plane(S, 18, 32, lam({ map: T.concrete }), 0, 0, 11, FLAT, 0, 0, 9, 16);
    box(S, 18, .7, .3, lam({ color: 0x7a7468 }), 0, .35, -3.4); for (const s of [-1, 1]) box(S, .3, .7, 32, lam({ color: 0x7a7468 }), s * 8.8, .35, 11);
    const win = light === 'day' ? lam({ map: T.windows, color: 0xc8d0dc }) : basic({ map: T.windows });
    reseed(57); for (let i = 0; i < 16; i++) { const w = 2.4 + rnd() * 2.6, h = 5 + rnd() * 13, x = -24 + i * 3.2 + rnd(), z = -9 - rnd() * 10; uvs(box(S, w, h, w, win, x, h / 2 - 6, z).geometry, w / 1.6, h / 1.6); }
    cyl(S, .8, .8, 1.3, 8, lam({ color: 0x8a5a34 }), -5.6, 1.7, -2.2); for (const [dx, dz] of [[-.5, -.5], [.5, -.5], [-.5, .5], [.5, .5]]) box(S, .1, 1.1, .1, lam({ color: 0x4a4a52 }), -5.6 + dx, .55, -2.2 + dz);
    box(S, .08, 3, .08, lam({ color: 0x4a4a52 }), 6, 1.5, -2.6); if (light !== 'day') box(S, .14, .14, .14, basic({ color: 0xff4a4a }), 6, 3.05, -2.6);
  },
  space(S, light, ticks) {
    S.background = new THREE.Color(0x05060f);
    S.add(new THREE.HemisphereLight(0xb8c4ff, 0x1a1a2a, 1.5)); const sun = new THREE.DirectionalLight(0xffffff, 1.9); sun.position.set(6, 7, 5); S.add(sun);
    ground(S, T.moon, 70, 30);
    reseed(88); const sm = basic({ color: 0xffffff, fog: false }); for (let i = 0; i < 150; i++) plane(S, 0.13, 0.13, sm, -34 + rnd() * 68, 1 + rnd() * 30, -29.5);
    for (let i = 0; i < 9; i++) { const x = -8 + rnd() * 16, z = -7 + rnd() * 6, r = .5 + rnd() * .9; disc(S, r, 9, lam({ color: 0x6c6c78 }), x, .012, z, FLAT); disc(S, r * .78, 9, lam({ color: 0x84848e }), x + .06, .016, z, FLAT); }
    const earth = ball(S, 3.2, lam({ color: 0x3a8ee0, self: .5, fog: false }), -6.5, 11, -24, 1, 1, 1, 1); ball(S, 1.5, lam({ color: 0x4ac878, self: .5, fog: false }), -7.2, 11.9, -21.6, 1.4, .8, .5, 0);
    const planet = ball(S, 1.6, lam({ color: 0xe8a23c, self: .5, fog: false }), 9, 15, -26, 1, 1, 1, 1); cyl(S, 2.6, 2.6, .06, 14, basic({ color: 0xf1dca6, fog: false }), 9, 15, -26, .5, 0, .3);
    ticks.push((t) => { earth.rotation.y = t * .05; planet.rotation.y = t * .1; });
  },
  arena(S, light, ticks) {
    sky(S, light, ticks);
    plane(S, 22, 44, lam({ map: T.grass }), 0, 0, 15, FLAT, 0, 0, 11, 22);
    const ring = new THREE.Mesh(new THREE.RingGeometry(2.45, 2.6, 20), basic({ color: 0xf4f6f0 })); ring.rotation.x = FLAT; ring.position.y = .014; S.add(ring); plane(S, 22, .12, basic({ color: 0xf4f6f0 }), 0, .014, 0, FLAT);
    const crowd = lam({ map: T.crowd, self: .5 });
    for (let k = 0; k < 4; k++) { box(S, 26, 1.1, 1.4, lam({ color: 0x4a4e68 }), 0, .55 + k * 1.1, -6.2 - k * 1.4); plane(S, 26, .9, crowd, 0, 1.4 + k * 1.1, -5.6 - k * 1.4, 0, 0, 0, 13, 1); }
    for (const s of [-1, 1]) for (let k = 0; k < 3; k++) box(S, 1.4, 1.1, 40, lam({ color: 0x4a4e68 }), s * (11.6 + k * 1.4), .55 + k * 1.1, 13);
    for (const x of [-9, 9]) { cyl(S, .12, .16, 8, 6, lam({ color: 0x3a3e52 }), x, 4, -5); box(S, 1.6, .8, .3, basic({ color: light === 'day' ? 0xdfe6ee : 0xfffbe0 }), x, 8.2, -4.9, .4); if (light !== 'day') lampLight(S, x * .5, 7, -2, 0xfff6d8, 60, 22); }
  },
  cave(S, light, ticks) {
    S.background = new THREE.Color(0x0c0a14); S.fog = new THREE.Fog(0x0c0a14, 6, 22);
    S.add(new THREE.HemisphereLight(0x8a90c0, 0x1c1620, 1.3)); lampLight(S, 0, 3.4, 2.4, 0xffd8a0, 20, 12);
    ground(S, T.rock, 50, 22);
    reseed(13); const rm = lam({ map: T.rock, color: 0x8a8898 });
    for (let i = 0; i < 12; i++) box(S, 3 + rnd() * 2.5, 4 + rnd() * 4, 2.4, rm, -13 + i * 2.4, 2.5, -4.6 - rnd() * 1.6, 0, rnd() * .5, (rnd() - .5) * .2);
    for (let i = 0; i < 12; i++) { const x = -7 + rnd() * 14, z = -3.6 + rnd() * 1.8, h = .7 + rnd() * 1.5; cone(S, .22 + rnd() * .2, h, 5, rm, x, h / 2, z); cone(S, .2 + rnd() * .2, 1 + rnd() * 1.4, 5, rm, x + 1.1, 5.6 - rnd() * .6, z - .3, Math.PI); }
    for (const [x, z, c] of [[-3.6, -3.0, 0x5af0ff], [3.9, -3.2, 0xc07aff], [5.4, -1.8, 0x5af0ff]]) { cone(S, .26, 1.2, 4, basic({ color: c }), x, .6, z, 0, 0, .2); cone(S, .18, .8, 4, basic({ color: c }), x + .34, .4, z + .1, 0, 0, -.3); lampLight(S, x, 1, z + .4, c, 7, 6); }
  },
  void(S, light, ticks) {
    S.background = new THREE.Color(0x07080f);
    plane(S, 90, 44, basic({ map: skyTex(0x05060d, 0x1b2040), fog: false }), 0, 14, -30);
    S.add(new THREE.HemisphereLight(0xcfd8ff, 0x2a2a40, 1.9)); const key = new THREE.DirectionalLight(0xffffff, 1.6); key.position.set(3, 8, 6); S.add(key);
    S.fog = new THREE.Fog(0x07080f, 9, 34);
    disc(S, 44, 18, lam({ color: 0x1c2038 }), 0, 0, 0, FLAT); disc(S, 2.6, 16, basic({ color: 0xcfd8ff, transparent: true, opacity: .16, depthWrite: false }), 0, .012, 0, FLAT);
  },
};

export function buildPlace(S, name, light) {
  const ticks = [];
  (BUILD[name] || BUILD.void)(S, ['day', 'dusk', 'night'].includes(light) ? light : 'day', ticks);
  return { tick: (t) => ticks.forEach(f => f(t)) };
}
