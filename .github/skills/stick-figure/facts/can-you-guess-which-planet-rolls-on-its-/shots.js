SHOTS.push({ start: 0, end: 3.56, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 930, push: .03 });
  bgSpace(ctx, t, cam);
  big(ctx, 'EVER WONDERED?', 540, 300, 88, { k: pop(t, .36) });
  drawPlanet(ctx, 540, 760, 200, { col: '#ffcc33', ring: true, t });
  figure(ctx, { x: 200, y: 1100, s: 400, pose: 'think', face: 'think', look: [1, -.5], t });
} });

SHOTS.push({ start: 3.56, end: 6.27, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .035 });
  bgSpace(ctx, t, cam);
  big(ctx, 'GUESS THE PLANET', 540, 260, 84, { k: pop(t, 3.7) });
  qmark(ctx, 300, 560, 180, pop(t, 4.14), t);
  drawObj(ctx, 'uranus', 720, 760, 420, { sil: true, k: pop(t, 3.83), loop: 'sway', t });
  figure(ctx, { x: 200, y: 1100, s: 420, pose: 'shrug', face: 'worried', t });
} });

SHOTS.push({ start: 6.27, end: 7.84, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 6.57, 22), cam = drift(t, lt, { y: 940, push: .028 }); cam.x += j[0]; cam.y += j[1];
  bgSpace(ctx, t, cam);
  rays(ctx, 540, 760, 560, t, '#7fd0ff', .4 * ramp(t, 6.57, 7.0));
  drawObj(ctx, 'uranus', 540, 760, 460, { k: pop(t, 6.27), loop: 'spin', t });
  if (t > 6.5) sparkles(ctx, 540, 760, 460, t);
  stamp(ctx, 'URANUS!', 540, 340, 110, { k: ramp(t, 6.57, 6.9) });
  figure(ctx, { x: 180, y: 1100, s: 400, pose: 'cheer', face: 'grin', t });
  confetti(ctx, t, 6.7);
} });

SHOTS.push({ start: 7.84, end: 13.79, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 2, push: .015 });
  bgSpace(ctx, t, cam);
  drawPlanet(ctx, 200, 400, 90, { col: '#ffcc33', t });
  drawObj(ctx, 'uranus', 360, 780, 400, { rot: 1.57, loop: 'spin', t });
  ruler(ctx, 720, 980, 600, { k: pop(t, 11.5) });
  label(ctx, '98ÃÂ°', 850, 700, 72, { k: pop(t, 11.7) });
  arrow(ctx, 360, 540, 360, 680, { k: pop(t, 9.93) });
} });

SHOTS.push({ start: 13.79, end: 20.04, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 15.37, 25), cam = drift(t, lt, { push: .02 }); cam.x += j[0]; cam.y += j[1];
  bgSpace(ctx, t, cam);
  drawObj(ctx, 'uranus', 320, 760, 380, { k: pop(t, 14.8), t });
  drawObj(ctx, 'asteroid', 760, 760, 420, { k: pop(t, 14.8), rot: t * 2, t });
  if (t > 15.37 && t < 15.7) burst(ctx, 540, 760, 180 * easeOut((t - 15.37) / .33), 11);
} });

SHOTS.push({ start: 20.04, end: 27.55, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 1.5, push: .012 });
  bgSpace(ctx, t, cam);
  drawObj(ctx, 'uranus', 320, 760, 380, { loop: 'spin', t });
  counter(ctx, Math.round(lerp(0, 42, ramp(t, 22.37, 25.1))), 760, 640, 130, { k: pop(t, 22.37), suffix: ' YRS' });
  label(ctx, 'SUNLIGHT / WINTER', 760, 780, 48, { k: pop(t, 23.57) });
} });

SHOTS.push({ start: 27.55, end: 32.79, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 950 });
  bgSpace(ctx, t, cam);
  button(ctx, 'Follow', 540, 460, { k: pop(t, 29.53), t });
  label(ctx, 'one new fact every day', 540, 660, 56, { k: pop(t, 30.28) });
  heart(ctx, 200, 420, 90, pop(t, 30.67)); heart(ctx, 880, 440, 70, pop(t, 30.82));
  figure(ctx, { x: 540, y: 1100, s: 420, pose: 'wave', then: 'dance', at: 29.5, face: 'grin', t });
  confetti(ctx, t, 30.16);
} });

SFX = [
  ['pop', .36, .35], ['pop', 3.7, .35], ['pop', 6.27, .3], ['stamp', 6.57, .8], ['tada', 6.8, .6],
  ['pop', 7.84, .35], ['riser', 11.5, .35], ['thud', 15.37, .7], ['boing', 17.75, .4],
  ['pop', 22.37, .35], ['pop', 29.53, .45], ['sparkle', 30.16, .35]
];
