// ---------- the cover of a reel (the Thumbnail stage): drawPoster({lines, mark, obj, seed, bg}) ----------
// lines = the title in capitals, already broken; mark = index of the word that is red; obj = one of the reel's objects
// ('' = a question mark); bg = {name, o} of one of the reel's own backgrounds (kit.js BGS), else a card picked by seed.
// Everything stays between y 290 and y 1630: Instagram and YouTube cover the rest.
const POSTER_CARDS = [['#ffb142', '#e58e26'], ['#2b3a8c', '#141c52'], ['#3fa35b', '#1f7a40'], ['#e0392f', '#a8231b'], ['#7a4bc4', '#4b2a8a'], ['#18a3c0', '#0d6f8f']];
const POSTER_HOSTS = [['think', 'think'], ['shrug', 'wow'], ['pointUp', 'happy'], ['hips', 'smirk'], ['think', 'wow'], ['shrug', 'think']];
function drawPoster(p) {
  const cv = document.getElementById('c'); cv.width = W; cv.height = H;
  const ctx = cv.getContext('2d'), seed = Math.abs(p.seed | 0), t = 1.3 + (seed % 7) * .37, cam = { x: 540, y: 960, z: 1, r: 0 };
  const card = POSTER_CARDS[seed % POSTER_CARDS.length];
  if (p.bg && BGS[p.bg.name]) BGS[p.bg.name](ctx, t, cam, p.bg.o || {}); else bgCard(ctx, t, cam, { top: card[0], bot: card[1] });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  // the title: one sticker a line, as large as the band x 64-1016, y 320-880 lets it stand
  const lines = (p.lines && p.lines.length ? p.lines : ['DID YOU KNOW?']).map(String), PAD = 44, LEAD = 1.3, BW = 952, BH = 560;
  ctx.font = '700 100px Poppins';
  const widest = Math.max(...lines.map(l => ctx.measureText(l).width));
  const size = Math.min(170, 100 * (BW - 2 * PAD - 24) / widest, BH / (lines.length * LEAD));
  let word = 0;
  lines.forEach((l, i) => {
    ctx.font = `700 ${size}px Poppins`;
    const w = ctx.measureText(l).width, cy = 320 + BH / 2 + (i - (lines.length - 1) / 2) * size * LEAD, rot = (i % 2 ? .018 : -.022);
    ctx.save(); ctx.translate(540, cy); ctx.rotate(rot);
    rrect(ctx, -w / 2 - PAD + 12, -size * .6 + 12, w + 2 * PAD, size * 1.2, size * .16); ctx.fillStyle = INK; ctx.fill();
    rrect(ctx, -w / 2 - PAD, -size * .6, w + 2 * PAD, size * 1.2, size * .16); fillStroke(ctx, '#fff', Math.max(8, size * .07));
    let x = -w / 2;
    l.split(' ').forEach((wd) => {
      const ww = ctx.measureText(wd).width;
      ctx.font = `700 ${size}px Poppins`; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = word === p.mark ? '#e0392f' : INK; ctx.fillText(wd, x, size * .04);
      x += ww + ctx.measureText(' ').width; word++;
    });
    ctx.restore();
  });
  // the reel's object, or a question mark, and the host wondering about it
  if (p.obj) drawObj(ctx, p.obj, 770, 1240, 500, { rot: .05 }); else qmark(ctx, 780, 1220, 420, 1, t);
  const [pose, face] = POSTER_HOSTS[seed % POSTER_HOSTS.length];
  figure(ctx, { x: 300, y: 1610, s: 700, pose, face, look: [.7, -.5], t, shadow: false });
}
