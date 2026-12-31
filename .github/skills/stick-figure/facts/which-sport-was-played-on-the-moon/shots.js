// helper for Moon ground surface
function drawMoonSurface(ctx, t, cam) {
  bgSpace(ctx, t, cam, { top: '#050716', bot: '#11172e' });
  drawPlanet(ctx, 880, 360, 110, { col: '#2d84d8', bands: true, t });
  // lunar hills in background
  applyCam(ctx, cam, .6);
  ctx.beginPath();
  ctx.moveTo(-900, 1120);
  ctx.quadraticCurveTo(-200, 980, 480, 1080);
  ctx.quadraticCurveTo(1100, 970, 2000, 1130);
  ctx.lineTo(2000, 2700);
  ctx.lineTo(-900, 2700);
  ctx.closePath();
  fillStroke(ctx, '#757c8a', 6, INK);
  // foreground lunar ground
  applyCam(ctx, cam, 1);
  ctx.beginPath();
  ctx.moveTo(-900, 1150);
  ctx.quadraticCurveTo(540, 1110, 2000, 1160);
  ctx.lineTo(2000, 2700);
  ctx.lineTo(-900, 2700);
  ctx.closePath();
  const g = ctx.createLinearGradient(0, 1110, 0, 2000);
  g.addColorStop(0, '#9da3af');
  g.addColorStop(1, '#5a606d');
  fillStroke(ctx, g, 6, INK);
  // craters on surface
  const craters = [[220, 1260, 60, 16], [580, 1240, 40, 11], [860, 1280, 80, 20], [420, 1340, 110, 25]];
  craters.forEach(([cx, cy, rx, ry]) => {
    ellipse(ctx, cx, cy, rx, ry);
    fillStroke(ctx, '#808794', 4, '#525763');
  });
}

// 1. Intro question 1: Host wonders about sports in outer space
SHOTS.push({ start: 0, end: 3.4, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 940, push: .025 });
  bgSpace(ctx, t, cam, { top: '#080a21', bot: '#1b1c4b' });
  drawPlanet(ctx, 220, 380, 120, { col: '#d97b38', ring: true, t });
  big(ctx, 'EVER WONDERED?', 540, 290, 84, { k: pop(t, .37) });
  drawObj(ctx, 'earth', 820, 440, 280, { loop: 'float', t });
  figure(ctx, { x: kf(t, [[0, 1150], [1.2, 540, easeOut]]), y: GROUND, s: 440, pose: 'walk', then: 'think', at: 1.2, face: t < 1.2 ? 'happy' : 'think', look: [0, -1], t });
} });

// 2. Intro question 2: Sport on the Moon? Silhouette of golf club + qmark
SHOTS.push({ start: 3.4, end: 6.87, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 920, push: .02 });
  drawMoonSurface(ctx, t, cam);
  big(ctx, 'WHICH SPORT?', 540, 280, 88, { k: pop(t, 3.86), fill: '#fff' });
  drawObj(ctx, 'golf-club', 350, 780, 460, { sil: true, k: pop(t, 4.31), loop: 'pulse', t });
  qmark(ctx, 720, 560, 200, pop(t, 5.93), t);
  figure(ctx, { x: 820, y: GROUND, s: 420, flip: -1, pose: 'think', then: 'shrug', at: 5.4, face: 'worried', look: [-.8, -.3], t });
} });

// 3. The Answer: GOLF! The silhouette reveals color, rays, stamp, big golf ball
SHOTS.push({ start: 6.87, end: 8.22, tr: 'whip', draw(ctx, lt, t) {
  const j = jolt(t, 7.17, 26);
  const cam = drift(t, lt, { y: 930, push: .03 }); cam.x += j[0]; cam.y += j[1];
  drawMoonSurface(ctx, t, cam);
  rays(ctx, 360, 740, 560, t, '#ffe066', .55);
  drawObj(ctx, 'golf-club', 260, 750, 460, { tint: SIL, tintAmt: 1 - ramp(t, 7.0, 7.3), loop: 'sway', t });
  drawObj(ctx, 'golf-ball', 550, 770, 420, { k: pop(t, 7.17), loop: 'pulse', t });
  sparkles(ctx, 420, 740, 500, t, 8);
  stamp(ctx, 'GOLF!', 540, 320, 120, { k: ramp(t, 7.17, 7.4), col: '#27ae60' });
  figure(ctx, { x: 840, y: GROUND, s: 400, flip: -1, pose: 'cheer', face: 'grin', look: [-.7, -.4], t });
  confetti(ctx, t, 7.25);
} });

// 4. Apollo 14 mission & Alan Shepard makeshift club
SHOTS.push({ start: 8.22, end: 14.0, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 940, push: .018 });
  drawMoonSurface(ctx, t, cam);
  label(ctx, 'APOLLO 14', 540, 280, 76, { k: pop(t, 8.59), fill: '#ffd23a' });
  drawObj(ctx, 'lunar-lander', 260, 880, 380, { k: pop(t, 9.04) });
  drawObj(ctx, 'astronaut', 740, 880, 430, { k: pop(t, 10.16) });
  drawObj(ctx, 'golf-club', 540, 820, 400, { k: pop(t, 12.49), loop: 'shake', t, rot: -.2 });
  label(ctx, '6-IRON', 540, 520, 60, { k: pop(t, 12.8) });
  arrow(ctx, 540, 560, 540, 630, { k: ramp(t, 12.8, 13.1), w: 10 });
} });

