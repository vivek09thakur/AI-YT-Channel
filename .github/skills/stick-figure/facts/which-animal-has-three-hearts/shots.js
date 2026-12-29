SHOTS.push({ start: 0, end: 4.18, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 930, push: .025 });
  bgSea(ctx, t, cam, { horizon: 950 });
  big(ctx, 'EVER WONDERED?', 540, 300, 88, { k: pop(t, .36) });
  drawObj(ctx, 'octopus', 540, 750, 420, { loop: 'float', t, sil: true });
  figure(ctx, { x: 820, y: GROUND, s: 430, flip: -1, pose: 'walk', then: 'think', at: 1.5, face: 'think', look: [-.6, -.8], t });
} });

SHOTS.push({ start: 4.18, end: 7.98, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .03 });
  bgCard(ctx, t, cam, { top: '#16224d', bot: '#0b1230' });
  big(ctx, 'DO YOU KNOW?', 540, 290, 84, { k: pop(t, 4.25), fill: '#fff' });
  drawObj(ctx, 'octopus', 380, 800, 440, { sil: true, k: pop(t, 4.4), loop: 'pulse', t });
  qmark(ctx, 720, 640, 200, pop(t, 6.92), t);
  figure(ctx, { x: 820, y: GROUND, s: 420, flip: -1, pose: 'think', then: 'shrug', at: 6.8, face: t < 6.8 ? 'think' : 'wow', look: [.8, -.2], t });
} });

SHOTS.push({ start: 7.98, end: 9.76, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 8.41, 22), cam = drift(t, lt, { y: 940, push: .028 }); cam.x += j[0]; cam.y += j[1];
  bgSea(ctx, t, cam, { horizon: 950 });
  rays(ctx, 540, 750, 560, t, '#7fd3e0', .4 * ramp(t, 8.1, 8.5));
  drawObj(ctx, 'octopus', 540, 750, 480, { k: pop(t, 7.98), loop: 'float', t, tint: '#3498db', tintAmt: 1 - ramp(t, 8.1, 8.5) });
  if (t > 8.4) sparkles(ctx, 540, 750, 500, t);
  stamp(ctx, 'OCTOPUS!', 540, 320, 110, { k: ramp(t, 8.1, 8.4) });
  figure(ctx, { x: 180, y: GROUND, s: 400, pose: 'idle', then: 'cheer', at: 8.2, face: t < 8.2 ? 'happy' : 'grin', look: [-.8, -.4], t });
  confetti(ctx, t, 8.4);
} });

SHOTS.push({ start: 9.76, end: 13.81, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 2, push: .012 });
  bgCard(ctx, t, cam, { top: '#0f3854', bot: '#071b2b' });
  drawObj(ctx, 'heart-icon', 540, 700, 420, { k: pop(t, 10.28), loop: 'pulse', t });
  label(ctx, 'GILL HEARTS', 540, 290, 64, { k: pop(t, 10.28) });
} });

SHOTS.push({ start: 13.81, end: 16.83, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 2, push: .015 });
  bgCard(ctx, t, cam, { top: '#0f3854', bot: '#071b2b' });
  drawObj(ctx, 'octopus', 540, 780, 500, { k: pop(t, 13.81), loop: 'float', t });
  label(ctx, 'MAIN HEART', 540, 290, 64, { k: pop(t, 14.23) });
  glow(ctx, 540, 730, 150, '#ff4d6d', pop(t, 14.23) * .7);
  drawObj(ctx, 'heart-icon', 540, 730, 120, { k: pop(t, 14.23) });
  arrow(ctx, 540, 420, 540, 640, { k: ramp(t, 14.2, 14.5) });
} });

SHOTS.push({ start: 16.83, end: 21.65, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 3, push: .015 });
  bgSea(ctx, t, cam, { horizon: 950 });
  drawObj(ctx, 'octopus', 540 + Math.sin(t * 8) * 40, 720, 440, { k: pop(t, 16.83), loop: 'sway', t, rot: Math.sin(t * 6) * .15 });
  label(ctx, 'STOPS BEATING', 540, 290, 64, { k: pop(t, 19.56) });
  cross(ctx, 540, 650, 80, pop(t, 19.56));
  figure(ctx, { x: 850, y: GROUND, s: 400, flip: -1, pose: 'scared', face: 'worried', t });
} });

SHOTS.push({ start: 21.65, end: 25.38, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 960, push: .015 });
  bgSea(ctx, t, cam, { horizon: 950 });
  drawObj(ctx, 'octopus', 350 + lt * 30, 900, 380, { k: pop(t, 21.65), loop: 'float', t });
  label(ctx, 'CRAWLS ALONG FLOOR', 540, 290, 58, { k: pop(t, 22.38) });
  figure(ctx, { x: 750, y: GROUND, s: 420, flip: -1, pose: 'walk', face: 'happy', t });
} });

SHOTS.push({ start: 25.38, end: 30.62, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 950 });
  bgSea(ctx, t, cam, { horizon: 950 });
  button(ctx, 'Follow', 540, 540, { k: pop(t, 27.37), t });
  label(ctx, 'one new fact every day', 540, 720, 56, { k: pop(t, 28.12) });
  heart(ctx, 200, 420, 90, pop(t, 28.51));
  heart(ctx, 880, 440, 70, pop(t, 28.66));
  figure(ctx, { x: 540, y: GROUND, s: 420, pose: 'wave', then: 'dance', at: 27.3, face: 'grin', t });
  confetti(ctx, t, 28.1);
} });

SFX = [
  ['pop', .36, .35],
  ['pop', 4.25, .35],
  ['boing', 6.92, .4],
  ['stamp', 8.1, .8],
  ['tada', 8.4, .6],
  ['pop', 10.28, .35],
  ['pop', 14.23, .35],
  ['whoosh', 17.7, .3],
  ['thud', 22.38, .4],
  ['pop', 27.37, .45],
  ['sparkle', 28.1, .35]
];
