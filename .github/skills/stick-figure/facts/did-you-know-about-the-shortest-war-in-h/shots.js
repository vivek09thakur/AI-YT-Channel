// "Did you know about the shortest war in history?"

SHOTS.push({ start: 0, end: 3.89, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 930, push: .03 });
  bgMeadow(ctx, t, cam, { sun: [900, 520, 70] });
  big(ctx, 'SHORTEST WAR?', 540, 300, 88, { k: pop(t, .36) });
  drawObj(ctx, 'clock', 330, 640, 420, { sil: true, k: pop(t, .36), loop: 'pulse', t });
  figure(ctx, { x: kf(t, [[0, 1190], [1.6, 770, easeOut]]), y: GROUND, s: 430, flip: -1, pose: 'walk', then: 'think', at: 1.6, face: t < 1.6 ? 'happy' : 'think', look: [.6, -.8], t });
} });

SHOTS.push({ start: 3.89, end: 7.41, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .035 }); cam.y -= lt * 14;
  bgCard(ctx, t, cam, { top: '#ffb142', bot: '#e58e26' });
  big(ctx, 'HOW LONG?', 540, 290, 84, { k: pop(t, 4.0), fill: '#fff' });
  drawObj(ctx, 'clock', 540, 850, 480, { sil: true, k: pop(t, 4.0), loop: 'pulse', t });
  qmark(ctx, 800, 560, 200, pop(t, 6.43), t);
  figure(ctx, { x: 200, y: GROUND, s: 420, pose: 'think', then: 'shrug', at: 6.4, face: t < 6.4 ? 'think' : 'wow', look: [-.8, -.2], t });
} });

SHOTS.push({ start: 7.41, end: 9.98, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 8.33, 22), cam = drift(t, lt, { y: 940, push: .028 }); cam.x += j[0]; cam.y += j[1];
  bgMeadow(ctx, t, cam, { sun: [170, 560, 60], clouds: false });
  rays(ctx, 540, 760, 560, t, '#fff3b0', .4 * ramp(t, 8.33, 8.7));
  stamp(ctx, '38 MINUTES', 540, 340, 100, { k: ramp(t, 8.33, 8.6) });
  drawObj(ctx, 'clock', 540, 820, 480, { k: ramp(t, 8.33, 8.6), tint: SIL, tintAmt: 1 - ramp(t, 8.33, 8.6), loop: 'shake', t });
  if (t > 8.5) sparkles(ctx, 540, 760, 460, t);
  figure(ctx, { x: 850, y: GROUND, s: 400, flip: -1, pose: 'idle', then: 'cheer', at: 8.4, face: t < 8.4 ? 'happy' : 'grin', look: [.8, -.4], t });
  confetti(ctx, t, 8.6);
} });

SHOTS.push({ start: 9.98, end: 15.14, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 2, push: .012 });
  bgSea(ctx, t, cam, { horizon: 1000 });
  drawObj(ctx, 'palace', 540, 800, 520, { k: pop(t, 10.12) });
  label(ctx, 'ZANZIBAR', 540, 420, 64, { k: pop(t, 10.12) });
  label(ctx, '1896', 540, 500, 52, { k: pop(t, 13.39) });
} });

SHOTS.push({ start: 15.14, end: 20.36, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 16.39, 15), cam = drift(t, lt, { amp: 3, push: .015 }); cam.x += j[0]; cam.y += j[1];
  bgSea(ctx, t, cam, { horizon: 1000 });
  drawObj(ctx, 'warship', 250, 950, 400, { k: pop(t, 15.47), loop: 'float', t });
  drawObj(ctx, 'palace', 800, 820, 400, { k: pop(t, 15.47) });
  if (t > 16.39) {
    circle(ctx, 750, 750, 40 * Math.sin((t - 16.39) * 10)); fillStroke(ctx, '#ff4d6d', 6);
  }
  figure(ctx, { x: 540, y: GROUND, s: 420, pose: 'scared', face: 'worried', t });
} });

SHOTS.push({ start: 20.36, end: 24.49, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .01 });
  bgCard(ctx, t, cam, { top: '#2b3a8c', bot: '#141c52' });
  big(ctx, '1 INJURED', 540, 320, 90, { k: pop(t, 20.66) });
  figure(ctx, { x: 540, y: GROUND, s: 460, pose: 'explain', face: 'happy', t });
  drawObj(ctx, 'warship', 200, 750, 260, { k: pop(t, 21.94) });
  check(ctx, 850, 650, 100, pop(t, 22.04));
} });

SHOTS.push({ start: 24.49, end: 29.73, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 950 });
  bgMeadow(ctx, t, cam, { sun: [900, 300, 80] });
  button(ctx, 'Follow', 540, 540, { k: pop(t, 26.47), t });
  label(ctx, 'one new fact every day', 540, 720, 56, { k: pop(t, 27.22) });
  heart(ctx, 200, 420, 90, pop(t, 27.61)); heart(ctx, 880, 440, 70, pop(t, 27.76));
  figure(ctx, { x: 540, y: GROUND, s: 420, pose: 'wave', then: 'dance', at: 26.4, face: 'grin', t });
  confetti(ctx, t, 27.1);
} });

SFX = [
  ['pop', .36, .35], ['pop', 4.0, .35], ['stamp', 8.33, .8], ['tada', 8.5, .6],
  ['pop', 10.12, .35], ['pop', 15.47, .35], ['thud', 16.39, .7], ['pop', 20.66, .35],
  ['pop', 26.47, .45], ['sparkle', 27.1, .35]
];
