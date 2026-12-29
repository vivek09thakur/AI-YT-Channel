// QWERTY keyboard history reel

// 1 First question: Host walks in shocked, modern keyboard pops in
SHOTS.push({ start: 0, end: 3.8, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 940, push: .025 });
  bgRoom(ctx, t, cam, { wall: '#e8ecf8', floor: '#50597b' });
  big(ctx, 'SLOWER?', 540, 290, 96, { k: pop(t, 0.36) });
  drawObj(ctx, 'keyboard', 350, 720, 480, { k: pop(t, 1.23), loop: 'float', t });
  figure(ctx, {
    x: kf(t, [[0, 1150], [1.5, 820, easeOut]]),
    y: GROUND,
    s: 420,
    flip: -1,
    pose: 'walk',
    then: 'scared',
    at: 1.8,
    face: t < 1.8 ? 'think' : 'worried',
    look: [-0.6, -0.3],
    t
  });
} });

// 2 Second question: Why scrambled? Silhouette of the typewriter appears with question mark
SHOTS.push({ start: 3.8, end: 7.1, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .03 });
  bgCard(ctx, t, cam, { top: '#2c3e50', bot: '#1a252f' });
  big(ctx, 'WHY SCRAMBLED?', 540, 290, 80, { k: pop(t, 4.22), fill: '#fff' });
  drawObj(ctx, 'typewriter', 360, 760, 480, { sil: true, k: pop(t, 4.64), loop: 'pulse', t });
  qmark(ctx, 600, 560, 200, pop(t, 5.22), t);
  figure(ctx, {
    x: 840,
    y: GROUND,
    s: 430,
    flip: -1,
    pose: 'think',
    then: 'shrug',
    at: 5.7,
    face: t < 5.7 ? 'think' : 'wow',
    look: [-0.8, -0.3],
    t
  });
} });

// 3 The Answer: Old typewriters! Silhouette regains full colors, stamp slams, host cheers
SHOTS.push({ start: 7.1, end: 9.6, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 8.37, 24);
  const cam = drift(t, lt, { y: 940, push: .03 });
  cam.x += j[0]; cam.y += j[1];
  bgMeadow(ctx, t, cam, { sun: [200, 480, 60], clouds: false });
  rays(ctx, 360, 750, 520, t, '#ffd23a', 0.45 * ramp(t, 8.14, 8.6));
  drawObj(ctx, 'typewriter', 360, 750, 500, {
    tint: SIL,
    tintAmt: 1 - ramp(t, 8.14, 8.5),
    k: 1,
    loop: t > 8.37 ? 'shake' : 'none',
    t
  });
  if (t > 8.37) sparkles(ctx, 360, 750, 460, t);
  stamp(ctx, 'TYPEWRITERS!', 540, 340, 96, { k: ramp(t, 8.37, 8.65), col: '#e0392f' });
  figure(ctx, {
    x: 840,
    y: GROUND,
    s: 420,
    flip: -1,
    pose: 'idle',
    then: 'cheer',
    at: 8.37,
    face: 'grin',
    look: [-0.7, -0.4],
    t
  });
  confetti(ctx, t, 8.45);
} });

// 4 Explanation part 1: Typing fast in ABC caused mechanical jams
SHOTS.push({ start: 9.6, end: 14.4, tr: 'whip', draw(ctx, lt, t) {
  const isJammed = t > 10.61;
  const cam = drift(t, lt, { y: 920, push: .02 });
  if (isJammed) {
    const shakeHit = jolt(t, 10.61, 20);
    cam.x += shakeHit[0]; cam.y += shakeHit[1];
  }
  bgRoom(ctx, t, cam, { wall: '#edd9b9', floor: '#9c5b2d' });
  big(ctx, isJammed ? 'JAMMED!' : 'ABC ORDER', 540, 290, 92, {
    k: isJammed ? pop(t, 10.61) : pop(t, 9.8),
    fill: isJammed ? '#e0392f' : '#ffd23a'
  });
  drawObj(ctx, 'typewriter', 380, 770, 480, {
    loop: isJammed ? 'shake' : 'none',
    t
  });
  if (isJammed && t < 11.2) burst(ctx, 380, 680, 160 * easeOut((t - 10.61) / 0.4), 10, '#ff3b30');
  if (isJammed) puff(ctx, 380, 640, 50, t, '#e0d8cb', 4, ramp(t, 10.65, 11.0) * (1 - ramp(t, 13.0, 14.0)));
  figure(ctx, {
    x: 820,
    y: GROUND,
    s: 420,
    flip: -1,
    pose: 'explain',
    then: 'scared',
    at: 10.61,
    face: isJammed ? 'worried' : 'think',
    look: [-0.8, -0.3],
    t
  });
} });

