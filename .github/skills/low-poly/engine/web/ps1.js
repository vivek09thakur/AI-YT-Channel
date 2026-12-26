// ---------- the low-poly (PS1 / N64) look: renderer, materials, pixel textures, bitmap font, shape helpers ----------
// The recipe is the one of the /low-poly skill (github.com/artemnovitckii/claude-animation-skills, MIT; its template.html):
// the scene is rendered at 360 x 640 and shown 3x with nearest-neighbour scaling, every vertex is snapped to the pixel
// grid and every colour is dithered to 15 bit, textures are drawn in code at 16 to 64 px with nearest filtering, and
// models are a few boxes, cones and cylinders. The shader patch, the texture helpers and the bitmap font are the skill's.
import * as THREE from './vendor/three.module.min.js';

export { THREE };
export const RW = 360, RH = 640;
export const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(RW, RH, false);

let seed = 1996;
export const reseed = (n) => { seed = n | 0; };
export const rnd = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const ease = (t) => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
export const easeOut = (t) => 1 - Math.pow(1 - t, 3);
export const easeIn = (t) => t * t * t;
export const backOut = (t) => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
export const hex = (c, fallback = 0x888888) => { const m = /^#?([0-9a-f]{6})$/i.exec(String(c || '')); return m ? parseInt(m[1], 16) : fallback; };

// ------------------------------------------------------------ PS1 shader patch
const SNX = (RW / 2).toFixed(1), SNY = (RH / 2).toFixed(1);
function ps1(m) {
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
      if (gl_Position.w > 0.0) { vec2 sn = vec2(${SNX}, ${SNY});
        gl_Position.xy = floor(gl_Position.xy / gl_Position.w * sn + 0.5) / sn * gl_Position.w; }`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <dithering_fragment>', `#include <dithering_fragment>
      { const float BY[16] = float[16](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.);
        ivec2 q = ivec2(mod(gl_FragCoord.xy, 4.0));
        float th = ((BY[q.x + q.y * 4] + 0.5) / 16.0 - 0.5) * 0.5;   // half the skill's dither: the same look on a phone, a fifth less to encode
        gl_FragColor.rgb = clamp(floor(gl_FragColor.rgb * 31.0 + th + 0.5) / 31.0, 0.0, 1.0); }`);
  };
  m.customProgramCacheKey = () => 'ps1';
  return m;
}
// lit, flat-shaded; a little of its own colour as emissive keeps a thing readable at night
export const lam = (o) => {
  const { self, ...rest } = o, c = new THREE.Color(o.color == null ? 0xffffff : o.color);
  return ps1(new THREE.MeshLambertMaterial(Object.assign({ flatShading: true, emissive: c.clone().multiplyScalar(self == null ? .22 : self) }, o.map ? { emissiveMap: o.map } : {}, rest)));
};
export const basic = (o) => ps1(new THREE.MeshBasicMaterial(o));

// ------------------------------------------------------------ pixel textures
export function tex(w, h, draw, repeat = true) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  const g = cv.getContext('2d'); g.imageSmoothingEnabled = false; draw(g, w, h);
  const t = new THREE.CanvasTexture(cv);
  t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
const rgbOf = (h) => [(h >> 16) & 255, (h >> 8) & 255, h & 255];
export const col = (h, k = 1) => { const [r, g, b] = rgbOf(h); return `rgb(${clamp(r * k, 0, 255) | 0},${clamp(g * k, 0, 255) | 0},${clamp(b * k, 0, 255) | 0})`; };
export const px = (g, x, y, c, w = 1, h = 1) => { g.fillStyle = c; g.fillRect(x, y, w, h); };
export const noise = (g, x0, y0, w, h, base, j) => { for (let y = y0; y < y0 + h; y++) for (let x = x0; x < x0 + w; x++) px(g, x, y, col(base, 1 + (rnd() * 2 - 1) * j)); };
export function uvs(geo, sx, sy) { const a = geo.attributes.uv; for (let i = 0; i < a.count; i++) a.setXY(i, a.getX(i) * sx, a.getY(i) * sy); return geo; }

// a speckled ground texture in one colour, and the named ones
const speck = (base, j = .08, dots = 0, dot = 0) => tex(32, 32, (g) => { noise(g, 0, 0, 32, 32, base, j); for (let k = 0; k < dots; k++) px(g, rnd() * 32 | 0, rnd() * 32 | 0, col(dot)); });
const grid = (base, line, step = 16, j = .06) => tex(32, 32, (g) => { noise(g, 0, 0, 32, 32, base, j); for (let i = 0; i < 32; i++) for (let k = 0; k < 32; k += step) { px(g, i, k, col(line)); px(g, k, i, col(line)); } });
export const T = {
  grass: speck(0x5fae4a, .1, 40, 0x7ac862), sand: speck(0xe2c27e, .06, 20, 0xc9a55e), snow: speck(0xf2f6fa, .03, 16, 0xd6e2ee),
  rock: speck(0x6c6a72, .14, 30, 0x4c4a52), moon: speck(0x9a9aa4, .1, 26, 0x6e6e7a), asphalt: speck(0x4a4660, .1, 26, 0x6a6684),
  pave: grid(0x8f8aa6, 0x5d5876), tile: grid(0xcfd6dc, 0x8a96a2, 8, .03), concrete: grid(0x9c9282, 0x6c6355), metal: grid(0x5a6474, 0x39414e, 16, .05),
  plaster: speck(0xd9be8f, .045, 20, 0xc8ab7b), dirt: speck(0x7a5a3c, .12, 24, 0x5a4028),
  wood: tex(32, 32, (g) => { for (let y = 0; y < 32; y++) { const b = [0x8a5a34, 0x7a4e2c, 0x956238, 0x815330][(y / 8) | 0]; for (let x = 0; x < 32; x++) px(g, x, y, col(b, .9 + rnd() * .14)); } for (let y = 7; y < 32; y += 8) for (let x = 0; x < 32; x++) px(g, x, y, col(0x4a2e18)); }),
  brick: tex(32, 32, (g) => { px(g, 0, 0, col(0x2c2238), 32, 32); for (let r = 0; r < 4; r++) for (let c = 0; c < 2; c++) { const x = c * 16 + (r % 2 ? 8 : 0), b = [0x7a4a5c, 0x6c4254, 0x84526a, 0x744a60][(r + c * 3) % 4]; for (let y = 0; y < 7; y++) for (let xx = 0; xx < 15; xx++) px(g, (x + xx) % 32, r * 8 + y, col(b, .9 + rnd() * .16)); } }),
  water: tex(32, 32, (g) => { noise(g, 0, 0, 32, 32, 0x2f8fc4, .06); for (let k = 0; k < 9; k++) px(g, rnd() * 26 | 0, rnd() * 32 | 0, col(0xa8e0f4), 5, 1); }),
  leaves: speck(0x3f8f3c, .16, 30, 0x2c6e2e), bark: speck(0x6b4427, .12, 12, 0x4a2e18), pine: speck(0x2f6e4a, .14, 24, 0x1f4e36),
  winLit: tex(16, 16, (g) => { px(g, 0, 0, col(0x2a2238), 16, 16); for (let y = 2; y < 14; y++) for (let x = 2; x < 14; x++) px(g, x, y, col(0xffd46a, .88 + rnd() * .14)); px(g, 7, 2, col(0x3a2c40), 2, 12); px(g, 2, 7, col(0x3a2c40), 12, 2); }),
  winDark: tex(16, 16, (g) => { px(g, 0, 0, col(0x2a2238), 16, 16); for (let y = 2; y < 14; y++) for (let x = 2; x < 14; x++) px(g, x, y, col(0x3b3a66, .9 + rnd() * .2)); px(g, 7, 2, col(0x241c30), 2, 12); px(g, 2, 7, col(0x241c30), 12, 2); }),
  windows: tex(16, 16, (g) => { px(g, 0, 0, col(0x30304a), 16, 16); for (let y = 1; y < 16; y += 4) for (let x = 1; x < 16; x += 4) px(g, x, y, col(rnd() < .45 ? 0xffd46a : 0x23233a), 2, 2); }),
  crowd: tex(32, 16, (g) => { px(g, 0, 0, col(0x2a2c44), 32, 16); for (let y = 1; y < 16; y += 3) for (let x = (y % 2); x < 32; x += 2) px(g, x, y, col([0xe0503c, 0xf2c84a, 0x4a8ee0, 0xf0f0f0, 0x5ac878][(rnd() * 5) | 0]), 1, 2); }),
  screen: tex(16, 16, (g) => { px(g, 0, 0, col(0x0c2a34), 16, 16); for (let y = 2; y < 14; y += 3) px(g, 2, y, col(0x5af0d0), 4 + (rnd() * 9 | 0), 1); }),
};
// a vertical sky gradient, dithered row by row: skyTex(0x7ec8f0, 0xdff2fb)
export const skyTex = (top, bot) => tex(8, 64, (g) => { const A = rgbOf(top), B = rgbOf(bot); for (let y = 0; y < 64; y++) for (let x = 0; x < 8; x++) { const k = clamp(y / 63 + (((x + y) & 1) ? .02 : -.02)); px(g, x, y, `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], k))).join(',')})`); } }, false);

// ------------------------------------------------------------ bitmap font (5 x 7), for signs, screens, tags and the captions
const GL = {
  'A': ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
  'B': ['####.', '#...#', '#...#', '####.', '#...#', '#...#', '####.'],
  'C': ['.###.', '#...#', '#....', '#....', '#....', '#...#', '.###.'],
  'D': ['####.', '#...#', '#...#', '#...#', '#...#', '#...#', '####.'],
  'E': ['#####', '#....', '#....', '####.', '#....', '#....', '#####'],
  'F': ['#####', '#....', '#....', '####.', '#....', '#....', '#....'],
  'G': ['.###.', '#...#', '#....', '#.###', '#...#', '#...#', '.####'],
  'H': ['#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
  'I': ['.###.', '..#..', '..#..', '..#..', '..#..', '..#..', '.###.'],
  'J': ['..###', '...#.', '...#.', '...#.', '...#.', '#..#.', '.##..'],
  'K': ['#...#', '#..#.', '#.#..', '##...', '#.#..', '#..#.', '#...#'],
  'L': ['#....', '#....', '#....', '#....', '#....', '#....', '#####'],
  'M': ['#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'],
  'N': ['#...#', '#...#', '##..#', '#.#.#', '#..##', '#...#', '#...#'],
  'O': ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
  'P': ['####.', '#...#', '#...#', '####.', '#....', '#....', '#....'],
  'Q': ['.###.', '#...#', '#...#', '#...#', '#.#.#', '#..#.', '.##.#'],
  'R': ['####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'],
  'S': ['.###.', '#...#', '#....', '.###.', '....#', '#...#', '.###.'],
  'T': ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'],
  'U': ['#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
  'V': ['#...#', '#...#', '#...#', '#...#', '#...#', '.#.#.', '..#..'],
  'W': ['#...#', '#...#', '#...#', '#.#.#', '#.#.#', '#.#.#', '.#.#.'],
  'X': ['#...#', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '#...#'],
  'Y': ['#...#', '#...#', '.#.#.', '..#..', '..#..', '..#..', '..#..'],
  'Z': ['#####', '....#', '...#.', '..#..', '.#...', '#....', '#####'],
  '0': ['.###.', '#...#', '#..##', '#.#.#', '##..#', '#...#', '.###.'],
  '1': ['..#..', '.##..', '..#..', '..#..', '..#..', '..#..', '.###.'],
  '2': ['.###.', '#...#', '....#', '...#.', '..#..', '.#...', '#####'],
  '3': ['####.', '....#', '....#', '.###.', '....#', '....#', '####.'],
  '4': ['...#.', '..##.', '.#.#.', '#..#.', '#####', '...#.', '...#.'],
  '5': ['#####', '#....', '####.', '....#', '....#', '#...#', '.###.'],
  '6': ['.###.', '#....', '#....', '####.', '#...#', '#...#', '.###.'],
  '7': ['#####', '....#', '...#.', '..#..', '.#...', '.#...', '.#...'],
  '8': ['.###.', '#...#', '#...#', '.###.', '#...#', '#...#', '.###.'],
  '9': ['.###.', '#...#', '#...#', '.####', '....#', '....#', '.###.'],
  '-': ['.....', '.....', '.....', '.###.', '.....', '.....', '.....'],
  '.': ['.....', '.....', '.....', '.....', '.....', '.....', '..#..'],
  '<': ['...#.', '..#..', '.#...', '#....', '.#...', '..#..', '...#.'],
  '>': ['.#...', '..#..', '...#.', '....#', '...#.', '..#..', '.#...'],
  // ours, for labels over an actor's head
  '?': ['.###.', '#...#', '....#', '...#.', '..#..', '.....', '..#..'],
  '!': ['..#..', '..#..', '..#..', '..#..', '..#..', '.....', '..#..'],
  ':': ['.....', '..#..', '.....', '.....', '.....', '..#..', '.....'],
  '%': ['##..#', '##.#.', '...#.', '..#..', '.#...', '.#.##', '#..##'],
  '+': ['.....', '..#..', '..#..', '#####', '..#..', '..#..', '.....'],
  '/': ['....#', '....#', '...#.', '..#..', '.#...', '#....', '#....'],
  ',': ['.....', '.....', '.....', '.....', '..#..', '..#..', '.#...'],
  "'": ['..#..', '..#..', '.....', '.....', '.....', '.....', '.....'],
  '"': ['.#.#.', '.#.#.', '.....', '.....', '.....', '.....', '.....'],
  '(': ['...#.', '..#..', '.#...', '.#...', '.#...', '..#..', '...#.'],
  ')': ['.#...', '..#..', '...#.', '...#.', '...#.', '..#..', '.#...'],
  ';': ['.....', '..#..', '.....', '.....', '.....', '..#..', '.#...'],
};
export function bitText(g, str, x, y, s, c) { for (const ch of str) { const gl = GL[ch]; if (gl) gl.forEach((row, j) => { for (let i = 0; i < 5; i++) if (row[i] === '#') px(g, x + i * s, y + j * s, c, s, s); }); x += 6 * s; } }
// a board with pixel letters: signTex('GYM', {bg, fg}); up to 9 letters large, up to 18 small
export function signTex(text, o = {}) {
  const s = String(text || '').toUpperCase().replace(/[^A-Z0-9 .\-<>?!:%+\/,']/g, '').slice(0, 18);
  return tex(128, 40, (g) => {
    noise(g, 0, 0, 128, 40, o.bg == null ? 0xf1ece0 : o.bg, .025);
    const edge = col(o.edge == null ? 0x2b2b2b : o.edge);
    for (let i = 0; i < 128; i++) { px(g, i, 0, edge, 1, 2); px(g, i, 38, edge, 1, 2); }
    for (let j = 0; j < 40; j++) { px(g, 0, j, edge, 2, 1); px(g, 126, j, edge, 2, 1); }
    const k = s.length * 18 - 3 <= 116 ? 3 : s.length * 12 - 2 <= 118 ? 2 : 1, w = s.length * 6 * k - k;
    bitText(g, s, Math.round((128 - w) / 2), Math.round((40 - 7 * k) / 2), k, col(o.fg == null ? 0x1c1c1c : o.fg));
  }, false);
}

// ------------------------------------------------------------ shapes
export function box(parent, w, h, d, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); parent.add(o); return o; }
export function plane(parent, w, h, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, ux = 1, uy = 1) { const g = new THREE.PlaneGeometry(w, h); if (ux !== 1 || uy !== 1) uvs(g, ux, uy); const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); parent.add(o); return o; }
export function cone(parent, r, h, seg, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) { const o = new THREE.Mesh(new THREE.ConeGeometry(r, h, seg), m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); parent.add(o); return o; }
export function cyl(parent, r0, r1, h, seg, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) { const o = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, h, seg), m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); parent.add(o); return o; }
export function ball(parent, r, m, x = 0, y = 0, z = 0, sx = 1, sy = 1, sz = 1, detail = 1) { const o = new THREE.Mesh(new THREE.IcosahedronGeometry(r, detail), m); o.position.set(x, y, z); o.scale.set(sx, sy, sz); parent.add(o); return o; }
export function disc(parent, r, seg, m, x = 0, y = 0, z = 0, rx = 0, ry = 0) { const o = new THREE.Mesh(new THREE.CircleGeometry(r, seg), m); o.position.set(x, y, z); o.rotation.set(rx, ry, 0); parent.add(o); return o; }
export const group = (parent, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); if (parent) parent.add(g); return g; };
export const FLAT = -Math.PI / 2;
