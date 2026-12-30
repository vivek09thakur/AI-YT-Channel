SHOTS.push({ start: 0, end: 2.62, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 930, push: .03 });
  bgMeadow(ctx, t, cam, { sun: [900, 520, 70] });
  big(ctx, 'RESILIENT BODY?', 540, 300, 88, { k: pop(t, .36) });
  drawObj(ctx, 'liver', kf(t, [[0, -160], [1.3, 330, easeOut]]) + t * 12, 640, 380, { sil: true, loop: 'float', t });
  figure(ctx, { x: kf(t, [[0, 1190], [1.6, 770, easeOut]]), y: GROUND, s: 430, flip: -1, pose: 'walk', then: 'think', at: 1.6, face: t < 1.6 ? 'happy' : 'think', look: [.6, -.8], t });
} });

SHOTS.push({ start: 2.62, end: 6.71, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .03 });
  bgCard(ctx, t, cam, { top: '#4a2545', bot: '#1f1020' });
  big(ctx, 'GUESS THE ORGAN', 540, 260, 84, { k: pop(t, 3.07), fill: '#fff' });
  drawObj(ctx, 'liver', 320, 820, 420, { sil: true, k: pop(t, 3.49), loop: 'pulse', t });
  qmark(ctx, 760, 820, 180, pop(t, 4.49), t);
  figure(ctx, { x: 540, y: GROUND, s: 380, pose: 'think', then: 'shrug', at: 5.2, face: 'think', look: [0, -.2], t });
} });

SHOTS.push({ start: 6.71, end: 8.01, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 6.83, 22), cam = drift(t, lt, { y: 940, push: .028 }); cam.x += j[0]; cam.y += j[1];
  bgMeadow(ctx, t, cam, { sun: [170, 560, 60], clouds: false });
  rays(ctx, 540, 760, 560, t, '#ffb0b0', .4 * ramp(t, 6.83, 7.11));
  drawObj(ctx, 'liver', 540, 760, 460, { k: pop(t, 6.71), loop: 'shake', t });
  if (t > 6.99) sparkles(ctx, 540, 760, 500, t);
  stamp(ctx, 'THE LIVER!', 540, 320, 110, { k: ramp(t, 6.83, 7.11) });
  figure(ctx, { x: 850, y: GROUND, s: 400, flip: -1, pose: 'idle', then: 'cheer', at: 6.8, face: 'grin', look: [.8, -.4], t });
  confetti(ctx, t, 7.0);
} });

SHOTS.push({ start: 8.01, end: 11.73, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 2, push: .012 });
  bgCard(ctx, t, cam);
  drawObj(ctx, 'liver', 350, 750, 400, { k: pop(t, 8.13), loop: 'float', t });
  label(ctx, 'DONATE', 350, 480, 60, { k: pop(t, 8.28) });
  arrow(ctx, 520, 750, 620, 750, { k: ramp(t, 9.5, 10.0), w: 12 });
  counter(ctx, Math.round(lerp(1, 6, ramp(t, 10.0, 10.7))), 780, 750, 140, { k: pop(t, 9.92), suffix: ' mo' });
  label(ctx, 'GROWS BACK', 780, 480, 60, { k: pop(t, 10.01) });
} });

SHOTS.push({ start: 11.73, end: 15.55, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 960, push: .015 });
  bgMeadow(ctx, t, cam, { sun: [900, 420, 70], clouds: false });
  drawObj(ctx, 'liver', 540, 700, 440, { k: pop(t, 11.96), loop: 'pulse', t });
  check(ctx, 540, 420, 110, pop(t, 13.51));
  figure(ctx, { x: 200, y: GROUND, s: 440, pose: 'explain', then: 'pointUp', at: 13.5, face: 'wow', look: [0, -1], t });
} });

SHOTS.push({ start: 15.55, end: 20.27, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 2, push: .01 });
  bgCard(ctx, t, cam, { top: '#301825', bot: '#100810' });
  drawObj(ctx, 'prometheus', 300, 780, 440, { k: pop(t, 15.8), loop: 'sway', t });
  drawObj(ctx, 'liver', 780, 820, 360, { k: pop(t, 17.1), loop: 'pulse', t, tint: '#ff7070', tintAmt: .4 });
  label(ctx, 'MYTHOLOGY', 540, 320, 70, { k: pop(t, 16.19) });
} });

SHOTS.push({ start: 20.27, end: 25.51, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 950 });
  bgMeadow(ctx, t, cam, { sun: [900, 300, 80] });
  button(ctx, 'Follow', 540, 540, { k: pop(t, 22.26), t });
  label(ctx, 'one new fact every day', 540, 720, 56, { k: pop(t, 23.0) });
  heart(ctx, 200, 420, 90, pop(t, 23.4)); heart(ctx, 880, 440, 70, pop(t, 23.54));
  figure(ctx, { x: 540, y: GROUND, s: 420, pose: 'wave', then: 'dance', at: 22.2, face: 'grin', t });
  confetti(ctx, t, 22.8);
} });

SFX = [
  ['pop', .36, .35],
  ['pop', 3.49, .35],
  ['boing', 4.49, .4],
  ['stamp', 6.83, .8],
  ['tada', 6.99, .6],
  ['pop', 8.28, .35],
  ['riser', 10.01, .35],
  ['ding', 10.72, .45],
  ['pop', 11.96, .35],
  ['sparkle', 13.51, .4],
  ['pop', 15.8, .35],
  ['pop', 17.1, .35],
  ['pop', 22.26, .45],
  ['sparkle', 23.0, .35]
];
