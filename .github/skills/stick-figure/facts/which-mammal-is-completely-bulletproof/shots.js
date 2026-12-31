SHOTS.push({ start: 0, end: 3.03, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 930, push: .03 });
  bgMeadow(ctx, t, cam, { sun: [900, 520, 70] });
  big(ctx, 'NATURAL ARMOR?', 540, 300, 88, { k: pop(t, .36) });
  figure(ctx, { x: 770, y: GROUND, s: 430, flip: -1, pose: 'walk', then: 'think', at: 1.6, face: 'think', look: [.6, -.8], t });
} });

SHOTS.push({ start: 3.03, end: 6.48, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .035 });
  bgDesert(ctx, t, cam);
  big(ctx, 'TOUGH SHELL?', 540, 290, 84, { k: pop(t, 3.25) });
  drawObj(ctx, 'armadillo', 420, 880, 420, { sil: true, k: pop(t, 3.45), loop: 'pulse', t });
  qmark(ctx, 700, 560, 200, pop(t, 5.18), t);
  figure(ctx, { x: 850, y: GROUND, s: 420, flip: -1, pose: 'think', then: 'shrug', at: 5.1, face: 'think', look: [.8, -.2], t });
} });

SHOTS.push({ start: 6.48, end: 8.13, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 6.86, 22), cam = drift(t, lt, { y: 940, push: .028 }); cam.x += j[0]; cam.y += j[1];
  bgDesert(ctx, t, cam);
  rays(ctx, 540, 760, 560, t, '#fff3b0', .4 * ramp(t, 6.86, 7.2));
  drawObj(ctx, 'armadillo', 540, 880, 460, { k: ramp(t, 6.86, 7.1), loop: 'shake', t });
  if (t > 7.0) sparkles(ctx, 540, 760, 460, t);
  stamp(ctx, 'ARMADILLO!', 540, 340, 100, { k: ramp(t, 6.86, 7.1) });
  figure(ctx, { x: 850, y: GROUND, s: 400, flip: -1, pose: 'cheer', face: 'grin', t });
  confetti(ctx, t, 7.0);
} });

SHOTS.push({ start: 8.13, end: 14.51, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 2, push: .012 });
  bgCard(ctx, t, cam);
  drawObj(ctx, 'armadillo', 300, 880, 400, { k: pop(t, 8.32), loop: 'sway', t });
  label(ctx, 'KERATIN', 780, 620, 72, { k: pop(t, 10.45) });
  drawObj(ctx, 'fingernail', 780, 920, 420, { k: pop(t, 11.43) });
} });

SHOTS.push({ start: 14.51, end: 18.2, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 960, push: .015 });
  bgMeadow(ctx, t, cam, { sun: [900, 420, 70], clouds: false });
  drawObj(ctx, 'armadillo', 540, 880, 440, { k: pop(t, 14.7), loop: 'float', t });
  figure(ctx, { x: 200, y: GROUND, s: 440, pose: 'point', face: 'happy', t });
} });

SHOTS.push({ start: 18.2, end: 23.67, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 21.5, 25), cam = drift(t, lt, { amp: 3, push: .01 }); cam.x += j[0]; cam.y += j[1];
  bgCard(ctx, t, cam, { top: '#16224d', bot: '#0b1230' });
  drawObj(ctx, 'armadillo', 300, 900, 400, { k: pop(t, 19.18), loop: 'shake', t });
  drawObj(ctx, 'bullet', kf(t, [[21.1, 150], [21.5, 780]]), 900, 420, { k: pop(t, 21.1), rot: -.5 });
  if (t > 21.5) {
    drawObj(ctx, 'bullet', kf(t, [[21.5, 780], [22.2, 980]]), kf(t, [[21.5, 900], [22.2, 500]]), 420, { rot: 1.2 });
    sparkles(ctx, 300, 900, 200, t, 4);
  }
} });

SHOTS.push({ start: 23.67, end: 28.91, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 950 });
  bgMeadow(ctx, t, cam, { sun: [900, 300, 80] });
  button(ctx, 'Follow', 540, 540, { k: pop(t, 25.66), t });
  label(ctx, 'one new fact every day', 540, 720, 56, { k: pop(t, 26.4) });
  heart(ctx, 200, 420, 90, pop(t, 26.8)); heart(ctx, 880, 440, 70, pop(t, 26.94));
  figure(ctx, { x: 540, y: GROUND, s: 420, pose: 'wave', then: 'dance', at: 25.6, face: 'grin', t });
  confetti(ctx, t, 26.4);
} });

SFX = [
  ['pop', .36, .35], ['pop', 3.25, .35], ['boing', 5.18, .4],
  ['stamp', 6.86, .8], ['tada', 7.0, .6], ['pop', 8.32, .35], ['pop', 10.45, .35],
  ['pop', 14.7, .35], ['pop', 19.18, .35], ['whoosh', 21.1, .4], ['thud', 21.5, .7],
  ['pop', 25.66, .45], ['sparkle', 26.4, .35]
];
