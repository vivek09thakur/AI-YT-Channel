// 1 Intro question: host introduces India's colorful cities
SHOTS.push({ start: 0, end: 3.1, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 940, push: .025 });
  bgDesert(ctx, t, cam, { sun: [880, 480, 75] });
  big(ctx, 'DID YOU KNOW?', 540, 310, 84, { k: pop(t, 0.25) });
  drawObj(ctx, 'india-map', 320, 750, 440, { loop: 'float', t, k: pop(t, 0.94) });
  figure(ctx, { x: 790, y: GROUND, s: 420, flip: -1, pose: 'walk', then: 'point', at: 1.2, face: 'happy', look: [-0.6, -0.6], t });
} });

// 2 Guess the city: palace silhouette mystery & shrug
SHOTS.push({ start: 3.1, end: 6.8, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .03 });
  bgCard(ctx, t, cam, { top: '#4a2545', bot: '#210d24' });
  big(ctx, 'PINK CITY?', 540, 290, 86, { k: pop(t, 3.4), fill: '#ff85b3' });
  drawObj(ctx, 'hawa-mahal', 370, 780, 480, { sil: true, k: pop(t, 3.8), loop: 'pulse', t });
  qmark(ctx, 640, 560, 190, pop(t, 4.5), t);
  figure(ctx, { x: 820, y: GROUND, s: 430, flip: -1, pose: 'think', then: 'shrug', at: 5.1, face: 'think', look: [-0.7, -0.5], t });
} });

// 3 The answer reveal: Jaipur reveals in bright terracotta-pink!
SHOTS.push({ start: 6.8, end: 8.3, tr: 'cut', draw(ctx, lt, t) {
  const j = jolt(t, 7.3, 24);
  const cam = drift(t, lt, { y: 920, push: .02 });
  cam.x += j[0]; cam.y += j[1];
  bgDesert(ctx, t, cam, { sun: [160, 460, 65] });
  rays(ctx, 380, 750, 520, t, '#ffbad2', 0.5 * ramp(t, 7.2, 7.6));
  drawObj(ctx, 'hawa-mahal', 380, 770, 500, {
    tint: SIL,
    tintAmt: 1 - ramp(t, 7.15, 7.45),
    k: pop(t, 6.9),
    loop: 'pulse',
    t
  });
  if (t > 7.3) sparkles(ctx, 380, 750, 500, t);
  stamp(ctx, 'JAIPUR!', 540, 340, 115, { k: ramp(t, 7.28, 7.55), col: '#e83e6d' });
  figure(ctx, { x: 830, y: GROUND, s: 420, flip: -1, pose: 'cheer', face: 'grin', look: [-0.6, -0.5], t });
  confetti(ctx, t, 7.35);
} });

// 4 History 1876: Painting the palace pink for Prince of Wales
SHOTS.push({ start: 8.3, end: 11.2, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 940, push: .02 });
  bgRoom(ctx, t, cam, { wall: '#fae3c3', floor: '#c98a53' });
  big(ctx, '1876', 540, 300, 110, { k: pop(t, 10.5), fill: '#ff6f91' });
  label(ctx, 'ROYAL WELCOME', 540, 410, 50, { k: pop(t, 10.9) });
  drawObj(ctx, 'paint-roller', 340, 770, 440, { loop: 'sway', t, k: pop(t, 8.8) });
  figure(ctx, { x: 780, y: GROUND, s: 420, flip: -1, pose: 'explain', face: 'happy', look: [-0.8, -0.4], t });
} });

// 5 Welcome the Prince: Royal crown & British royal visit
SHOTS.push({ start: 11.2, end: 13.8, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { push: .025 });
  bgCard(ctx, t, cam, { top: '#2c1e4a', bot: '#150d26' });
  big(ctx, 'PRINCE OF WALES', 540, 310, 72, { k: pop(t, 12.0), fill: '#ffd23a' });
  glow(ctx, 540, 750, 360, '#ffd23a', 0.4);
  drawObj(ctx, 'royal-crown', 540, 740, 520, { k: pop(t, 12.3), loop: 'float', t });
  sparkles(ctx, 540, 740, 480, t, 8);
} });

