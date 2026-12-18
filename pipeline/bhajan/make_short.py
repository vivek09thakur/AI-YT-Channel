#!/usr/bin/env python3
"""Bhajan short: a few verses of a trending stotra recited in Hindi over devotional art that breathes, with the words on
screen and their meaning in English. Nothing in it is a recording, so nothing can be claimed: the verses are public
domain (catalog.py), the voice is edge-tts, the tanpura and bells are synthesised (bed.py) and the art is painted by
Meta AI through the mythology pipeline's browser session (META_AI_DATR / META_AI_ECTO_1_SESS).

What runs, in order:
  pick     the stotra: how much it trends on YouTube this week (search.list / videos.list with the channel's own token),
           the weekday of its deity (Tuesday = Hanuman...) and how recently this channel did it (--history = bhajan.json);
           then the next unread window of verses that fits 42-58 s, measured with the real voice clips
  voice    one edge-tts clip per verse (hi-IN-MadhurNeural, slow, with word timings) and the closing greeting
  bed      tanpura drone + pad + temple bells in the pauses, mixed under the voice at known LUFS
  art      per scene (about two verses) a background plate and the deity on a green plate -> keyed cutout, soft shadow, rays
  render   ffmpeg: slow push on the plate, rotating rays, breathing deity, drifting golden motes, Devanagari lines with the
           spoken word in the stotra's accent colour, the meaning under them, a greeting at the end; scenes cross-fade
  write    final.mp4, thumb.jpg (thumbnail.story_poster), meta.json for upload-video.yml, plan.json for the publish step

  python pipeline/bhajan/make_short.py --out work                               # fully automatic pick
  python pipeline/bhajan/make_short.py --out work --stotra hanuman-chalisa --start 2 --no-trending --env .env
  python pipeline/bhajan/make_short.py --out work --stotra ganesh-stotram --placeholder   # no Meta AI: test plates

Everything is cached in --out (audio/, rig/, clips/): rerun to resume.
"""
import argparse, datetime, json, math, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, features

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
for p in (REPO / 'pipeline' / 'mythology', REPO / 'pipeline' / 'notebooklm', REPO / 'pipeline'):
    sys.path.insert(0, str(p))
import make_video as myth  # noqa: E402  the mythology pipeline's Meta AI browser, keyer and ffmpeg sub-pixel rig
import bells, social, speech, thumbnail, upload_accounts  # noqa: E402
import bed, catalog  # noqa: E402

W, H, FPS = myth.W, myth.H, myth.FPS
FONTS = REPO / '.github' / 'skills' / 'folk-art-video' / 'fonts'
DEVA, LATIN = FONTS / 'NotoSansDevanagari-Bold.ttf', FONTS / 'Poppins-Bold.ttf'
CREAM, INK = (250, 240, 222, 255), (22, 8, 40, 172)
TITLE_Y, PANEL_Y, ROW = 54, 250, 430  # title band, verse panel top, height of one subtitle-strip row
DEVA_PX, EN_PX = 58, 34
VOICE, RATE, PITCH = 'hi-IN-MadhurNeural', '-12%', '-2Hz'
XFADE = 0.6  # seconds of cross-fade between scenes
N_MOTES, MOTE_PX = 12, 40
VERSES_PER_SCENE, MAX_SCENES = 2, 3
STYLE_BG = ('background art of a luminous devotional Indian painting: rich saturated colour, golden light, deep maroon, '
            'saffron, indigo and emerald, fine ornamental detail in the manner of Tanjore and Pahari miniature painting '
            'blended with modern digital matte painting, soft volumetric glow, a serene sacred mood. Edge-to-edge '
            'composition with no frame or border, vertical portrait 9:16, no text, no watermark, no people, no animals')
STYLE_CUT = ('a single full-length figure painted as luminous devotional Indian art: rich saturated colour, golden '
             'jewellery and ornaments in fine detail, a serene divine face with calm half-closed eyes and a gentle smile, '
             'graceful proportions, soft golden rim light, in the manner of Tanjore and Pahari miniature painting blended '
             'with modern digital painting. No green anywhere in the figure, its clothes or its ornaments')
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))


def font(path, px):
    return ImageFont.truetype(str(path), px, layout_engine=ImageFont.Layout.RAQM)


def need_raqm():
    """Devanagari needs HarfBuzz shaping (conjuncts, matras before the consonant): Pillow does it only through libraqm."""
    if not features.check('raqm'):
        raise SystemExit('Pillow has no raqm layout engine: install libfribidi (apt-get install libfribidi0; on Windows put '
                         'libfribidi-0.dll next to python.exe) so Devanagari is shaped correctly')


# ----------------------------------------------------------------------------- pick

