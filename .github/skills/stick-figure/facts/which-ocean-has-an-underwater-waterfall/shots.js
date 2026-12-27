// "Which ocean has an underwater waterfall?" : stick-figure fact reel

SHOTS.push({ start: 0, end: 4.77, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 930, push: .03 });
  bgSea(ctx, t, cam, { horizon: 900 });
  big(ctx, 'HIDDEN WATERS?', 540, 290, 84, { k: pop(t, .36) });
  drawObj(ctx, 'water-drop', 330, 640, 460, { loop: 'float', t });
  figure(ctx, { x: 770, y: GROUND, s: 430, flip: -1, pose: 'walk', then: 'think', at: 1.6, face: 'think', look: [.6, -.8], t });
} });

SHOTS.push({ start: 4.77, end: 8.87, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .035 }); cam.y -= lt * 14;
  bgSea(ctx, t, cam, { horizon: 750 });
  drawObj(ctx, 'fish', 290 + lt * 30, 540, 440, { loop: 'sway', t });
  qmark(ctx, 620, 430, 170, pop(t, 5.21), t);
  figure(ctx, { x: 470, y: 1640, s: 820, pose: 'think', face: 'think', look: [.2, -1], t, shadow: false });
} });

SHOTS.push({ start: 8.87, end: 10.75, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 9.25, 22), cam = drift(t, lt, { y: 940, push: .028 }); cam.x += j[0]; cam.y += j[1];
  bgSea(ctx, t, cam, { horizon: 800 });
  rays(ctx, 540, 760, 560, t, '#7fd3e0', .4 * ramp(t, 9.25, 9.5));
  drawObj(ctx, 'atlantic-map', 540, 780, 520, { k: pop(t, 8.98) });
  if (t > 9.3) sparkles(ctx, 540, 780, 520, t);
  stamp(ctx, 'ATLANTIC OCEAN!', 540, 320, 88, { k: ramp(t, 9.25, 9.5) });
  figure(ctx, { x: 850, y: GROUND, s: 400, flip: -1, pose: 'cheer', face: 'grin', t });
  confetti(ctx, t, 9.4);
} });

SHOTS.push({ start: 10.75, end: 15.84, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 2, push: .015 });
  bgCard(ctx, t, cam, { top: '#0d2247', bot: '#061026' });
  drawObj(ctx, 'underwater-cliff', 540, 820, 680, { k: pop(t, 10.88) });
  counter(ctx, Math.round(lerp(0, 10000, ramp(t, 13.25, 14.5))), 540, 290, 130, { k: pop(t, 12.6), suffix: ' FT' });
  drawObj(ctx, 'fish', 850 + Math.sin(t * 3) * 30, 600, 200, { loop: 'sway', t });
} });

SHOTS.push({ start: 15.84, end: 20.59, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .025 });
  bgSea(ctx, t, cam, { horizon: 600 });
  drawObj(ctx, 'underwater-cliff', 320, 900, 480);
  label(ctx, 'NORDIC SEAS', 720, 420, 56, { k: pop(t, 16.69) });
  arrow(ctx, 720, 480, 620, 620, { k: ramp(t, 16.69, 17.2), w: 10 });
  figure(ctx, { x: 820, y: GROUND, s: 400, flip: -1, pose: 'explain', face: 'wow', t });
} });

SHOTS.push({ start: 20.59, end: 24.68, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 2, push: .012 });
  bgCard(ctx, t, cam, { top: '#142a5c', bot: '#0a1638' });
  drawObj(ctx, 'water-drop', 260, 750, 420, { loop: 'float', t });
  label(ctx, 'VS', 540, 750, 80, { k: pop(t, 21.57) });
  drawObj(ctx, 'river-land', 820, 750, 420, { k: pop(t, 21.92) });
  big(ctx, 'MASSIVE FLOW', 540, 290, 80, { k: pop(t, 20.81) });
} });

SHOTS.push({ start: 24.68, end: 29.92, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 950 });
  bgSea(ctx, t, cam, { horizon: 850 });
  button(ctx, 'Follow', 540, 540, { k: pop(t, 26.66), t });
  label(ctx, 'one new fact every day', 540, 720, 56, { k: pop(t, 27.41) });
  heart(ctx, 200, 420, 90, pop(t, 27.8)); heart(ctx, 880, 440, 70, pop(t, 27.95));
  figure(ctx, { x: 540, y: GROUND, s: 420, pose: 'wave', then: 'dance', at: 26.6, face: 'grin', t });
  confetti(ctx, t, 27.2);
} });

SFX = [
  ['pop', .36, .35],
  ['pop', 5.21, .35],
  ['stamp', 9.25, .8],
  ['tada', 9.5, .6],
  ['pop', 10.88, .35],
  ['riser', 13.25, .35],
  ['ding', 14.5, .45],
  ['whoosh', 16.69, .3],
  ['pop', 20.81, .35],
  ['pop', 21.92, .35],
  ['pop', 26.66, .45],
  ['sparkle', 27.2, .35]
];