// 6 Strict local laws: City ordinance requires rose pink
SHOTS.push({ start: 13.8, end: 19.4, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 930, push: .02 });
  bgCard(ctx, t, cam, { top: '#8a2b56', bot: '#531331' });
  big(ctx, 'STRICT LAWS', 540, 300, 86, { k: pop(t, 14.5), fill: '#fff' });
  rrect(ctx, 320, 420, 440, 70, 35);
  fillStroke(ctx, '#ff80ab', 5);
  text(ctx, 'ROSE PINK ONLY', 540, 455, 42, '#221c22', null, 0, 'Poppins', 800);
  drawObj(ctx, 'hawa-mahal', 330, 800, 460, { k: pop(t, 16.0), loop: 'pulse', t });
  figure(ctx, { x: 800, y: GROUND, s: 430, flip: -1, pose: 'point', then: 'hips', at: 17.2, face: 'smirk', look: [-0.8, -0.3], t });
  check(ctx, 560, 730, 95, pop(t, 17.5));
} });

// 7 Millions of tourists visit Jaipur (palace alone with camera flash)
SHOTS.push({ start: 19.4, end: 23.0, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 900, push: .03 });
  bgMeadow(ctx, t, cam, { top: '#fce4ec', bot: '#f8bbd0', hill: '#f48fb1', ground: ['#f06292', '#d81b60'] });
  counter(ctx, Math.round(lerp(100000, 3000000, ramp(t, 19.8, 22.0))), 540, 310, 85, { suffix: '+ VISITORS', k: pop(t, 19.7) });
  drawObj(ctx, 'tourist-camera', 540, 760, 520, { loop: 'shake', t, k: pop(t, 20.4) });
  if (t > 21.0 && t < 21.4) {
    const fK = 1 - (t - 21.0) / 0.4;
    circle(ctx, 540, 760, 260 * (1 - fK));
    fillStroke(ctx, `rgba(255,255,255,${fK * 0.7})`, 0);
  }
} });

// 8 Exploring palaces and bazaars: Host as tourist taking photos
SHOTS.push({ start: 23.0, end: 26.4, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 930, push: .025 });
  bgDesert(ctx, t, cam, { sun: [200, 430, 70] });
  label(ctx, 'PALACES & BAZAARS', 540, 310, 60, { k: pop(t, 23.3) });
  drawObj(ctx, 'hawa-mahal', 330, 770, 480, { loop: 'float', t });
  figure(ctx, { x: 790, y: GROUND, s: 420, flip: -1, pose: 'point', then: 'cheer', at: 24.6, face: 'wow', look: [-0.8, -0.4], t });
} });

// 9 Outro follow shot: subscribe button and dancing host
SHOTS.push({ start: 26.4, end: 31.78, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 950 });
  bgCard(ctx, t, cam, { top: '#a31545', bot: '#4a081f' });
  button(ctx, 'Follow', 540, 520, { k: pop(t, 28.4), t });
  label(ctx, 'one new fact every day', 540, 690, 54, { k: pop(t, 29.1) });
  heart(ctx, 210, 420, 85, pop(t, 29.4));
  heart(ctx, 870, 440, 75, pop(t, 29.6));
  heart(ctx, 250, 880, 65, pop(t, 29.8));
  figure(ctx, { x: 540, y: GROUND, s: 420, pose: 'wave', then: 'dance', at: 28.5, face: 'grin', t });
  confetti(ctx, t, 28.8);
} });

SFX = [
  ['pop', 0.25, 0.35],
  ['pop', 0.94, 0.3],
  ['boing', 4.5, 0.35],
  ['whoosh', 5.69, 0.3],
  ['stamp', 7.3, 0.8],
  ['tada', 7.45, 0.6],
  ['sparkle', 7.6, 0.4],
  ['pop', 8.8, 0.35],
  ['ding', 10.63, 0.45],
  ['sparkle', 12.3, 0.45],
  ['pop', 14.5, 0.35],
  ['pop', 17.5, 0.4],
  ['riser', 19.8, 0.35],
  ['pop', 20.4, 0.35],
  ['sparkle', 21.0, 0.45],
  ['pop', 28.4, 0.45],
  ['sparkle', 29.2, 0.35]
];