def yt_token():
    """An access token of the story channel's YouTube account (the upload secrets), or None without credentials."""
    accs = [a for a in upload_accounts.accounts()['youtube'] if upload_accounts.allowed(a, 'story')]
    if not accs:
        return None
    acc = accs[0]
    data = urllib.parse.urlencode({'client_id': acc['client_id'], 'client_secret': acc['client_secret'],
                                   'refresh_token': acc['refresh_token'], 'grant_type': 'refresh_token'}).encode()
    with urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', data=data), timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))['access_token']


def yt_get(token, api, **params):
    url = f'https://www.googleapis.com/youtube/v3/{api}?' + urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'}), timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))


def trending(stotras, token):
    """{stotra id: views} = views of the ten most-watched videos published this week in India for the stotra's query."""
    since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=7)).strftime('%Y-%m-%dT%H:%M:%SZ')
    out = {}
    for sid, st in stotras.items():
        try:
            hits = yt_get(token, 'search', part='id', q=st['query'], type='video', order='viewCount', regionCode='IN',
                          relevanceLanguage='hi', publishedAfter=since, maxResults=10)
            ids = ','.join(h['id']['videoId'] for h in hits.get('items', []) if h.get('id', {}).get('videoId'))
            stats = yt_get(token, 'videos', part='statistics', id=ids)['items'] if ids else []
            out[sid] = sum(int(v.get('statistics', {}).get('viewCount', 0)) for v in stats)
        except Exception as e:  # one failed query must not stop the pick
            print(f'  trending {sid}: {e}', file=sys.stderr, flush=True)
    return out


def last_done(history, sid):
    """(days since this stotra last ran, [start, end] of that run) from the publish index, newest first."""
    for e in history:
        if e.get('stotra') == sid and e.get('date'):
            d = datetime.date.fromisoformat(e['date'])
            return (datetime.datetime.now(IST).date() - d).days, list(e.get('verses') or [0, -1])
    return None, None


def scores(stotras, views, weekday, history):
    """stotra id -> score: 0-3 for how it trends (log scale between the least and most watched), 0-3 for the deity's
    weekday, minus a penalty for having run in the last three weeks."""
    logs = {sid: math.log10(v + 1) for sid, v in views.items()}
    lo, hi = (min(logs.values()), max(logs.values())) if logs else (0, 0)
    out = {}
    for sid, st in stotras.items():
        s = 3 * (logs[sid] - lo) / (hi - lo) if sid in logs and hi > lo else 0.0
        s += catalog.weekday_score(st, weekday)
        days, _ = last_done(history, sid)
        if days is not None:
            s -= 6 if days < 5 else 3 if days < 12 else 1 if days < 21 else 0
        out[sid] = round(s, 3)
    return out


def next_start(st, history, sid):
    """The verse after the last window this channel did of the stotra (wrapping to the beginning)."""
    _, last = last_done(history, sid)
    if not last:
        return 0
    return (last[1] + 1) % len(st['verses'])


# ----------------------------------------------------------------------------- voice

def say_verse(st, i, voice, audio: Path):
    """edge-tts clip of verse i (cached) -> (mp3 path, duration, word timings)."""
    mp3 = audio / f'v{i:02d}.mp3'
    text = ' '.join(st['verses'][i]['hi'].split())
    if not mp3.is_file() or not speech.load_words(mp3):
        speech.tts_shaped(text, voice, mp3, rate=RATE, pitch=PITCH, tone='calm')
    return mp3, myth.probe_duration(mp3), speech.load_words(mp3)


def choose_window(st, start, voice, audio: Path, forced=False):
    """[verse indices] from `start` as long as fits MAX_S; when the stotra ends before MIN_S the window grows backwards
    (the closing verses are then heard together with the ones before them). Speaks the verses as it goes (cached)."""
    n = len(st['verses'])
    start = max(0, min(start, n - 1))
    durs = {}

    def total(idx):
        return catalog.LEAD + sum(durs[i] for i in idx) + catalog.GAP * (len(idx) - 1) + catalog.OUTRO

    idx = []
    i = start
    while i < n:
        durs[i] = say_verse(st, i, voice, audio)[1]
        if idx and total(idx + [i]) > catalog.MAX_S:
            break
        idx.append(i)
        i += 1
    while not forced and total(idx) < catalog.MIN_S and idx[0] > 0:
        j = idx[0] - 1
        durs[j] = say_verse(st, j, voice, audio)[1]
        if total([j] + idx) > catalog.MAX_S:
            break
        idx.insert(0, j)
    return idx, durs


