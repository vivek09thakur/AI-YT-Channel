#!/usr/bin/env python3
"""Weekly compilation: the week's best story Shorts of the story channel cut into one 16:9 long-form video.

Why: watch time in the Shorts feed does not count toward the Partner Program's watch hours while a long-form video's
does, and YouTube distributes long-form through browse and suggested, where the Shorts audience is not. The stories
already exist, so a compilation costs no LLM call, no voice and a few minutes of ffmpeg on the runner.

  pick     reads videos.json (folk-art stories) and mythology.json from a checkout of the videos branch, keeps the
           last --days days, drops repeats of one story told by both pipelines, ranks by the public YouTube view count
           of each Short on the channels of the group (Data API; without a token: newest first), keeps the best --max
           stories within --max-minutes and writes pick.json + the list of folders the build needs
  build    one segment per story: the 9:16 Short centred on a blurred, darkened copy of itself, a title panel on the
           left (story n of N, the title) and the series panel on the right, loudness-normalised audio, short fades;
           the segments concatenated without re-encoding; chapters from the real segment lengths; a 1280x720 thumbnail;
           meta.json for upload_youtube.py (title, description with chapters, hashtags, owner comment)
  publish  compilations/<slug>-<run>/{meta.json,thumb.jpg} + compilations.json on the videos branch checkout. The MP4
           itself is not committed (GitHub refuses files over 100 MB; the upload job takes it from the run's artifact),
           so a compilation cannot be re-posted by hand after the artifact expires: run the workflow again instead.

usage:
  compile_week.py pick    --root site --out work/pick.json --dirs work/dirs.txt [--days 7] [--max 10] [--min 4]
                          [--max-minutes 12] [--sources folk,mythology] [--group story]
  compile_week.py build   --pick work/pick.json --root site --out final
  compile_week.py publish --root site --src final --pick work/pick.json --run N --run-url URL [--artifact NAME]
"""
import argparse, datetime, json, os, shutil, subprocess, sys, urllib.parse, urllib.request
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'notebooklm'))
from learn_feedback import norm  # noqa: E402  the title normalisation the audience-notes matcher uses
from upload_accounts import accounts, allowed  # noqa: E402
import yt_analytics  # noqa: E402

# source name -> (index on the videos branch, video file in each folder, size key that is 0 for a missing file)
SOURCES = {'folk': ('videos.json', 'shorts.mp4', 'shorts_bytes'), 'mythology': ('mythology.json', 'final.mp4', 'bytes')}
SERIES = 'Indian Folk Tales'
W, H, FPS = 1920, 1080, 30
FADE = 0.4
TITLE_MAX = 100
CTA = 'Subscribe for more folk tales from Indian mythology.'
# always on the compilation, then the stories' own tags by frequency
BASE_TAGS = ['indianfolktales', 'folktales', 'indianmythology', 'mythology', 'hinduism', 'storytime', 'bedtimestories',
             'moralstories', 'compilation']
MAX_TAGS = 25
INK, CREAM, SAFFRON = (42, 15, 30), (246, 231, 200), (242, 163, 58)


def log(msg):
    print(msg, flush=True)


def gh_output(**kv):
    path = os.environ.get('GITHUB_OUTPUT')
    if not path:
        return
    with open(path, 'a', encoding='utf-8') as f:
        for k, v in kv.items():
            f.write(f'{k}={v}\n')


def gh_summary(text):
    path = os.environ.get('GITHUB_STEP_SUMMARY')
    if path:
        with open(path, 'a', encoding='utf-8') as f:
            f.write(text + '\n')


def mmss(sec):
    sec = int(round(sec))
    return f'{sec // 60}:{sec % 60:02d}'


# ----------------------------------------------------------------------------- pick

def load_index(root, name):
    p = Path(root) / name
    try:
        rows = json.loads(p.read_text(encoding='utf-8')) if p.exists() else []
    except json.JSONDecodeError:
        rows = []
    return [e for e in rows if isinstance(e, dict)]


