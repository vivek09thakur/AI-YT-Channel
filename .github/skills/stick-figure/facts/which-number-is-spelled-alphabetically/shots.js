// "Which Number Is Spelled Alphabetically?" : 31.53s total, 8 shots

// 1. First question: host walks in, wondering about letter orders
SHOTS.push({ start: 0, end: 4.40, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 930, push: .03 });
  bgRoom(ctx, t, cam, { wall: '#e8d5b5', floor: '#9c6b30' });
  big(ctx, 'WORD ORDER?', 540, 300, 88, { k: pop(t, .36) });
  drawObj(ctx, 'alphabet-chart', 740, 720, 380, { k: pop(t, .8) });
  figure(ctx, { x: kf(t, [[0, 1190], [1.6, 320, easeOut]]), y: GROUND, s: 430, pose: 'walk', then: 'think', at: 1.6, face: t < 1.6 ? 'happy' : 'think', look: [-.6, -.8], t });
} });

// 2. Second question: pointing at the alphabet chart, wondering which number (silhouette of mystery block, no answer)
SHOTS.push({ start: 4.40, end: 8.18, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .025 });
  bgRoom(ctx, t, cam, { wall: '#d8c4a0', floor: '#8c5b20' });
  big(ctx, 'WHICH NUMBER?', 540, 290, 80, { k: pop(t, 4.85) });
  drawObj(ctx, 'mystery-block', 340, 760, 420, { sil: true, k: pop(t, 5.0) });
  qmark(ctx, 760, 640, 220, pop(t, 6.68), t);
  figure(ctx, { x: 820, y: GROUND, s: 420, flip: -1, pose: 'point', then: 'shrug', at: 6.6, face: 'wow', look: [.6, -.2], t });
} });

// 3. The answer: FORTY! (silhouette turns into colored block, host moved to side)
SHOTS.push({ start: 8.18, end: 9.47, tr: 'cut', draw(ctx, lt, t) {
  const j = jolt(t, 8.18, 25), cam = drift(t, lt, { y: 940, push: .03 }); cam.x += j[0]; cam.y += j[1];
  bgCard(ctx, t, cam, { top: '#2b5cb8', bot: '#143678' });
  rays(ctx, 300, 760, 560, t, '#ffd23a', .4 * ramp(t, 8.18, 8.4));
  const amt = 1 - ramp(t, 8.18, 8.46);
  drawObj(ctx, 'mystery-block', 300, 760, 440, { tint: SIL, tintAmt: amt });
  stamp(ctx, 'FORTY!', 540, 320, 130, { k: ramp(t, 8.18, 8.46) });
  figure(ctx, { x: 840, y: GROUND, s: 420, flip: -1, pose: 'cheer', face: 'grin', t });
  confetti(ctx, t, 8.3);
} });

// 4. Explanation: F-O-R-T-Y blocks arranged alphabetically (no figure, object alone)
SHOTS.push({ start: 9.47, end: 15.52, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 2, push: .01 });
  bgCard(ctx, t, cam, { top: '#1c315e', bot: '#0d1833' });
  big(ctx, 'F - O - R - T - Y', 540, 250, 76, { k: pop(t, 9.94) });
  const letters = ['F', 'O', 'R', 'T', 'Y'];
  letters.forEach((l, i) => {
    const k = pop(t, 11.0 + i * .15);
    drawObj(ctx, 'mystery-block', 200 + i * 170, 720, 150, { k });
    text(ctx, l, 200 + i * 170, 830, 70, '#ffd23a', INK, 8, 'Poppins', 700, 'center');
  });
} });

// 5. Reverse alphabetical order: ONE (blocks placed higher, text below them)
SHOTS.push({ start: 15.52, end: 22.01, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 2, push: .012 });
  bgCard(ctx, t, cam, { top: '#5a225a', bot: '#2e112e' });
  big(ctx, 'REVERSE SIDE', 540, 240, 76, { k: pop(t, 15.97) });
  const letters = ['O', 'N', 'E'];
  letters.forEach((l, i) => {
    const k = pop(t, 17.5 + i * .15);
    drawObj(ctx, 'mystery-block', 240 + i * 280, 560, 180, { k });
    text(ctx, l, 240 + i * 280, 760, 80, '#ffd23a', INK, 10, 'Poppins', 700, 'center');
  });
  figure(ctx, { x: 860, y: GROUND, s: 380, flip: -1, pose: 'think', face: 'smirk', t });
} });

// 6. Every other number scrambles (box and text separated vertically)
SHOTS.push({ start: 22.01, end: 26.28, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 3, push: .015 });
  bgCard(ctx, t, cam, { top: '#284e3d', bot: '#12261d' });
  big(ctx, 'SCRAMBLED', 540, 220, 80, { k: pop(t, 22.01) });
  const words = ['THREE', 'SEVEN', 'EIGHT', 'NINE'];
  const w = words[Math.floor(t * 1.5) % words.length];
  drawObj(ctx, 'scrambled-box', 540, 580, 360, { k: pop(t, 22.5), loop: 'shake', t });
  text(ctx, w, 540, 880, 85, '#ffd23a', INK, 12);
  figure(ctx, { x: 220, y: GROUND, s: 380, pose: 'shrug', face: 'dizzy', t });
} });

// 7. Follow shot
SHOTS.push({ start: 26.28, end: 31.53, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 950 });
  bgMeadow(ctx, t, cam, { sun: [900, 300, 80] });
  button(ctx, 'Follow', 540, 540, { k: pop(t, 28.27), t });
  label(ctx, 'one new fact every day', 540, 720, 56, { k: pop(t, 29.02) });
  heart(ctx, 200, 420, 90, pop(t, 29.41));
  heart(ctx, 880, 440, 70, pop(t, 29.56));
  figure(ctx, { x: 540, y: GROUND, s: 420, pose: 'wave', then: 'dance', at: 28.2, face: 'grin', t });
  confetti(ctx, t, 29.0);
} });

SFX = [
  ['pop', .36, .35],
  ['pop', 4.85, .35],
  ['boing', 6.68, .4],
  ['stamp', 8.18, .8],
  ['tada', 8.3, .6],
  ['pop', 9.94, .35],
  ['pop', 15.97, .35],
  ['pop', 22.01, .35],
  ['pop', 28.27, .45],
  ['sparkle', 29.0, .35]
];
