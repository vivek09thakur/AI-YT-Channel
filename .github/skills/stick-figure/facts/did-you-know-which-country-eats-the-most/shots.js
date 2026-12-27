// "Which country eats the most chocolate?" fact reel: intro questions, Switzerland answer, twenty pounds explanation, cow fact, follow.

const CHOCOLATE_STACK = (() => {
  const R = rng(42), pts = [];
  for (let i = 0; i < 40; i++) {
    pts.push([ -200 + R() * 400, -100 + R() * 200, R() * 0.4 - 0.2 ]);
  }
  return pts;
})();

// 1 first question: chocolate bar disappears
SHOTS.push({ start: 0, end: 4.12, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 930, push: .03 });
  bgMeadow(ctx, t, cam, { sun: [900, 520, 70] });
  big(ctx, 'EVER NOTICED?', 540, 300, 88, { k: pop(t, .36) });
  drawObj(ctx, 'chocolate-bar', 540, 720, kf(t, [[0, 480], [2.33, 480], [3.51, 10, easeIn]]), { loop: 'float', t, alpha: kf(t, [[3.2, 1], [3.51, 0]]) });
  figure(ctx, { x: 200, y: GROUND, s: 430, pose: 'walk', then: 'think', at: 1.6, face: 'think', look: [.6, -.8], t });
} });

// 2 second question: guess the nation with silhouette (no answer hints, separated qmark)
SHOTS.push({ start: 4.12, end: 8.75, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .03 });
  bgCard(ctx, t, cam, { top: '#5c2c16', bot: '#3a180b' });
  big(ctx, 'CAN YOU GUESS?', 540, 290, 84, { k: pop(t, 4.26), fill: '#ffd23a' });
  drawObj(ctx, 'switzerland-map', 350, 780, 440, { sil: true, k: pop(t, 4.84), loop: 'pulse', t });
  qmark(ctx, 750, 780, 200, pop(t, 8.05), t);
  figure(ctx, { x: 850, y: GROUND, s: 420, flip: -1, pose: 'think', then: 'shrug', at: 7.5, face: 'think', look: [.8, -.2], t });
} });

// 3 the answer: Switzerland stamp and map reveal
SHOTS.push({ start: 8.75, end: 11.1, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 8.92, 22), cam = drift(t, lt, { y: 940, push: .028 }); cam.x += j[0]; cam.y += j[1];
  bgMeadow(ctx, t, cam, { sun: [170, 560, 60], clouds: false });
  rays(ctx, 540, 760, 560, t, '#fff3b0', .4 * ramp(t, 8.92, 9.4));
  drawObj(ctx, 'switzerland-map', 540, 780, 520, { tint: SIL, tintAmt: 1 - ramp(t, 8.92, 9.5), k: pop(t, 8.92) });
  if (t > 9.3) sparkles(ctx, 540, 760, 460, t);
  stamp(ctx, 'SWITZERLAND!', 540, 310, 95, { k: ramp(t, 8.92, 9.2) });
  figure(ctx, { x: 180, y: GROUND, s: 400, pose: 'idle', then: 'cheer', at: 9.0, face: 'grin', look: [-.8, -.4], t });
  confetti(ctx, t, 9.2);
} });

// 4 explanation: twenty pounds per person
SHOTS.push({ start: 11.1, end: 15.5, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 2, push: .012 });
  bgCard(ctx, t, cam, { top: '#4a2511', bot: '#261208' });
  drawObj(ctx, 'chocolate-pile', 540, 900, 520, { k: pop(t, 11.27), loop: 'sway', t });
  counter(ctx, Math.round(lerp(0, 20, ramp(t, 12.5, 14.2))), 540, 340, 140, { k: pop(t, 11.88), suffix: ' LB' });
  label(ctx, 'PER PERSON ANNUALLY', 540, 470, 52, { k: pop(t, 13.5) });
} });

// 5 one hundred individual bars (bars on left, host on right, no head overlap)
SHOTS.push({ start: 15.5, end: 21.1, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .02 });
  bgMeadow(ctx, t, cam, { sun: [900, 420, 70], clouds: false });
  big(ctx, '100 BARS EACH', 540, 280, 80, { k: pop(t, 15.66) });
  for (let i = 0; i < 9; i++) {
    drawObj(ctx, 'chocolate-bar', 180 + (i % 3) * 160, 620 + Math.floor(i / 3) * 180, 130, { k: pop(t, 16.5 + i * .05) });
  }
  figure(ctx, { x: 820, y: GROUND, s: 420, flip: -1, pose: 'explain', face: 'wow', t });
} });
 
// 6 Swiss cows eat chocolate byproduct
SHOTS.push({ start: 21.1, end: 26.6, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .015 });
  bgMeadow(ctx, t, cam, { sun: [150, 500, 60] });
  big(ctx, 'HAPPY COWS', 540, 280, 80, { k: pop(t, 21.25) });
  drawObj(ctx, 'swiss-cow', 540, 820, 560, { k: pop(t, 21.58), loop: 'sway', t });
  drawObj(ctx, 'chocolate-bar', 320, 950, 120, { k: pop(t, 23.5), rot: .4 });
  figure(ctx, { x: 850, y: GROUND, s: 400, flip: -1, pose: 'point', face: 'happy', t });
} });

// 7 follow and subscribe
SHOTS.push({ start: 26.6, end: 32.05, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 950 });
  bgMeadow(ctx, t, cam, { sun: [900, 300, 80] });
  button(ctx, 'Follow', 540, 540, { k: pop(t, 28.79), t });
  label(ctx, 'one new fact every day', 540, 720, 56, { k: pop(t, 29.54) });
  heart(ctx, 200, 420, 90, pop(t, 29.93)); heart(ctx, 880, 440, 70, pop(t, 30.08));
  figure(ctx, { x: 540, y: GROUND, s: 420, pose: 'wave', then: 'dance', at: 28.5, face: 'grin', t });
  confetti(ctx, t, 29.4);
} });

SFX = [
  ['pop', .36, .35], ['whoosh', 2.33, .3], ['pop', 4.26, .35], ['boing', 8.05, .4],
  ['stamp', 8.92, .8], ['tada', 9.2, .6], ['pop', 11.27, .35], ['riser', 12.5, .35],
  ['pop', 15.66, .35], ['pop', 21.25, .35], ['pop', 28.79, .45], ['sparkle', 29.4, .35]
];
