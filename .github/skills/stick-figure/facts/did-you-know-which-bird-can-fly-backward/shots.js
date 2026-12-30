SHOTS.push({ start: 0, end: 4.72, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 930, push: .03 });
  bgMeadow(ctx, t, cam, { sun: [900, 520, 70] });
  big(ctx, 'EVER WONDERED?', 540, 300, 88, { k: pop(t, .36) });
  drawObj(ctx, 'flower', 330, 700, 420, { loop: 'sway', t });
  figure(ctx, { x: 770, y: GROUND, s: 430, flip: -1, pose: 'walk', then: 'think', at: 1.6, face: 'think', look: [.6, -.8], t });
} });

SHOTS.push({ start: 4.72, end: 8.61, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .03 });
  bgCard(ctx, t, cam, { top: '#ffb142', bot: '#e58e26' });
  big(ctx, 'CAN YOU GUESS?', 540, 290, 84, { k: pop(t, 4.86), fill: '#fff' });
  drawObj(ctx, 'hummingbird', 540, 800, 480, { sil: true, k: pop(t, 4.98), loop: 'float', t });
  qmark(ctx, 540, 520, 220, pop(t, 5.31), t);
  figure(ctx, { x: 180, y: GROUND, s: 420, pose: 'think', then: 'shrug', at: 6.08, face: 'think', look: [0, -1], t });
} });

SHOTS.push({ start: 8.61, end: 10.26, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 8.74, 22), cam = drift(t, lt, { y: 940, push: .028 }); cam.x += j[0]; cam.y += j[1];
  bgMeadow(ctx, t, cam, { sun: [170, 560, 60], clouds: false });
  rays(ctx, 540, 760, 560, t, '#fff3b0', .4 * ramp(t, 8.61, 9.0));
  drawObj(ctx, 'hummingbird', 540, 760, 520, { k: pop(t, 8.61), loop: 'shake', t });
  if (t > 8.8) sparkles(ctx, 540, 760, 460, t);
  stamp(ctx, 'HUMMINGBIRD!', 540, 320, 100, { k: ramp(t, 8.61, 8.9) });
  figure(ctx, { x: 850, y: GROUND, s: 400, flip: -1, pose: 'cheer', face: 'grin', t });
  confetti(ctx, t, 8.7);
} });

SHOTS.push({ start: 10.26, end: 15.30, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 2, push: .012 });
  bgCard(ctx, t, cam);
  drawObj(ctx, 'hummingbird', 330, 760, 420, { k: pop(t, 10.52), loop: 'shake', t });
  counter(ctx, Math.round(lerp(1, 80, ramp(t, 12.9, 14.0))), 780, 700, 150, { k: pop(t, 12.94), suffix: 'x/s' });
  label(ctx, 'WINGS BEATING', 780, 530, 56, { k: pop(t, 11.53) });
} });

SHOTS.push({ start: 15.30, end: 20.75, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .015 });
  bgSky(ctx, t, cam);
  drawObj(ctx, 'hummingbird', 400, 700, 460, { k: pop(t, 15.51), loop: 'float', t });
  drawObj(ctx, 'helicopter', 760, 700, 420, { k: pop(t, 19.09), loop: 'float', t });
  label(ctx, 'LIKE A HELICOPTER', 540, 320, 58, { k: pop(t, 18.85) });
} });

SHOTS.push({ start: 20.75, end: 25.45, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .015 });
  bgMeadow(ctx, t, cam);
  drawObj(ctx, 'hummingbird', 540, 760, 500, { k: pop(t, 21.05), loop: 'float', t, flip: -1 });
  big(ctx, 'ONLY BIRD IN REVERSE', 540, 300, 72, { k: pop(t, 23.28) });
  figure(ctx, { x: 180, y: GROUND, s: 400, pose: 'explain', face: 'wow', t });
} });

SHOTS.push({ start: 25.45, end: 30.7, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 950 });
  bgMeadow(ctx, t, cam, { sun: [900, 300, 80] });
  button(ctx, 'Follow', 540, 540, { k: pop(t, 27.44), t });
  label(ctx, 'one new fact every day', 540, 720, 56, { k: pop(t, 28.19) });
  heart(ctx, 200, 420, 90, pop(t, 28.58)); heart(ctx, 880, 440, 70, pop(t, 28.73));
  figure(ctx, { x: 540, y: GROUND, s: 420, pose: 'wave', then: 'dance', at: 27.4, face: 'grin', t });
  confetti(ctx, t, 28.0);
} });

SFX = [
  ['pop', .36, .35], ['pop', 5.31, .35], ['stamp', 8.61, .8], ['tada', 8.8, .6],
  ['pop', 10.52, .35], ['riser', 12.94, .35], ['ding', 14.28, .45], ['whoosh', 19.09, .3],
  ['pop', 23.28, .35], ['pop', 27.44, .45], ['sparkle', 28.19, .35]
];