def candidates(root, sources, since):
    """Every story of the window that still has its video on the branch."""
    out = []
    for src in sources:
        index, video, size_key = SOURCES[src]
        for e in load_index(root, index):
            if e.get('pruned') or not e.get(size_key) or not e.get('dir'):
                continue
            try:
                d = datetime.date.fromisoformat(str(e.get('date', '')))
            except ValueError:
                continue
            if d < since:
                continue
            out.append({'source': src, 'dir': e['dir'], 'video': video, 'title': str(e.get('title') or e.get('topic') or e.get('slug') or ''),
                        'topic': str(e.get('topic') or ''), 'date': str(d), 'duration': float(e.get('duration') or 0), 'views': None})
    return out


def _token(acc):
    data = urllib.parse.urlencode({'client_id': acc['client_id'], 'client_secret': acc['client_secret'],
                                   'refresh_token': acc['refresh_token'], 'grant_type': 'refresh_token'}).encode()
    with urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', data=data), timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))['access_token']


def title_keys(title):
    """The upload title is '<title> | <series> #Shorts': match with and without the series tag."""
    keys = {norm(title)}
    if '|' in title:
        keys.add(norm(title.rsplit('|', 1)[0]))
    return keys - {''}


def channel_views(group, max_videos=100):
    """normalised title -> public views, summed over the YouTube accounts that take this group. {} without a usable token."""
    views = {}
    for acc in accounts()['youtube']:
        if not allowed(acc, group):
            continue
        try:
            ch = yt_analytics.channel_videos(_token(acc), max_videos)
        except Exception as e:  # expired token, API off: the compilation still goes out, ordered by date
            print(f'::warning::{acc["label"]}: views not read ({type(e).__name__}: {str(e)[:160]})', file=sys.stderr)
            continue
        for v in ch['videos']:
            for k in title_keys(v['title']):
                views[k] = views.get(k, 0) + v['public_views']
        log(f"{acc['label']}: {len(ch['videos'])} uploads read")
    return views


def rank(cands, views):
    for c in cands:
        hits = [views[k] for k in title_keys(c['title']) | title_keys(c['topic']) if k in views]
        c['views'] = max(hits) if hits else None
    # views first (unmatched last), the folk-art telling before Meta AI's, newest first
    return sorted(cands, key=lambda c: (c['views'] if c['views'] is not None else -1, c['source'] == 'folk', c['date']), reverse=True)


def dedupe(ranked):
    seen, out = set(), []
    for c in ranked:
        keys = title_keys(c['title']) | title_keys(c['topic'])
        if keys & seen:
            continue
        seen |= keys
        out.append(c)
    return out


def choose(ranked, max_n, max_seconds):
    chosen, total = [], 0.0
    for c in ranked:
        if len(chosen) >= max_n:
            break
        if c['duration'] <= 0 or total + c['duration'] > max_seconds:
            continue
        chosen.append(c)
        total += c['duration']
    return chosen, total


def make_title(n, top):
    """'7 Indian Folk Tales: <best story> & More Stories' within 100 characters."""
    base = f'{n} {SERIES}'
    top = ' '.join(str(top).split())
    for t in (f'{base}: {top} & More Stories', f'{base}: {top}', f'{base} in One Video'):
        if len(t) <= TITLE_MAX:
            return t
    return base[:TITLE_MAX]


def week_slug(day):
    y, w, _ = day.isocalendar()
    return f'folk-tales-week-{y}-{w:02d}'


