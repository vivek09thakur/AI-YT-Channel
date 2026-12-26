// "How much does a cloud weigh?" : the example reel of the stick-figure kit, in the shape every reel has:
// two questions (the host is on screen), the answer, the explanation (one shot without the host), the follow shot.
// t = seconds of the narration (narration.json), lt = seconds since this shot began. Things appear at the second
// the voice names them: pop(t, 8.6).

// the droplets a cloud is made of: points inside the cloud shape of lib.js (cloudShape, seed 11)
const DROPS = (() => {
  const R = rng(11), B = [[-1.1, .15, .45], [-.55, -.2, .62], [.1, -.38, .72], [.75, -.12, .55], [1.2, .18, .4]].map(([x, y, r]) => [x, y, r * (.85 + R() * .3)]);
  const Q = rng(77), pts = []; let guard = 0;
  while (pts.length < 230 && guard++ < 30000) {
    const x = -1.5 + Q() * 3, y = -1.15 + Q() * 1.6;
    if (B.some(([bx, by, br]) => Math.hypot(x - bx, y - by) < br * .86) || (Math.abs(x) < 1.2 && y > .05 && y < .38)) pts.push([x, y, Q(), Q()]);
  }
  return pts;
})();

// 1  first question: the host walks in under a drifting cloud and stops to wonder
SHOTS.push({ start: 0, end: 2.55, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 930, push: .03 });
  bgMeadow(ctx, t, cam, { sun: [900, 520, 70] });
  big(ctx, 'EVER WONDERED?', 540, 300, 88, { k: pop(t, .36) });
  drawObj(ctx, 'cloud', kf(t, [[0, -160], [1.3, 330, easeOut]]) + t * 12, 640, 420, { loop: 'float', t });
  figure(ctx, { x: kf(t, [[0, 1190], [1.6, 770, easeOut]]), y: GROUND, s: 430, flip: -1, pose: 'walk', then: 'think', at: 1.6, face: t < 1.6 ? 'happy' : 'think', look: [.6, -.8], t });
} });
// 2  still the first question: a low look up at the sky, the host in close-up
SHOTS.push({ start: 2.55, end: 4.7, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .035 }); cam.y -= lt * 14;
  bgSky(ctx, t, cam, { clouds: false });
  drawObj(ctx, 'cloud', 290 + lt * 30, 440, 360, { loop: 'float', t });
  drawObj(ctx, 'cloud', 810 - lt * 22, 660, 270, { loop: 'float', t, flip: -1 });
  qmark(ctx, 620, 330, 170, pop(t, 3.57), t);
  figure(ctx, { x: 470, y: 1640, s: 820, pose: 'think', face: 'think', look: [.2, -1], t, shadow: false });
} });
// 3  second question, a new colour: the cloud drops onto a scale and nobody knows what it will show
SHOTS.push({ start: 4.7, end: 7.85, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 6.45, 18), cam = drift(t, lt, { push: .03 }); cam.x += j[0]; cam.y += j[1];
  bgCard(ctx, t, cam, { top: '#ffb142', bot: '#e58e26' });
  big(ctx, 'DO YOU KNOW?', 540, 290, 84, { k: pop(t, 4.85), fill: '#fff' });
  drawObj(ctx, 'scale', 360, 930, 440, { k: pop(t, 5.0) });
  if (t > 6.45 && t < 6.8) burst(ctx, 360, 790, 190 * easeOut((t - 6.45) / .35), 11);
  drawObj(ctx, 'cloud', 360, kf(t, [[5.73, 420], [6.45, 702, easeIn]]), 400, { k: pop(t, 5.73), loop: t < 6.45 ? 'float' : 'none', t });
  qmark(ctx, 700, 560, 200, pop(t, 6.94), t);
  figure(ctx, { x: 850, y: GROUND, s: 420, flip: -1, pose: 'think', then: 'shrug', at: 6.9, face: t < 6.9 ? 'think' : 'wow', look: [.8, -.2], t });
} });
// 4  the answer: the number is stamped on, the host cheers
SHOTS.push({ start: 7.85, end: 11.05, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 9.34, 22), cam = drift(t, lt, { y: 940, push: .028 }); cam.x += j[0]; cam.y += j[1];
  bgMeadow(ctx, t, cam, { sun: [170, 560, 60], clouds: false });
  rays(ctx, 330, 760, 560, t, '#fff3b0', .4 * ramp(t, 9.34, 9.7));
  drawObj(ctx, 'scale', 330, 960, 440);
  drawObj(ctx, 'cloud', 330, 732, 400, { loop: t > 9.34 ? 'shake' : 'none', t });
  if (t > 9.5) sparkles(ctx, 330, 760, 460, t);
  stamp(ctx, '1,000,000 lb', 540, 340, 100, { k: ramp(t, 9.34, 9.6) });
  figure(ctx, { x: 850, y: GROUND, s: 400, flip: -1, pose: 'idle', then: 'cheer', at: 9.4, face: t < 9.4 ? 'happy' : 'grin', look: [.8, -.4], t });
  confetti(ctx, t, 9.6);
} });
// 5  no host: one elephant, then a hundred of them
SHOTS.push({ start: 11.05, end: 15.0, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 2, push: .012 });
  bgCard(ctx, t, cam);
  drawObj(ctx, 'cloud', 250, 380, 280, { loop: 'float', t });
  label(ctx, '=', 480, 380, 120, { k: pop(t, 11.51) });
  counter(ctx, Math.round(lerp(1, 100, ramp(t, 12.5, 14.0))), 740, 380, 150, { k: pop(t, 11.95), prefix: '\u00d7' });
  drawObj(ctx, 'elephant', 540, 900, 460, { k: pop(t, 11.95) * (1 - ramp(t, 12.35, 12.6)), loop: 'sway', t });
  for (let i = 0; i < 100; i++) drawObj(ctx, 'elephant', 150 + (i % 10) * 86, 660 + ((i / 10) | 0) * 60, 84, { k: pop(t, 12.6 + i * .014, .18) });
} });
// 6  it sounds impossible: the host shrugs, the camera tilts up to where they float
SHOTS.push({ start: 15.0, end: 19.25, tr: 'whip', draw(ctx, lt, t) {
  const up = ease(ramp(t, 16.5, 17.6)), cam = drift(t, lt, { y: 960 - up * 150, push: .015 });
  bgMeadow(ctx, t, cam, { sun: [900, 420, 70], clouds: false });
  drawObj(ctx, 'cloud', 300 + lt * 16, 300, 400, { loop: 'float', t });
  drawObj(ctx, 'cloud', 800 - lt * 12, 520, 290, { loop: 'float', t, flip: -1 });
  figure(ctx, { x: 540, y: GROUND, s: 440, pose: 'shrug', then: 'pointUp', at: 16.6, face: t < 16.6 ? 'worried' : 'wow', look: [0, -1], t });
} });
// 7  no host, the mechanism: the weight is one big drop that splits into droplets all over the cloud
SHOTS.push({ start: 19.25, end: 24.15, tr: 'whip', draw(ctx, lt, t) {
  const zoom = ease(ramp(t, 22.3, 23.2)), cam = drift(t, lt, { amp: 2, y: 800, z: 1.12 + zoom * .22, push: .006 }); cam.x -= zoom * 90;
  bgCard(ctx, t, cam, { top: '#16224d', bot: '#0b1230' });
  const CX = 540, CY = 720, CS = 250, split = 20.97;
  cloudShape(ctx, CX, CY, CS, 11); ctx.lineWidth = 9; ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineJoin = 'round'; ctx.stroke();
  cloudShape(ctx, CX, CY, CS, 11); ctx.fillStyle = '#22336e'; ctx.fill();
  if (t >= split) DROPS.forEach(([x, y, a, b], i) => {
    const k = easeOut(clamp((t - split - a * .45) / .9));
    circle(ctx, lerp(CX, CX + x * CS, k), lerp(CY - 40, CY + y * CS, k) + Math.sin(t * 2 + i) * 3 * k, (4 + b * 5) * (.4 + .6 * k)); ctx.fillStyle = b > .5 ? '#8fd8ff' : '#c5ecff'; ctx.fill();
  });
  if (t >= split && t < split + .35) { const k = (t - split) / .35; circle(ctx, CX, CY - 40, 60 + k * 330); ctx.lineWidth = 14 * (1 - k); ctx.strokeStyle = `rgba(255,255,255,${1 - k})`; ctx.stroke(); }
  drawDrop(ctx, CX, CY - 40 + Math.sin(t * 4) * 5, 150 * pop(t, 19.6) * (1 - ramp(t, split - .05, split + .2)), t < 20.5 ? 'happy' : 'wow');
  label(ctx, '0.02 mm', 320, 935, 60, { k: pop(t, 22.5) });
  arrow(ctx, 330, 892, 380, 812, { k: ramp(t, 22.5, 22.9), w: 10 });
} });
// 8  follow: the button, hearts, the host dances
SHOTS.push({ start: 24.15, end: 29.5, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 950 });
  bgMeadow(ctx, t, cam, { sun: [900, 300, 80] });
  button(ctx, 'Follow', 540, 540, { k: pop(t, 26.24), t });
  label(ctx, 'one new fact every day', 540, 720, 56, { k: pop(t, 26.99) });
  heart(ctx, 200, 420, 90, pop(t, 27.38)); heart(ctx, 880, 440, 70, pop(t, 27.53)); heart(ctx, 250, 900, 60, pop(t, 27.7));
  figure(ctx, { x: 540, y: GROUND, s: 420, pose: 'wave', then: 'dance', at: 26.2, face: 'grin', t });
  confetti(ctx, t, 26.9);
} });

SFX = [
  ['pop', .36, .35], ['pop', 3.57, .35], ['pop', 5.0, .3], ['thud', 6.45, .7], ['boing', 6.94, .4],
  ['stamp', 9.34, .8], ['tada', 9.5, .6], ['pop', 11.95, .35], ['riser', 12.5, .35], ['ding', 14.05, .45],
  ['boing', 15.6, .35], ['whoosh', 16.6, .3], ['pop', 19.6, .35], ['sparkle', 20.97, .4], ['pop', 22.5, .35],
  ['pop', 26.24, .45], ['sparkle', 27.0, .35],
];
