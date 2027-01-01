// "Which instrument has the most strings?"
// Total duration: 31.25s

// Shot 1 (0.00 - 3.70): Intro hook - host walks in, wondering about the grand piano
SHOTS.push({ start: 0, end: 3.70, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 920, push: .025 });
  bgRoom(ctx, t, cam, { wall: '#e8dbce', floor: '#7d5236' });
  big(ctx, 'EVER WONDERED?', 540, 290, 84, { k: pop(t, 0.37) });
  drawObj(ctx, 'grand-piano', 360, 780, 480, { sil: true, k: pop(t, 1.32), loop: 'pulse', t });
  figure(ctx, {
    x: kf(t, [[0, 1100], [1.4, 820, easeOut]]),
    y: GROUND,
    s: 430,
    flip: -1,
    pose: 'walk',
    then: 'think',
    at: 1.4,
    face: t < 1.4 ? 'happy' : 'think',
    look: [-0.6, -0.4],
    t
  });
} });

// Shot 2 (3.70 - 6.40): Second question - which instrument has the most strings?
SHOTS.push({ start: 3.70, end: 6.40, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .03 });
  bgCard(ctx, t, cam, { top: '#2e1c4e', bot: '#150c26' });
  big(ctx, 'WHICH ONE?', 540, 280, 88, { k: pop(t, 3.85), fill: '#ffd23a' });
  drawObj(ctx, 'grand-piano', 350, 750, 480, { sil: true, k: 1, loop: 'pulse', t });
  qmark(ctx, 680, 560, 190, pop(t, 4.47), t);
  figure(ctx, {
    x: 850,
    y: GROUND,
    s: 420,
    flip: -1,
    pose: 'think',
    then: 'shrug',
    at: 5.2,
    face: t < 5.2 ? 'think' : 'worried',
    look: [-0.5, -0.3],
    t
  });
} });

// Shot 3 (6.40 - 8.10): The Answer reveal! "It is the piano!"
SHOTS.push({ start: 6.40, end: 8.10, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 6.98, 24);
  const cam = drift(t, lt, { y: 920, push: .03 });
  cam.x += j[0]; cam.y += j[1];
  bgRoom(ctx, t, cam, { wall: '#fceade', floor: '#8a5a3a' });
  rays(ctx, 360, 750, 520, t, '#ffe27a', 0.5 * ramp(t, 6.72, 7.1));
  drawObj(ctx, 'grand-piano', 360, 750, 500, {
    tint: SIL,
    tintAmt: 1 - ramp(t, 6.72, 7.0),
    loop: t > 6.98 ? 'shake' : 'none',
    t
  });
  if (t > 6.98) sparkles(ctx, 360, 750, 480, t);
  stamp(ctx, 'THE PIANO!', 540, 310, 102, { k: ramp(t, 6.87, 7.15), col: '#e0392f' });
  figure(ctx, {
    x: 840,
    y: GROUND,
    s: 420,
    flip: -1,
    pose: 'idle',
    then: 'cheer',
    at: 6.98,
    face: t < 6.98 ? 'happy' : 'grin',
    t
  });
  confetti(ctx, t, 7.05);
} });

// Shot 4 (8.10 - 11.20): Explanation 1 - Grand piano interior, 230+ strings count
SHOTS.push({ start: 8.10, end: 11.20, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 910, push: .025 });
  bgRoom(ctx, t, cam, { wall: '#e8dbce', floor: '#7d5236' });
  big(ctx, 'STRINGS INSIDE', 540, 280, 76, { k: pop(t, 8.2), fill: '#ffd23a' });
  drawObj(ctx, 'piano-interior', 380, 740, 520, { k: pop(t, 8.64), loop: 'float', t });
  if (t >= 10.10) {
    const v = Math.round(lerp(0, 230, ramp(t, 10.10, 11.0)));
    counter(ctx, v, 780, 550, 96, { prefix: '+', suffix: '' });
    label(ctx, 'STRINGS', 780, 630, 48, { k: pop(t, 10.52) });
  }
  figure(ctx, {
    x: 820,
    y: GROUND,
    s: 410,
    flip: -1,
    pose: 'point',
    face: 'wow',
    look: [-0.6, -0.4],
    t
  });
} });

// Shot 5 (11.20 - 14.70): Detailed look at the harp frame and stretched strings
SHOTS.push({ start: 11.20, end: 14.70, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 800, push: .018, z: 1.05 });
  bgCard(ctx, t, cam, { top: '#1c2940', bot: '#0c1220' });
  big(ctx, '230+ STEEL STRINGS', 540, 290, 72, { k: pop(t, 11.3), fill: '#fff' });
  drawObj(ctx, 'piano-interior', 540, 720, 520, { k: 1, loop: 'float', t });
  ruler(ctx, 280, 480, 450, { k: ramp(t, 12.12, 12.8) });
  label(ctx, 'TIGHTLY STRETCHED', 540, 390, 46, { k: pop(t, 12.52), fill: '#ffd23a' });
  arrow(ctx, 350, 950, 430, 840, { k: ramp(t, 13.0, 13.5), w: 10 });
  label(ctx, 'CAST IRON FRAME', 350, 990, 38, { k: pop(t, 13.46) });
} });