// 5. Shepard hits two golf balls across the surface
SHOTS.push({ start: 14.0, end: 17.6, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 920, push: .025 });
  drawMoonSurface(ctx, t, cam);
  big(ctx, 'TWO BALLS!', 540, 290, 84, { k: pop(t, 14.4) });
  const hitT = 14.6;
  drawObj(ctx, 'astronaut', 250, 880, 440, { t });
  drawObj(ctx, 'golf-club', 520, 940, 420, { rot: kf(t, [[14.0, -.4], [hitT, .6, easeIn], [15.2, .9, easeOut]]), t });
  if (t >= hitT && t < hitT + .35) {
    burst(ctx, 640, 960, 140 * easeOut((t - hitT) / .35), 9, '#ffffff');
  }
  // two balls flying
  const b1x = kf(t, [[hitT, 640], [17.5, 940, easeOut]]);
  const b1y = kf(t, [[hitT, 960], [15.8, 600, easeOut], [17.5, 750, easeIn]]);
  drawObj(ctx, 'golf-ball', b1x, b1y, 140, { rot: t * 14 });
  const b2x = kf(t, [[hitT + .2, 640], [17.5, 850, easeOut]]);
  const b2y = kf(t, [[hitT + .2, 960], [16.0, 500, easeOut], [17.5, 650, easeIn]]);
  if (t >= hitT + .2) drawObj(ctx, 'golf-ball', b2x, b2y, 110, { rot: t * 18 });
  puff(ctx, 640, 1020, 45, t, '#b0b8c4', 12, ramp(t, hitT, hitT + .1) * (1 - ramp(t, hitT + .4, hitT + .8)));
} });

// 6. No figure: Moon gravity is weak, ball travels 200+ yards
SHOTS.push({ start: 17.6, end: 23.2, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { amp: 1.5, y: 780, push: .01 });
  bgCard(ctx, t, cam, { top: '#0d1330', bot: '#1d2752' });
  label(ctx, 'LOW GRAVITY', 540, 280, 68, { k: pop(t, 18.19), fill: '#4ade80' });
  // trajectory arc
  const arcK = ramp(t, 19.96, 22.0);
  ctx.save();
  ctx.beginPath();
  ctx.setLineDash([16, 12]);
  ctx.moveTo(180, 940);
  ctx.quadraticCurveTo(500, 440, 860, 940);
  ctx.lineWidth = 8;
  ctx.strokeStyle = '#ffd23a';
  ctx.stroke();
  ctx.restore();
  // traveling ball
  const ballT = ramp(t, 19.96, 22.0);
  const bx = lerp(180, 860, ballT);
  const by = lerp(940, 940, ballT) - Math.sin(ballT * Math.PI) * 440;
  drawObj(ctx, 'golf-ball', bx, by, 160, { rot: t * 12, k: pop(t, 19.96) });
  counter(ctx, Math.round(lerp(0, 200, ramp(t, 20.89, 22.2))), 540, 620, 130, { k: pop(t, 20.89), suffix: ' YARDS' });
  ruler(ctx, 180, 860, 1020, { k: arcK, col: '#4ade80' });
} });

// 7. Most distant golf drive ever recorded outside Earth
SHOTS.push({ start: 23.2, end: 27.2, tr: 'whip', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 920, push: .02 });
  bgSpace(ctx, t, cam, { top: '#040714', bot: '#161938' });
  big(ctx, 'SPACE RECORD!', 540, 280, 90, { k: pop(t, 23.69), fill: '#ffd23a' });
  drawObj(ctx, 'earth', 290, 750, 410, { loop: 'float', t });
  drawObj(ctx, 'golf-ball', 740, 680, 220, { loop: 'pulse', t });
  arrow(ctx, 470, 740, 630, 690, { k: ramp(t, 24.5, 25.4), w: 14, col: '#ff4d6d' });
  label(ctx, '200+ YARDS', 540, 410, 62, { k: pop(t, 25.04) });
  figure(ctx, { x: 540, y: GROUND, s: 420, pose: 'pointUp', face: 'wow', look: [0, -1], t });
} });

// 8. Follow shot: Subscribe & follow, confetti, host dances
SHOTS.push({ start: 27.2, end: 32.74, tr: 'cut', draw(ctx, lt, t) {
  const cam = drift(t, lt, { y: 940, push: .01 });
  bgSpace(ctx, t, cam, { top: '#080a24', bot: '#1d1952' });
  button(ctx, 'Follow', 540, 520, { k: pop(t, 29.48), t });
  label(ctx, 'one new fact every day', 540, 680, 54, { k: pop(t, 30.23) });
  heart(ctx, 210, 430, 90, pop(t, 30.62));
  heart(ctx, 870, 430, 76, pop(t, 30.77));
  figure(ctx, { x: 540, y: GROUND, s: 430, pose: 'wave', then: 'dance', at: 29.5, face: 'grin', t });
  confetti(ctx, t, 30.0);
} });

SFX = [
  ['pop', .37, .35],
  ['pop', 3.86, .35],
  ['boing', 5.93, .4],
  ['stamp', 7.17, .8],
  ['tada', 7.35, .6],
  ['pop', 9.04, .35],
  ['pop', 10.16, .35],
  ['whoosh', 12.49, .35],
  ['thud', 14.6, .75],
  ['whoosh', 14.8, .4],
  ['pop', 18.19, .35],
  ['riser', 20.89, .35],
  ['ding', 22.2, .5],
  ['sparkle', 23.69, .4],
  ['pop', 29.48, .45],
  ['sparkle', 30.23, .4],
];