def cmd_pick(a):
    root = Path(a.root)
    today = datetime.datetime.now(datetime.timezone.utc).date()
    since = today - datetime.timedelta(days=a.days)
    sources = [s.strip() for s in a.sources.split(',') if s.strip()]
    bad = [s for s in sources if s not in SOURCES]
    if bad:
        sys.exit(f'::error::unknown source {bad}; known: {", ".join(SOURCES)}')
    cands = candidates(root, sources, since)
    log(f'{len(cands)} stories since {since} in {", ".join(sources)}')
    views = channel_views(a.group) if cands else {}
    ranked = dedupe(rank(cands, views))
    matched = sum(1 for c in ranked if c['views'] is not None)
    log(f'{len(ranked)} distinct stories, {matched} matched to a YouTube upload' + ('' if views else ' (no views read: newest first)'))
    chosen, total = choose(ranked, a.max, a.max_minutes * 60)

    pick = {'date': str(today), 'since': str(since), 'days': a.days, 'sources': sources, 'group': a.group, 'slug': week_slug(today),
            'ranked_by': 'views' if matched else 'date', 'candidates': len(ranked), 'stories': chosen, 'seconds': round(total, 2)}
    ok = len(chosen) >= a.min and total >= a.min_seconds
    if not ok:
        pick['reason'] = (f'only {len(chosen)} stories ({mmss(total)}) in the last {a.days} days; a compilation needs at least '
                          f'{a.min} and {mmss(a.min_seconds)}')
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(pick, indent=1, ensure_ascii=False), encoding='utf-8')
    if a.dirs:
        Path(a.dirs).write_text('\n'.join(c['dir'] for c in chosen) + ('\n' if chosen else ''), encoding='utf-8')

    gh_output(go=str(ok).lower(), count=len(chosen), slug=pick['slug'], minutes=round(total / 60, 1), reason=pick.get('reason', ''))
    lines = [f"## Compilation pick: {len(chosen)} stories, {mmss(total)}" if ok else f"## No compilation this week", '']
    if ok:
        lines += [f"Ranked by {'YouTube views' if matched else 'date (no views read)'} out of {len(ranked)} stories since {since}.", '',
                  '| # | Story | Views | Length | Date | From |', '|---|---|---|---|---|---|']
        lines += [f"| {i} | {c['title'].replace('|', '/')} | {c['views'] if c['views'] is not None else '-'} | {mmss(c['duration'])} | {c['date']} | {c['source']} |"
                  for i, c in enumerate(chosen, 1)]
    else:
        lines.append(pick['reason'])
    gh_summary('\n'.join(lines))
    log('\n'.join(lines))
    for i, c in enumerate(chosen, 1):
        log(f"  {i}. {c['title']}  views={c['views']}  {mmss(c['duration'])}  {c['dir']}")
    if not ok:
        log(f'::notice title=No compilation::{pick["reason"]}')


# ----------------------------------------------------------------------------- build

def run(cmd, **kw):
    log('$ ' + ' '.join(str(c) for c in cmd))
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height:format=duration', '-of', 'json', str(path)],
                         capture_output=True, text=True, check=True).stdout
    info = json.loads(out)
    v = next((s for s in info.get('streams', []) if s.get('codec_type') == 'video'), {})
    return {'duration': float(info.get('format', {}).get('duration') or 0), 'width': int(v.get('width') or 1080), 'height': int(v.get('height') or 1920),
            'audio': any(s.get('codec_type') == 'audio' for s in info.get('streams', []))}


def fg_width(w, h):
    """Width of the Short once scaled to the full 1080 height (even, as the encoder needs)."""
    return max(2, int(round(H * w / h / 2)) * 2)


def _fonts():
    from thumbnail import font_path
    title = font_path('YatraOne-Regular.ttf')
    try:
        small = font_path('Kalam-Bold.ttf')
    except FileNotFoundError:
        small = title
    return title, small