def timeline(st, idx, voice, audio: Path):
    """Global times of every verse and the greeting; writes voice.wav (all clips placed on one 48 kHz track)."""
    verses, t = [], catalog.LEAD
    for i in idx:
        mp3, d, words = say_verse(st, i, voice, audio)
        verses.append({'i': i, 'mp3': str(mp3), 's': round(t, 3), 'e': round(t + d, 3), 'words': words,
                       'hi': st['verses'][i]['hi'], 'en': st['verses'][i]['en'], 'label': catalog.unit_label(st, i)})
        t += d + catalog.GAP
    last_end = verses[-1]['e']
    greet = audio / 'greet.mp3'
    if not greet.is_file():
        speech.tts(st['greeting_hi'], voice, greet, rate='-18%', pitch=PITCH)
    g_d = myth.probe_duration(greet)
    g_s = last_end + 0.7
    total = max(last_end + catalog.OUTRO, g_s + g_d + 1.0)
    track = np.zeros(int(total * bells.SR))
    for v in verses + [{'mp3': str(greet), 's': g_s}]:
        x = bells.read_mono(v['mp3'])
        a = int(v['s'] * bells.SR)
        track[a:a + len(x)] += x[:len(track) - a]
    bed.write_wav(audio / 'voice.wav', track)
    return {'verses': verses, 'greet': {'s': round(g_s, 3), 'e': round(g_s + g_d, 3)}, 'total': round(total, 3)}


# ----------------------------------------------------------------------------- art

def scenes_of(tl):
    """Verses grouped into scenes (VERSES_PER_SCENE each, at most MAX_SCENES) with their global start times."""
    vs = tl['verses']
    per = max(VERSES_PER_SCENE, math.ceil(len(vs) / MAX_SCENES))
    groups = [vs[k:k + per] for k in range(0, len(vs), per)]
    out = []
    for k, g in enumerate(groups):
        out.append({'id': f's{k + 1}', 'verses': [v['i'] for v in g], 'T': 0.0 if k == 0 else round(g[0]['s'] - catalog.GAP / 2, 3)})
    return out


def placeholder_plates(st, scenes, rig: Path):
    """Test plates without Meta AI: a dusk gradient for the background and a saffron silhouette on green for the deity."""
    (rig / 'raw').mkdir(parents=True, exist_ok=True)
    r, g, b = st['accent']
    for k, s in enumerate(scenes):
        bg = rig / f"{s['id']}_bg.png"
        if not bg.is_file():
            y = np.linspace(0, 1, H)[:, None]
            top, mid, bot = np.array([18, 10, 48]), np.array([110, 24, 60]), np.array([r, g, b]) * 0.9
            img = np.where(y < 0.55, top + (mid - top) * (y / 0.55), mid + (bot - mid) * ((y - 0.55) / 0.45))
            img = np.repeat(img[:, None, :], W, axis=1) + np.random.default_rng(k).normal(0, 3, (H, W, 3))
            Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(bg)
        raw = rig / 'raw' / f"{s['id']}_deity.png"
        if not raw.is_file():
            im = Image.new('RGB', (1080, 1920), myth.PLATE_RGB)
            dr = ImageDraw.Draw(im)
            dr.ellipse((300, 560, 780, 1760), fill=(r, g, b))
            dr.ellipse((420, 330, 660, 600), fill=(240, 190, 120))
            dr.rectangle((430, 1500, 650, 1760), fill=(150, 30, 40))
            im.save(raw)


def paint_plates(meta, st, scenes, rig: Path):
    """Meta AI paints what is missing: a background per scene and the deity in a scene pose on the green plate."""
    (rig / 'raw').mkdir(parents=True, exist_ok=True)
    art = st['art']
    jobs = []
    for k, s in enumerate(scenes):
        bg = rig / f"{s['id']}_bg.png"
        if not bg.is_file():
            jobs.append((bg, f"{art['scenes'][k % len(art['scenes'])].rstrip('.')}. {STYLE_BG}", False))
        raw = rig / 'raw' / f"{s['id']}_deity.png"
        if not raw.is_file() or myth.plate_problems(raw):
            pose = art['poses'][k % len(art['poses'])]
            jobs.append((raw, f"{art['figure'].rstrip('.')}, {pose.rstrip('.')}. Exactly one figure in the picture, nobody else. "
                              f"{STYLE_CUT}, {myth.PLATE_PROMPT}", True))
    if not jobs:
        return
    print(f'painting {len(jobs)} plates', flush=True)
    for dest, prompt, is_cut in jobs:
        fix = ''
        for attempt in (1, 2, 3):
            t = time.time()
            try:
                img = meta.paint(prompt + fix, tag=f'{dest.stem}_{attempt}')
                myth.download(img['s'], dest)
                problems = myth.plate_problems(dest) if is_cut else []
                print(f"  {dest.stem}: {img['w']}x{img['h']} in {time.time() - t:.0f}s" + (f" ({', '.join(problems)})" if problems else ''), flush=True)
                if not problems or attempt == 3:
                    break
                fix = f'. The background must be exactly {myth.PLATE_NAME} ({myth.PLATE_HEX}), no other shade'
                for prefix, more in (('green halo', myth.NO_HALO), ('green shadow', myth.NO_SHADOW), ('cut by', myth.NO_CROP)):
                    if any(p.startswith(prefix) for p in problems):
                        fix += more
            except myth.metaai.LoggedOut:
                raise SystemExit('Meta AI cookies expired: refresh META_AI_DATR / META_AI_ECTO_1_SESS (python pipeline/renew_secrets.py --only meta)')
            except Exception as e:
                print(f'  {dest.stem} attempt {attempt} failed: {e}', file=sys.stderr, flush=True)
                if attempt == 3:
                    raise