// Shot 6 (14.70 - 20.00): Three strings per note mechanism (Diagram shot with piano hammer)
SHOTS.push({ start: 14.70, end: 20.00, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 920, push: .022 });
  bgCard(ctx, t, cam, { top: '#213a52', bot: '#101c2b' });
  big(ctx, '3 STRINGS PER NOTE', 540, 270, 72, { k: pop(t, 14.8), fill: '#ffd23a' });
  drawObj(ctx, 'piano-hammer', 360, 760, 480, { k: pop(t, 15.3), loop: 'sway', t });
  if (t > 18.2) {
    const sw = (t - 18.2) * 3;
    circle(ctx, 360, 680, 90 + (sw % 1.2) * 120);
    ctx.lineWidth = 8 * Math.max(0, 1 - (sw % 1.2));
    ctx.strokeStyle = '#ffd23a';
    ctx.stroke();
    sparkles(ctx, 360, 680, 360, t, 5);
  }
  figure(ctx, {
    x: 820,
    y: GROUND,
    s: 410,
    flip: -1,
    pose: 'explain',
    face: 'happy',
    look: [-0.6, -0.3],
    t
  });
  if (t > 17.8) {
    label(ctx, 'RICH HARMONICS', 540, 400, 52, { k: pop(t, 18.24), fill: '#fff' });
  }
} });

// Shot 7 (20.00 - 23.00): Immense tension buildup!
SHOTS.push({ start: 20.00, end: 23.00, tr: 'cut', draw(ctx, lt, t) {
  const j = jolt(t, 21.59, 14);
  const cam = drift(t, lt, { y: 930, push: .03 });
  cam.x += j[0]; cam.y += j[1];
  bgCard(ctx, t, cam, { top: '#4a1515', bot: '#1e0707' });
  big(ctx, 'IMMENSE TENSION', 540, 280, 76, { k: pop(t, 20.21), fill: '#ff6b6b' });
  drawObj(ctx, 'piano-interior', 380, 760, 480, { loop: 'shake', t });
  arrow(ctx, 360, 640, 180, 640, { k: ramp(t, 20.8, 21.4), col: '#ff4d4d', w: 14 });
  arrow(ctx, 360, 860, 560, 860, { k: ramp(t, 20.8, 21.4), col: '#ff4d4d', w: 14 });
  figure(ctx, {
    x: 820,
    y: GROUND,
    s: 420,
    flip: -1,
    pose: 'scared',
    face: 'worried',
    t
  });
} });

// Shot 8 (23.00 - 26.00): "20 TONS OF PULLING FORCE"
SHOTS.push({ start: 23.00, end: 26.00, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 23.42, 28);
  const cam = drift(t, lt, { y: 920, push: .035 });
  cam.x += j[0]; cam.y += j[1];
  bgCard(ctx, t, cam, { top: '#1c2238', bot: '#0d101c' });
  stamp(ctx, '20 TONS!', 540, 290, 108, { k: ramp(t, 23.32, 23.65), col: '#e0392f' });
  drawObj(ctx, 'weight-ton', 350, 750, 480, { k: pop(t, 23.42), loop: 'pulse', t });
  if (t > 23.42 && t < 23.8) {
    burst(ctx, 350, 930, 210 * easeOut((t - 23.42) / .35), 12);
  }
  label(ctx, 'TOTAL FORCE', 350, 1020, 48, { k: pop(t, 24.19) });
  figure(ctx, {
    x: 820,
    y: GROUND,
    s: 420,
    flip: -1,
    pose: 'facepalm',
    face: 'wow',
    look: [-0.7, -0.2],
    t
  });
} });

// Shot 9 (26.00 - 31.25): Follow call to action
SHOTS.push({ start: 26.00, end: 31.25, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 940, push: .02 });
  bgMeadow(ctx, t, cam, { sun: [880, 320, 75] });
  button(ctx, 'Follow', 540, 510, { k: pop(t, 27.99), t });
  label(ctx, 'SUBSCRIBE FOR MORE', 540, 680, 48, { k: pop(t, 28.74) });
  heart(ctx, 210, 430, 84, pop(t, 29.13));
  heart(ctx, 870, 450, 76, pop(t, 29.28));
  heart(ctx, 240, 890, 64, pop(t, 29.5));
  figure(ctx, {
    x: 540,
    y: GROUND,
    s: 430,
    pose: 'wave',
    then: 'dance',
    at: 28.2,
    face: 'grin',
    t
  });
  confetti(ctx, t, 28.7);
} });

// Sound effects map
SFX = [
  ['pop', 0.37, 0.35],
  ['pop', 1.32, 0.3],
  ['boing', 5.2, 0.35],
  ['stamp', 6.98, 0.8],
  ['tada', 7.15, 0.6],
  ['pop', 8.64, 0.35],
  ['riser', 10.10, 0.35],
  ['ding', 11.0, 0.45],
  ['whoosh', 12.12, 0.3],
  ['pop', 15.3, 0.35],
  ['sparkle', 18.24, 0.4],
  ['boing', 20.81, 0.4],
  ['thud', 23.42, 0.75],
  ['pop', 27.99, 0.45],
  ['sparkle', 28.74, 0.35]
];