def panel_overlay(i, n, title, fgw, out):
    """RGBA 1920x1080 with the Short's column transparent: the story's title left, the series right."""
    from PIL import Image, ImageDraw, ImageFont
    from thumbnail import fit_font, wrap, vgradient
    pw = (W - fgw) // 2
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    tint = Image.new('RGBA', (pw, H), INK + (120,))
    tint.alpha_composite(vgradient(pw, H, INK, [(0.0, 90), (0.5, 0), (1.0, 110)]))
    img.alpha_composite(tint, (0, 0))
    img.alpha_composite(tint, (W - pw, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((pw - 4, 0, pw, H), fill=SAFFRON + (255,))
    d.rectangle((W - pw, 0, W - pw + 4, H), fill=SAFFRON + (255,))

    tpath, spath = _fonts()
    pad = int(pw * 0.09)
    small = ImageFont.truetype(spath, 38)
    # left: "STORY 3 OF 7" and the title, centred in the column
    lines = wrap(title, 12, 5)
    font = fit_font(tpath, lines, pw - 2 * pad, H * 0.5, 96, floor=44, leading=1.08)
    lh = font.size * 1.08
    block = 38 * 1.6 + lh * len(lines)
    y = int((H - block) / 2)
    label = f'STORY {i} OF {n}'
    d.text(((pw - small.getlength(label)) / 2, y), label, font=small, fill=SAFFRON + (255,))
    y += int(38 * 1.6)
    for k, line in enumerate(lines):
        x = (pw - font.getlength(line)) / 2
        d.text((x, y + k * lh), line, font=font, fill=INK + (255,), stroke_width=max(2, font.size // 18), stroke_fill=INK + (255,))
        d.text((x, y + k * lh), line, font=font, fill=CREAM + (255,))
    # right: the series and the channel's promise
    rl = wrap(SERIES, 8, 3)
    rf = fit_font(tpath, rl, pw - 2 * pad, H * 0.36, 120, floor=56, leading=1.02)
    rlh = rf.size * 1.02
    sub = ['A new story every day', 'Subscribe']
    block = rlh * len(rl) + 24 + 38 * 1.5 * len(sub)
    y = int((H - block) / 2)
    x0 = W - pw
    for k, line in enumerate(rl):
        x = x0 + (pw - rf.getlength(line)) / 2
        d.text((x, y + k * rlh), line, font=rf, fill=INK + (255,), stroke_width=max(2, rf.size // 18), stroke_fill=INK + (255,))
        d.text((x, y + k * rlh), line, font=rf, fill=SAFFRON + (255,))
    y += int(rlh * len(rl) + 24)
    for k, line in enumerate(sub):
        d.text((x0 + (pw - small.getlength(line)) / 2, y + k * 38 * 1.5), line, font=small, fill=CREAM + (255,))
    img.save(out)
    return out


def segment(src, overlay, dur, has_audio, out):
    """The Short centred on a blurred copy of itself under the panels, fades in and out, 30 fps, normalised audio."""
    fo = max(0.0, dur - FADE)
    vf = (f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},'
          f'boxblur=luma_radius=24:luma_power=2:chroma_radius=12:chroma_power=2,eq=brightness=-0.15:saturation=0.8[bg];'
          f'[0:v]scale=-2:{H}:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:0[v1];[v1][1:v]overlay=0:0[v2];'
          f'[v2]fps={FPS},format=yuv420p,fade=t=in:st=0:d={FADE},fade=t=out:st={fo:.3f}:d={FADE}[v]')
    cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', src, '-i', overlay]
    if not has_audio:
        cmd += ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo']
    cmd += ['-filter_complex', vf, '-map', '[v]', '-map', '0:a' if has_audio else '2:a',
            '-af', f'loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=in:st=0:d=0.3,afade=t=out:st={fo:.3f}:d={FADE},aresample=48000',
            '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2']
    if not has_audio:
        cmd += ['-t', f'{dur:.3f}']
    run(cmd + [out])
    return out


def concat(segments, out):
    lst = Path(out).with_suffix('.txt')
    lst.write_text(''.join(f"file '{Path(s).resolve().as_posix()}'\n" for s in segments), encoding='utf-8')
    run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', out])
    return out


def thumbnail(stories, root, n, out):
    """1280x720: the count and 'FOLK TALES' left, the top three stories' own thumbnails fanned as cards right."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    from thumbnail import cover, vgradient, fit_font, save_jpeg
    TW, TH = 1280, 720
    thumbs = [Path(root) / s['dir'] / 'thumb.jpg' for s in stories]
    thumbs = [t for t in thumbs if t.is_file()]
    if thumbs:
        bg = cover(Image.open(thumbs[0]).convert('RGB'), TW, TH).filter(ImageFilter.GaussianBlur(16)).convert('RGBA')
        img = Image.blend(bg, Image.new('RGBA', (TW, TH), INK + (255,)), 0.45)
    else:
        img = Image.new('RGBA', (TW, TH), INK + (255,))
    img.alpha_composite(vgradient(TW, TH, INK, [(0.0, 60), (1.0, 160)]))

    # cards, back to front, the best story in front
    cards = thumbs[:3]
    ch = int(TH * 0.78)
    cw = int(ch * 9 / 16)
    for k in range(len(cards) - 1, -1, -1):
        card = cover(Image.open(cards[k]).convert('RGB'), cw, ch).convert('RGBA')
        frame = Image.new('RGBA', (cw + 12, ch + 12), CREAM + (255,))
        frame.alpha_composite(card, (6, 6))
        frame = frame.rotate(-4 + 4 * k, expand=True, resample=Image.BICUBIC)
        x = TW - frame.width - 40 - k * int(cw * 0.55)
        y = (TH - frame.height) // 2 + k * 10
        sh = Image.new('RGBA', frame.size, (0, 0, 0, 0))
        sil = Image.new('RGBA', frame.size, INK + (255,))
        sil.putalpha(frame.getchannel('A'))
        sh.alpha_composite(sil)
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        sh.putalpha(sh.getchannel('A').point(lambda a: int(a * 0.6)))
        img.alpha_composite(sh, (x + 14, y + 20))
        img.alpha_composite(frame, (x, y))

    tpath, spath = _fonts()
    d = ImageDraw.Draw(img)
    left_w = TW - 40 - int(cw * 0.55) * max(len(cards) - 1, 0) - cw - 100
    small = ImageFont.truetype(spath, 40)
    big = ImageFont.truetype(tpath, 300)
    num = str(n)
    d.text((70, 40), "THIS WEEK'S BEST", font=small, fill=SAFFRON + (255,))
    d.text((60, 70), num, font=big, fill=INK + (255,), stroke_width=10, stroke_fill=INK + (255,))
    d.text((60, 70), num, font=big, fill=SAFFRON + (255,))
    lines = ['FOLK TALES']
    f2 = fit_font(tpath, lines, max(left_w - 70, 300), 140, 120, floor=60)
    d.text((70, 70 + 300 * 1.0 + 10), 'FOLK TALES', font=f2, fill=INK + (255,), stroke_width=6, stroke_fill=INK + (255,))
    d.text((70, 70 + 300 * 1.0 + 10), 'FOLK TALES', font=f2, fill=CREAM + (255,))
    d.text((72, TH - 90), 'Indian mythology, one sitting', font=small, fill=CREAM + (230,))
    m = 18
    d.rectangle((m, m, TW - m, TH - m), outline=SAFFRON + (255,), width=5)
    return save_jpeg(img, out)


def story_meta(root, s):
    p = Path(root) / s['dir'] / 'meta.json'
    try:
        return json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
    except json.JSONDecodeError:
        return {}


def hashtags(metas):
    count = Counter()
    for m in metas:
        for t in m.get('hashtags', []) or []:
            t = str(t).lstrip('#').lower()
            if t and t not in ('shorts', 'reels', 'short', 'reel'):
                count[t] += 1
    tags = list(BASE_TAGS)
    for t, _ in count.most_common():
        if t not in tags:
            tags.append(t)
        if len(tags) >= MAX_TAGS:
            break
    return tags


def description(stories, chapters, tags):
    titles = [s['title'] for s in stories]
    joined = ', '.join(titles[:-1]) + f' and {titles[-1]}' if len(titles) > 1 else titles[0]
    lines = [f'{len(stories)} stories from Indian mythology and folklore in one sitting, the best of this week\'s Shorts on this channel: {joined}.',
             '', 'Chapters']
    lines += [f'{mmss(t)} {title}' for t, title in chapters]
    lines += ['', 'A new folk tale every day as a Short; every Sunday the week\'s best come together here.', CTA, '',
              ' '.join(f'#{t}' for t in tags[:15])]
    return '\n'.join(lines)


def cmd_build(a):
    pick = json.loads(Path(a.pick).read_text(encoding='utf-8'))
    stories = pick['stories']
    if not stories:
        sys.exit('::error::pick.json has no stories')
    root, out, work = Path(a.root), Path(a.out), Path(a.work)
    out.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    n = len(stories)
    segments, chapters, t = [], [], 0.0
    for i, s in enumerate(stories, 1):
        src = root / s['dir'] / s['video']
        if not src.is_file():
            sys.exit(f'::error::{src} missing: was the folder checked out?')
        info = probe(src)
        ov = panel_overlay(i, n, s['title'], fg_width(info['width'], info['height']), work / f'panel_{i:02d}.png')
        seg = segment(src, ov, info['duration'], info['audio'], work / f'seg_{i:02d}.mp4')
        d = probe(seg)['duration']
        chapters.append((t, s['title']))
        s['start'] = round(t, 2)
        s['seconds'] = round(d, 2)
        t += d
        segments.append(seg)
        log(f'  segment {i}/{n}: {mmss(d)} {s["title"]}')
    video = concat(segments, out / 'compilation.mp4')
    total = probe(video)['duration']
    thumbnail(stories, root, n, out / 'thumb.jpg')

    metas = [story_meta(root, s) for s in stories]
    tags = hashtags(metas)
    title = make_title(n, stories[0]['title'])
    desc = description(stories, chapters, tags)
    meta = {'title': title, 'topic': f"{SERIES}: the week of {pick['since']} to {pick['date']}", 'description': desc, 'caption_youtube': desc,
            'hashtags': [f'#{t}' for t in tags], 'duration': round(total, 2), 'format': 'compilation', 'series': SERIES,
            'comment': f'Which of these {n} tales should get a full-length telling? Reply below, and subscribe so you do not miss next Sunday\'s set.',
            'stories': stories, 'since': pick['since'], 'date': pick['date'], 'ranked_by': pick.get('ranked_by', 'date'), 'slug': pick['slug']}
    (out / 'meta.json').write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding='utf-8')
    size = video.stat().st_size
    log(f'built {video} {mmss(total)} {size / 1e6:.0f} MB; title: {title}')
    gh_output(title=title, seconds=round(total), mb=round(size / 1e6))
    gh_summary('\n'.join([f'## Built: {title}', '', f'{mmss(total)}, {size / 1e6:.0f} MB, {n} chapters', '', '```', desc, '```']))


# ----------------------------------------------------------------------------- publish

def cmd_publish(a):
    root, src = Path(a.root), Path(a.src)
    pick = json.loads(Path(a.pick).read_text(encoding='utf-8'))
    meta = json.loads((src / 'meta.json').read_text(encoding='utf-8'))
    name = f"{pick['slug']}-{a.run}"
    dst = root / 'compilations' / name
    dst.mkdir(parents=True, exist_ok=True)
    for f in ('meta.json', 'thumb.jpg'):
        if (src / f).exists():
            shutil.copy2(src / f, dst / f)
    video = src / 'compilation.mp4'
    entry = {'dir': f'compilations/{name}', 'slug': pick['slug'], 'run': a.run, 'run_url': a.run_url, 'title': meta['title'],
             'topic': meta.get('topic', ''), 'duration': meta.get('duration', 0), 'count': len(meta.get('stories', [])),
             'stories': [s['dir'] for s in meta.get('stories', [])], 'since': pick.get('since'), 'date': pick.get('date'),
             'video': 'compilation.mp4', 'bytes': video.stat().st_size if video.exists() else 0, 'stored': False, 'artifact': a.artifact}
    idx = root / 'compilations.json'
    entries = load_index(root, 'compilations.json')
    entries = [e for e in entries if e.get('dir') != entry['dir']]
    entries.insert(0, entry)
    idx.write_text(json.dumps(entries, indent=1, ensure_ascii=False), encoding='utf-8')
    log(f'published {entry["dir"]} (index only, {len(entries)} compilations listed)')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('pick')
    p.add_argument('--root', required=True, help='checkout of the videos branch (the indexes at least)')
    p.add_argument('--out', required=True, help='pick.json')
    p.add_argument('--dirs', default='', help='text file, one folder per line, for the sparse checkout')
    p.add_argument('--days', type=int, default=7)
    p.add_argument('--max', type=int, default=10, help='most stories in the compilation')
    p.add_argument('--min', type=int, default=4, help='fewer stories than this: no compilation')
    p.add_argument('--min-seconds', type=int, default=180)
    p.add_argument('--max-minutes', type=float, default=12)
    p.add_argument('--sources', default='folk,mythology', help='comma list of ' + ', '.join(SOURCES))
    p.add_argument('--group', default='story', help='upload group whose YouTube channels rank the stories')
    b = sub.add_parser('build')
    b.add_argument('--pick', required=True)
    b.add_argument('--root', required=True, help='checkout of the videos branch with the picked folders')
    b.add_argument('--out', required=True, help='final/: compilation.mp4, thumb.jpg, meta.json')
    b.add_argument('--work', default='work/segments')
    u = sub.add_parser('publish')
    u.add_argument('--root', required=True)
    u.add_argument('--src', required=True)
    u.add_argument('--pick', required=True)
    u.add_argument('--run', required=True)
    u.add_argument('--run-url', default='')
    u.add_argument('--artifact', default='compilation-final')
    a = ap.parse_args()
    {'pick': cmd_pick, 'build': cmd_build, 'publish': cmd_publish}[a.cmd](a)


if __name__ == '__main__':
    main()