def cut_plates(scenes, rig: Path):
    """Keyed cutouts + soft shadows for every raw deity plate; a plate that keys to nothing leaves the scene background-only."""
    cut = rig / 'cut'
    cut.mkdir(exist_ok=True)
    for s in scenes:
        raw, dst = rig / 'raw' / f"{s['id']}_deity.png", cut / f"{s['id']}_deity.png"
        if not dst.is_file() and raw.is_file():
            try:
                w, h = myth.key_cut(raw, dst)
                print(f'  cut {s["id"]}: {w}x{h}', flush=True)
            except RuntimeError as e:
                print(f'::warning::{e}; {s["id"]} without the deity', flush=True)
        if dst.is_file() and not (cut / f"{s['id']}_deity_sh.png").is_file():
            myth.make_shadow(dst, cut / f"{s['id']}_deity_sh.png")
    if not (rig / 'rays.png').is_file():
        myth.make_rays(rig / 'rays.png')
    mote = rig / 'mote.png'
    if not mote.is_file():
        yy, xx = np.mgrid[0:MOTE_PX, 0:MOTE_PX].astype(np.float32)
        r = np.sqrt((xx - MOTE_PX / 2) ** 2 + (yy - MOTE_PX / 2) ** 2) / (MOTE_PX / 2)
        a = np.clip(1 - r, 0, 1) ** 2.2
        img = np.zeros((MOTE_PX, MOTE_PX, 4), np.uint8)
        img[..., :3] = (255, 226, 150)
        img[..., 3] = (a * 230).astype(np.uint8)
        Image.fromarray(img, 'RGBA').save(mote)


# ----------------------------------------------------------------------------- text

def wrap(text, f, width):
    lines, cur = [], ''
    for w in text.split():
        trial = (cur + ' ' + w).strip()
        if cur and f.getlength(trial) > width:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def shadow_text(dr, xy, text, f, fill, anchor='la'):
    dr.text((xy[0] + 2, xy[1] + 3), text, font=f, fill=(0, 0, 0, 150), anchor=anchor)
    dr.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=2, stroke_fill=(0, 0, 0, 120))


