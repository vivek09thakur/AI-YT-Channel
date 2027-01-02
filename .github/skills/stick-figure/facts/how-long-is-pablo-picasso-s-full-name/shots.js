SHOTS.push({ start: 0, end: 5.33, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 930, push: .03 });
  bgRoom(ctx, t, cam, { wall: '#e8d5b5', floor: '#8c5830' });
  big(ctx, 'EVER WONDERED?', 540, 300, 88, { k: pop(t, .36) });
  drawObj(ctx, 'palette', 330, 740, 420, { loop: 'float', t });
  figure(ctx, { x: 770, y: GROUND, s: 430, flip: -1, pose: 'walk', then: 'think', at: 1.6, face: 'think', look: [.6, -.8], t });
} });

SHOTS.push({ start: 5.33, end: 9.35, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .035 });
  bgCard(ctx, t, cam, { top: '#2b3a8c', bot: '#141c52' });
  big(ctx, 'HOW MANY WORDS?', 540, 290, 80, { k: pop(t, 5.78) });
  drawObj(ctx, 'scroll', 380, 800, 440, { sil: true, k: pop(t, 5.99), loop: 'pulse', t });
  qmark(ctx, 740, 600, 200, pop(t, 6.19), t);
  figure(ctx, { x: 820, y: GROUND, s: 420, flip: -1, pose: 'think', then: 'shrug', at: 7.0, face: 'think', look: [.8, -.2], t });
} });

SHOTS.push({ start: 9.35, end: 11.72, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 10.03, 22), cam = drift(t, lt, { y: 940, push: .028 }); cam.x += j[0]; cam.y += j[1];
  bgRoom(ctx, t, cam, { wall: '#e8d5b5', floor: '#8c5830' });
  rays(ctx, 540, 760, 560, t, '#fff3b0', .4 * ramp(t, 10.03, 10.4));
  drawObj(ctx, 'scroll', 540, 800, 520, { tint: SIL, tintAmt: 1 - ramp(t, 10.03, 10.5), loop: 'sway', t });
  if (t > 10.2) sparkles(ctx, 540, 760, 560, t);
  stamp(ctx, '23 WORDS!', 540, 320, 100, { k: ramp(t, 10.03, 10.3) });
  figure(ctx, { x: 180, y: GROUND, s: 400, pose: 'idle', then: 'cheer', at: 10.1, face: 'grin', look: [-.8, -.4], t });
  confetti(ctx, t, 10.3);
} });

SHOTS.push({ start: 11.72, end: 17.43, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 2, push: .012 });
  bgCard(ctx, t, cam, { top: '#1c2859', bot: '#0d1330' });
  drawObj(ctx, 'scroll', 540, 850, 600, { k: pop(t, 12.21), loop: 'float', t });
  label(ctx, 'PABLO RUIZ Y PICASSO...', 540, 340, 54, { k: pop(t, 13.23) });
} });

SHOTS.push({ start: 17.43, end: 23.20, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 960, push: .015 });
  bgMeadow(ctx, t, cam, { sun: [900, 420, 70] });
  drawObj(ctx, 'scroll', 320, 800, 420, { k: pop(t, 18.95), loop: 'sway', t });
  figure(ctx, { x: 780, y: GROUND, s: 440, flip: -1, pose: 'point', then: 'explain', at: 19.4, face: 'wow', look: [.6, -.4], t });
} });

SHOTS.push({ start: 23.20, end: 28.35, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 950, push: .02 });
  bgRoom(ctx, t, cam, { wall: '#d9c29c', floor: '#7a4b27' });
  drawObj(ctx, 'easel', 280, 850, 440, { k: pop(t, 23.67) });
  drawObj(ctx, 'paint-brush', 780, 800, 420, { k: pop(t, 25.48), loop: 'shake', t });
  figure(ctx, { x: 540, y: GROUND, s: 380, pose: 'explain', then: 'facepalm', at: 26.0, face: 'dizzy', look: [0, -.2], t });
} });

SHOTS.push({ start: 28.35, end: 33.10, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 950, push: .02 });
  bgMeadow(ctx, t, cam, { sun: [200, 400, 70] });
  drawObj(ctx, 'palette', 540, 800, 520, { k: pop(t, 29.64), loop: 'float', t });
  big(ctx, 'PICASSO', 540, 320, 100, { k: pop(t, 29.98) });
  figure(ctx, { x: 200, y: GROUND, s: 420, pose: 'cheer', face: 'happy', t });
} });

SHOTS.push({ start: 33.10, end: 38.34, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 950 });
  bgMeadow(ctx, t, cam, { sun: [900, 300, 80] });
  button(ctx, 'Follow', 540, 540, { k: pop(t, 35.09), t });
  label(ctx, 'one new fact every day', 540, 720, 56, { k: pop(t, 35.84) });
  heart(ctx, 200, 420, 90, pop(t, 36.23));
  heart(ctx, 880, 440, 70, pop(t, 36.38));
  figure(ctx, { x: 540, y: GROUND, s: 420, pose: 'wave', then: 'dance', at: 35.1, face: 'grin', t });
  confetti(ctx, t, 35.7);
} });

SFX = [
  ['pop', .36, .35],
  ['pop', 6.19, .35],
  ['boing', 7.0, .4],
  ['stamp', 10.03, .8],
  ['tada', 10.2, .6],
  ['pop', 12.21, .35],
  ['whoosh', 19.4, .3],
  ['boing', 26.0, .4],
  ['pop', 29.98, .35],
  ['sparkle', 30.59, .35],
  ['pop', 35.09, .45],
  ['sparkle', 35.84, .35]
];