// 5 Explanation part 2 (NO FIGURE): Diagram showing letters spreading apart to slow down typists
SHOTS.push({ start: 14.4, end: 18.9, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 800, push: .015 });
  bgCard(ctx, t, cam, { top: '#1e293b', bot: '#0f172a' });
  big(ctx, 'SPREAD OUT', 540, 310, 88, { k: pop(t, 14.72) });

  const spread = ease(ramp(t, 15.24, 16.5));
  const lx = lerp(480, 260, spread);
  const rx = lerp(600, 820, spread);

  // Key T
  rrect(ctx, lx - 80, 640 - 80, 160, 160, 24);
  fillStroke(ctx, '#334155', 8, '#f8fafc');
  text(ctx, 'T', lx, 640, 90, '#f8fafc');

  // Key H
  rrect(ctx, rx - 80, 640 - 80, 160, 160, 24);
  fillStroke(ctx, '#334155', 8, '#f8fafc');
  text(ctx, 'H', rx, 640, 90, '#f8fafc');

  arrow(ctx, 490, 640, lx + 95, 640, { k: spread, col: '#38bdf8' });
  arrow(ctx, 590, 640, rx - 95, 640, { k: spread, col: '#38bdf8' });

  if (spread > 0.8) {
    label(ctx, 'SEPARATED PAIRS', 540, 860, 60, { k: pop(t, 16.38) });
    label(ctx, 'TO PREVENT CLASHING', 540, 940, 48, { k: pop(t, 17.2) });
  }
} });

// 6 Explanation part 3: Modern keyboards kept the layout even without jams (gears safely at center-left x 320, host at x 820)
SHOTS.push({ start: 18.9, end: 23.3, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 920, push: .02 });
  bgCard(ctx, t, cam, { top: '#312e81', bot: '#1e1b4b' });
  big(ctx, 'QWERTY STUCK!', 540, 300, 84, { k: pop(t, 19.31) });
  drawObj(ctx, 'gears', 320, 750, 400, { k: pop(t, 21.2), loop: 'spin', t });
  cross(ctx, 320, 750, 120, pop(t, 21.75));
  figure(ctx, {
    x: 820,
    y: GROUND,
    s: 410,
    flip: -1,
    pose: 'shrug',
    face: 'smirk',
    look: [-0.6, -0.2],
    t
  });
} });

// 7 Outro: Subscribe and follow button, host dances
SHOTS.push({ start: 23.3, end: 28.77, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 950 });
  bgMeadow(ctx, t, cam, { sun: [880, 320, 75] });
  button(ctx, 'Follow', 540, 520, { k: pop(t, 25.51), t });
  label(ctx, 'more fun facts daily!', 540, 700, 56, { k: pop(t, 26.26) });
  heart(ctx, 210, 420, 88, pop(t, 26.65));
  heart(ctx, 870, 430, 80, pop(t, 26.8));
  figure(ctx, {
    x: 540,
    y: GROUND,
    s: 420,
    pose: 'wave',
    then: 'dance',
    at: 25.51,
    face: 'grin',
    t
  });
  confetti(ctx, t, 26.14);
} });

SFX = [
  ['pop', 0.36, 0.35],
  ['pop', 1.23, 0.35],
  ['pop', 4.22, 0.35],
  ['boing', 5.22, 0.4],
  ['stamp', 8.37, 0.8],
  ['tada', 8.5, 0.6],
  ['pop', 9.8, 0.35],
  ['thud', 10.61, 0.75],
  ['whoosh', 15.24, 0.35],
  ['ding', 16.38, 0.45],
  ['pop', 19.31, 0.35],
  ['pop', 21.75, 0.4],
  ['pop', 25.51, 0.45],
  ['sparkle', 26.26, 0.4]
];