def title_card(st, idx, path: Path):
    """Static band under the top edge: the stotra's name in Devanagari and 'Hanuman Chalisa · Chaupai 1-4 · with meaning'."""
    im = Image.new('RGBA', (W, 190), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    accent = tuple(st['accent']) + (255,)
    shadow_text(dr, (W / 2, 10), st['name_hi'], font(DEVA, 64), CREAM, anchor='ma')
    sub = f"{st['name']} \u00b7 {catalog.range_label(st, idx[0], idx[-1])} \u00b7 with meaning"
    shadow_text(dr, (W / 2, 128), sub, font(LATIN, 30), accent, anchor='ma')
    im.save(path)


def outro_card(st, path: Path):
    im = Image.new('RGBA', (W, 460), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    accent = tuple(st['accent']) + (255,)
    shadow_text(dr, (W / 2, 40), st['greeting_hi'], font(DEVA, 110), accent, anchor='ma')
    shadow_text(dr, (W / 2, 260), st['greeting'], font(LATIN, 46), CREAM, anchor='ma')
    shadow_text(dr, (W / 2, 340), 'Follow for the next verses', font(LATIN, 30), (235, 225, 210, 230), anchor='ma')
    im.save(path)


def verse_strip(verse, accent, path: Path):
    """One PNG strip per verse: row 0 = the two Devanagari lines and the meaning with nothing highlighted, row k = the
    same with word k in the accent colour. ffmpeg crops the row of the word being spoken (row_expr). Returns the tokens."""
    lines = [l.split() for l in verse['hi'].split('\n') if l.strip()]
    tokens = [t for l in lines for t in l]
    px = DEVA_PX
    fd = font(DEVA, px)
    while max(fd.getlength(' '.join(l)) for l in lines) > W - 150 and px > 36:
        px -= 2
        fd = font(DEVA, px)
    epx = EN_PX
    fe = font(LATIN, epx)
    en = wrap(verse['en'], fe, W - 190)
    while len(en) > 3 and epx > 26:
        epx -= 2
        fe = font(LATIN, epx)
        en = wrap(verse['en'], fe, W - 190)
    lh_d, lh_e = int(px * 1.72), int(epx * 1.36)
    block = 26 + len(lines) * lh_d + 18 + len(en) * lh_e + 26
    im = Image.new('RGBA', (W, ROW * (len(tokens) + 1)), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    hi = tuple(accent) + (255,)
    for r in range(len(tokens) + 1):
        top = r * ROW + 6
        dr.rounded_rectangle((40, top, W - 40, top + block), radius=30, fill=INK, outline=tuple(accent) + (120,), width=2)
        y, j = top + 26, 0
        for l in lines:
            widths = [fd.getlength(t) for t in l]
            space = fd.getlength(' ')
            x = (W - sum(widths) - space * (len(l) - 1)) / 2
            for t, wd in zip(l, widths):
                j += 1
                shadow_text(dr, (x, y), t, fd, hi if j == r else CREAM)
                x += wd + space
            y += lh_d
        y += 18
        for line in en:
            shadow_text(dr, (W / 2, y), line, fe, (236, 226, 212, 240), anchor='ma')
            y += lh_e
    im.save(path)
    return tokens


def _core(s):
    return re.sub(r'[\u0964\u0965,.!?;:\-\u2013\u2014\s"\']', '', s)


def token_times(tokens, words, start):
    """Global start time of every on-screen token, walked in order through the edge-tts words of the clip (a token edge-tts
    merged with its neighbour or did not report inherits the time before it)."""
    out, p = [], 0
    for tok in tokens:
        core, hit = _core(tok), None
        for j in range(p, min(p + 3, len(words))):
            wc = _core(words[j]['w'])
            if core and wc and (core in wc or wc in core):
                hit = j
                break
        if hit is not None:
            out.append(start + words[hit]['s'])
            p = hit + 1
        else:
            out.append(out[-1] if out else start)
    return out


def row_expr(times, end, shift):
    """ffmpeg expression (in the clip's local t) for the strip row to show: token k from its start to the next one's."""
    terms = []
    for k, a in enumerate(times):
        b = times[k + 1] if k + 1 < len(times) else end + 0.12
        if b > a:
            terms.append(f'{k + 1}*gte(t\\,{a - shift:.3f})*lt(t\\,{b - shift:.3f})')
    return '+'.join(terms) or '0'


# ----------------------------------------------------------------------------- render

def deity_layout(cut: Path):
    """Width fraction and centre y fraction of the deity: 60 % of the frame wide, feet near the bottom, never up into the panel."""
    im = Image.open(cut)
    aspect = im.height / im.width
    wpx = 0.60 * W
    if 0.955 * H - wpx * aspect < 760:
        wpx = (0.955 * H - 760) / aspect
    hpx = wpx * aspect
    return wpx / W, (0.955 * H - hpx / 2) / H, hpx


def render_scene(out: Path, st, tl, scenes, k):
    s, rig, clips = scenes[k], out / 'rig', out / 'clips'
    clips.mkdir(exist_ok=True)
    T0 = s['T']
    T1 = scenes[k + 1]['T'] if k + 1 < len(scenes) else tl['total']
    S = max(0.0, T0 - XFADE / 2)
    E = tl['total'] if k + 1 == len(scenes) else T1 + XFADE / 2 + 0.2  # a little past the cross-fade; xfade drops the rest
    d = round(E - S, 3)
    ins, fc, n = [], [], 0

    def src(path):
        nonlocal n
        ins.extend(['-loop', '1', '-framerate', str(FPS), '-t', f'{d:.3f}', '-i', str(path)])
        n += 1
        return n - 1

    kb = src(myth.prescaled(rig / f"{s['id']}_bg.png", W, H))
    fc.append(f"[{kb}:v]eq=brightness='0.03*sin(2*PI*t/2.9)':eval=frame[v0]")
    cur = 'v0'
    cut = rig / 'cut' / f"{s['id']}_deity.png"
    head = (0.5, 0.42)
    if cut.is_file():
        wf, cyf, hpx = deity_layout(cut)
        head = (0.5, cyf - hpx / H * 0.40)
    # the rays are soft: a 800 px texture turned every frame and blown up to 2400 looks like the full one at a third of the cost
    kr = src(myth.prescaled(rig / 'rays.png', 800, 800))
    fc.append(f"[{kr}:v]format=rgba,rotate=a='0.07*t':c=black@0,scale=2400:2400:flags=bilinear[rays]")
    fc.append(f'[{cur}][rays]overlay=x={head[0] * W - 1200:.0f}:y={head[1] * H - 1200:.0f}:format=auto[vr]')
    cur = 'vr'
    km = src(rig / 'mote.png')
    fc.append(f'[{km}:v]format=rgba,split={N_MOTES}' + ''.join(f'[mt{i}]' for i in range(N_MOTES)))
    rng = np.random.default_rng(k + 11)  # fixed seed: a rerun renders the same clip
    for i in range(N_MOTES):
        x0, amp, per = rng.uniform(40, W - 40), rng.uniform(14, 48), rng.uniform(2.8, 7.5)
        speed, off = rng.uniform(30, 85), rng.uniform(0, H + 90)
        x = f'{x0:.0f}+{amp:.0f}*sin(2*PI*(t+{S:.3f})/{per:.2f}+{i})'
        y = f'{H + 40}-mod({speed:.1f}*(t+{S:.3f})+{off:.0f}\\,{H + 90})'
        fc.append(f"[{cur}][mt{i}]overlay=x='{x}':y='{y}':format=auto[m{i}]")
        cur = f'm{i}'
    if cut.is_file():
        layer = {'id': 'deity', 'motion': 'breathe', 'x': 0.5, 'y': cyf, 'w': wf}
        wpx = int(round(wf * W / 2)) * 2
        kc = src(myth.prescaled(cut, wpx))
        ks = src(myth.prescaled(rig / 'cut' / f"{s['id']}_deity_sh.png", wpx))
        fc.append(myth.layer_chain(kc, layer, d))
        fc.append(f'[{ks}:v]format=rgba[h{kc}]')
        x, y = myth.layer_pos(layer, d)
        fc.append(f"[{cur}][h{kc}]overlay=x='{x}+10':y='{y}+16':format=auto[vh]")
        fc.append(f"[vh][l{kc}]overlay=x='{x}':y='{y}':format=auto[vd]")
        cur = 'vd'
    z = f'(1+0.05*(in-1)/{FPS * d:.3f})'
    mx, my = f'(W-W/{z})/2', f'(H-H/{z})/2'
    fc.append(f"[{cur}]format=gbrp,perspective=x0='{mx}':y0='{my}':x1='W-{mx}':y1='{my}':x2='{mx}':y2='H-{my}':"
              f"x3='W-{mx}':y3='H-{my}':interpolation=linear:eval=frame[vz]")
    cur = 'vz'
    kt = src(rig / 'title.png')
    fc.append(f'[{cur}][{kt}:v]overlay=x=0:y={TITLE_Y}:format=auto[vt]')
    cur = 'vt'
    for v in tl['verses']:
        if v['i'] not in s['verses']:
            continue
        strip = rig / f"strip_{v['i']:02d}.png"
        tokens = [t for l in v['hi'].split('\n') for t in l.split()]
        times = token_times(tokens, v['words'] or [], v['s'])
        kv = src(strip)
        fc.append(f"[{kv}:v]format=rgba,crop={W}:{ROW}:0:'{ROW}*({row_expr(times, v['e'], S)})'[st{v['i']}]")
        a, b = max(0.0, v['s'] - S - 0.45), v['e'] - S + 0.75
        fc.append(f"[{cur}][st{v['i']}]overlay=x=0:y={PANEL_Y}:enable='between(t\\,{a:.3f}\\,{b:.3f})':format=auto[vv{v['i']}]")
        cur = f"vv{v['i']}"
    if k + 1 == len(scenes):
        ko = src(rig / 'outro.png')
        g = tl['greet']['s'] - S - 0.35
        fc.append(f'[{ko}:v]format=rgba,fade=t=in:st={g:.3f}:d=0.9:alpha=1[outro]')
        fc.append(f"[{cur}][outro]overlay=x=0:y={PANEL_Y + 40}:enable='gte(t\\,{g:.3f})':format=auto[vo]")
        cur = 'vo'
    fades = ('fade=t=in:d=0.7,' if k == 0 else '') + (f'fade=t=out:st={d - 0.8:.3f}:d=0.8,' if k + 1 == len(scenes) else '')
    fc.append(f'[{cur}]{fades}format=yuv420p[v]')
    clip = clips / f"{s['id']}.mp4"
    t = time.time()
    myth.sh('ffmpeg', '-y', '-v', 'error', *ins, '-filter_complex', ';'.join(fc), '-map', '[v]', '-t', f'{d:.3f}',
            '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-r', str(FPS), '-an', clip, timeout=1800)
    print(f"  clip {s['id']}: {d:.1f}s ({len(s['verses'])} verses) rendered in {time.time() - t:.0f}s", flush=True)
    return clip


def assemble(out: Path, tl, scenes, clips, mix_wav):
    """Scenes cross-faded (each was rendered XFADE/2 past its boundaries, so the timeline keeps the voice's clock) + the mix."""
    final = out / 'final.mp4'
    ins = [a for c in clips for a in ('-i', str(c))]
    fc, prev = [], '0:v'
    for k in range(1, len(clips)):
        fc.append(f'[{prev}][{k}:v]xfade=transition=fade:duration={XFADE}:offset={scenes[k]["T"] - XFADE / 2:.3f}[x{k}]')
        prev = f'x{k}'
    fc.append(f'[{prev}]format=yuv420p[v]')
    myth.sh('ffmpeg', '-y', '-v', 'error', *ins, '-i', str(mix_wav), '-filter_complex', ';'.join(fc), '-map', '[v]',
            '-map', f'{len(clips)}:a', '-t', f"{tl['total']:.3f}", '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
            '-r', str(FPS), '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-movflags', '+faststart', final, timeout=1800)
    return final


def make_thumb(st, out: Path, scenes, clips):
    rig = out / 'rig'
    try:
        s = scenes[0]
        cut = rig / 'cut' / f"{s['id']}_deity.png"
        if not cut.is_file():
            raise FileNotFoundError('no deity cutout')
        thumbnail.story_poster(rig / f"{s['id']}_bg.png", cut, st['name'], out / 'thumb.jpg', rays=rig / 'rays.png', light=(0.5, 0.3))
    except Exception as e:  # a thumbnail must never fail the run
        print(f'::warning::poster thumbnail failed ({e}); using a frame grab', flush=True)
        myth.sh('ffmpeg', '-y', '-v', 'error', '-ss', '3', '-i', clips[0], '-frames:v', '1', '-q:v', '3', out / 'thumb.jpg')


def write_meta(st, sid, idx, tl, out: Path, voice, dur, pick):
    label = catalog.range_label(st, idx[0], idx[-1])
    title = f"{st['name_hi']} | {st['name']} {label} with Meaning"[:100]
    line = f"{st['name']} {label}, recited with its meaning"
    tags = list(st['tags']) + [st['deity'], 'stotra', 'mantra', 'shlok', 'hindi']
    cap = social.captions(line, tags, 'mythology')
    verses_txt = '\n\n'.join(f"{v['label']}\n{v['hi']}\n{v['en']}" for v in tl['verses'])
    body = (f"{line}.\n\n{verses_txt}\n\n{st['greeting_hi']} \u00b7 {st['greeting']}\n"
            f"Verses by {st['author']} (public domain). Voice: Hindi text-to-speech; music: synthesised tanpura and bells.\n\n")
    yt_tags = cap['caption_youtube'].split('\n\n')[-1]
    cap['description'] = cap['caption_youtube'] = (body + yt_tags)[:4900]
    meta = {'title': title, 'topic': f"{st['name']} {label}", **cap, 'summary': ' '.join(v['en'] for v in tl['verses']),
            'category': 'entertainment', 'format': 'short', 'duration': round(dur, 2), 'voice': voice,
            'generator': 'bhajan (public-domain verses, edge-tts, synthesised bed, Meta AI paintings, ffmpeg rig)',
            'language': 'hi', 'subtitles': 'hi+en', 'stotra': sid, 'deity': st['deity'], 'verses': [idx[0], idx[-1]],
            'labels': [v['label'] for v in tl['verses']], 'pick': pick}
    (out / 'meta.json').write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding='utf-8')
    return meta


# ----------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--stotra', default='', help=f"one of {', '.join(catalog.STOTRAS)}; empty = pick by trend, weekday and history")
    ap.add_argument('--start', type=int, default=None, help='0-based index of the first verse; default = after the last window in --history')
    ap.add_argument('--history', default=None, help='bhajan.json from the videos branch (what the channel already recited)')
    ap.add_argument('--voice', default=VOICE)
    ap.add_argument('--no-trending', action='store_true', help='skip the YouTube trend query (weekday + history only)')
    ap.add_argument('--weekday', type=int, default=None, help='pretend it is this weekday (0 = Monday); default = today in IST')
    ap.add_argument('--env', default=None, help='local runs: .env with META_AI_DATR / META_AI_ECTO_1_SESS')
    ap.add_argument('--placeholder', action='store_true', help='no Meta AI: gradient background and a silhouette (tests)')
    ap.add_argument('--jobs', type=int, default=2, help='scenes rendered in parallel')
    a = ap.parse_args()
    need_raqm()
    if a.env:
        myth.load_env_file(a.env)
    out = Path(a.out)
    audio, rig = out / 'audio', out / 'rig'
    for p in (audio, rig):
        p.mkdir(parents=True, exist_ok=True)
    history = json.loads(Path(a.history).read_text(encoding='utf-8')) if a.history and Path(a.history).is_file() else []
    weekday = a.weekday if a.weekday is not None else datetime.datetime.now(IST).weekday()

    plan_p = out / 'plan.json'
    plan = json.loads(plan_p.read_text(encoding='utf-8')) if plan_p.is_file() else None
    if plan and (not a.stotra or plan['stotra'] == a.stotra):
        sid, st = plan['stotra'], catalog.STOTRAS[plan['stotra']]
        idx, pick = plan['idx'], plan['pick']
        print(f"resuming {sid} {catalog.range_label(st, idx[0], idx[-1])}", flush=True)
    else:
        views = {}
        if not a.stotra and not a.no_trending:
            try:
                token = yt_token()
                views = trending(catalog.STOTRAS, token) if token else {}
                if not token:
                    print('  no YouTube credentials: picking by weekday and history', flush=True)
            except Exception as e:
                print(f'::warning::trend lookup skipped ({e})', flush=True)
        sc = scores(catalog.STOTRAS, views, weekday, history)
        sid = a.stotra or max(sc, key=lambda k: (sc[k], -len([e for e in history if e.get('stotra') == k])))
        if sid not in catalog.STOTRAS:
            raise SystemExit(f'unknown stotra {sid}; one of {", ".join(catalog.STOTRAS)}')
        st = catalog.STOTRAS[sid]
        start = a.start if a.start is not None else next_start(st, history, sid)
        pick = {'weekday': weekday, 'views': views, 'scores': sc, 'start': start}
        print(f"stotra: {sid} (score {sc.get(sid, 0):.2f}, weekday {weekday}" + (f", {views.get(sid, 0):,} views this week" if views else '') + ')', flush=True)
        idx, _ = choose_window(st, start, a.voice, audio, forced=a.start is not None)
        print(f"  verses: {catalog.range_label(st, idx[0], idx[-1])} ({len(idx)})", flush=True)
    tl = timeline(st, idx, a.voice, audio)
    scenes = scenes_of(tl)
    plan_p.write_text(json.dumps({'stotra': sid, 'idx': idx, 'pick': pick, 'timeline': tl, 'scenes': scenes}, indent=1, ensure_ascii=False), encoding='utf-8')
    print(f"  voice: {tl['total']:.1f}s, {len(scenes)} scenes", flush=True)

    mix_wav = audio / 'mix.wav'
    if not mix_wav.is_file() or mix_wav.stat().st_mtime < (audio / 'voice.wav').stat().st_mtime:
        d, nb = bed.mix(audio / 'voice.wav', mix_wav)
        print(f'  bed: {nb} bells', flush=True)

    if a.placeholder:
        placeholder_plates(st, scenes, rig)
    else:
        t0 = time.time()
        meta = myth.Meta(debug_dir=rig / 'debug')
        try:
            paint_plates(meta, st, scenes, rig)
        finally:
            meta.stop()
        print(f'  Meta AI work done in {time.time() - t0:.0f}s', flush=True)
    cut_plates(scenes, rig)
    title_card(st, idx, rig / 'title.png')
    outro_card(st, rig / 'outro.png')
    for v in tl['verses']:
        verse_strip(v, st['accent'], rig / f"strip_{v['i']:02d}.png")

    t1 = time.time()
    with ThreadPoolExecutor(max_workers=max(1, min(a.jobs, len(scenes)))) as ex:
        clips = [f.result() for f in [ex.submit(render_scene, out, st, tl, scenes, k) for k in range(len(scenes))]]
    print(f'  rendered {len(clips)} scenes in {time.time() - t1:.0f}s', flush=True)
    final = assemble(out, tl, scenes, clips, mix_wav)
    make_thumb(st, out, scenes, clips)
    dur = myth.probe_duration(final)
    meta = write_meta(st, sid, idx, tl, out, a.voice, dur, pick)
    print(f'final: {final}  {dur:.1f}s  "{meta["title"]}"', flush=True)
    slug = re.sub(r'[^a-z0-9]+', '-', f"{sid} {catalog.range_label(st, idx[0], idx[-1])}".lower()).strip('-')[:50]
    if gh := os.environ.get('GITHUB_OUTPUT'):
        with open(gh, 'a', encoding='utf-8') as f:
            f.write(f"slug={slug}\ntitle={meta['title']}\ntopic={meta['topic']}\nduration={dur:.1f}\n")


if __name__ == '__main__':
    main()
