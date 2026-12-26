#!/usr/bin/env python3
"""Poster-style thumbnails, composed for the purpose instead of cut out of the video, each with a catchy title.

story_poster  mythology shorts: the scene's background plate darkened, the divine rays, the hero cutout blown up and
              bottom-anchored like a film poster, and a 2-4 word hook set in Yatra One (a Devanagari-flavoured Latin face).
facts_poster  explainer videos: the hook drawing zoomed in with the question stacked on highlighter blocks in Poppins.
folk_poster   folk-art stories: the story's own picture drawn again for the poster (pipeline/folk/make_thumb.py: one
              figure, large, no spoken words on it) with the title in the Short's own white and gold.
title_poster  the poster of last resort for any video: a frame of it pushed back, the title across it.
The stickman reel draws its poster in its own kit (pipeline/stick/make_thumb.py, the Thumb composition).

catchy_title  the words on a poster: an LLM is asked for a few words about the video that make a viewer stop (a story:
              2 to 5 words; a fact reel: its question, whole, so that the cover says what is being asked); the video's
              own title stands in when no model answers.
ensure        the last step of the Thumbnail stage of every generate workflow: a video leaves with a designed poster
              that carries a title, never with a bare frame. Every poster is saved with a note next to it
              (thumb.json: kind, title, who made it, the file's sha1); a thumb.jpg without a matching note is a frame
              grab some fallback wrote, and gets the title poster.

CLI:
  thumbnail.py ensure --thumb work/thumb.jpg [--meta work/meta.json | --title "..."] [--video work/final.mp4]
  thumbnail.py story --bg rig/s3_bg.png --cut rig/cut/s3_hero.png [--rays rig/rays.png --light 0.5 0.2] --text "Shiva Heard Him" --out thumb.jpg
  thumbnail.py facts --frame hook.jpg --text "Why do you see lightning before thunder?" [--palette default] --out thumb.jpg
  thumbnail.py folk --art picture.png --text "The Mountains Had Wings" [--band 0.15 0.42] --out thumb.jpg
  thumbnail.py title --frame frame.jpg --text "A Cloud Weighs What?" --out thumb.jpg
"""
import argparse, hashlib, json, os, re, subprocess, sys, tempfile, threading
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
FONT_DIRS = [HERE / 'fonts', HERE.parent / '.github' / 'skills' / 'folk-art-video' / 'fonts']
STORY_FONT, FACTS_FONT = 'YatraOne-Regular.ttf', 'Poppins-Bold.ttf'

# Where the words of a portrait poster stand. Instagram's profile grid shows the middle 3:4 of a 9:16 cover (the top
# and the bottom eighth are cut off) and YouTube writes the video's own title over the foot of a Short's thumbnail, so
# a title stays between these two lines; the picture may run past them.
SAFE_TOP, SAFE_BOTTOM = 0.15, 0.85
WHITE, GOLD, EDGE = (255, 250, 238), (255, 206, 64), (26, 14, 44)   # the folk-art Short's own words (folk2d/overlay.py)
# a title on a poster: (fewest, most words), most characters. A story gets a short hook. A fact reel gets its question
# and that has to be whole: on 26 Dec 2026 the first cover read "Never Goes Bad?", which does not say what never goes
# bad; "Which Food Never Goes Bad?" does, and needs the room.
TITLE_LIMITS = {'story': ((2, 5), 26), 'fact': ((3, 8), 44)}
ASKS = frozenset('which what how why who whose where when can could do does did is are was were will would should has have'.split())
LEAD_IN = re.compile(r'^(?:did you know|do you know|can you guess|have you ever wondered|ever wondered|guess)\b[\s,:]*(?:that\b\s*)?', re.I)
TITLE_DEADLINE = 75                     # seconds the whole ask may take: a render job does not wait on a stalled model

INK = (42, 15, 30)          # plum, the mythology channel's shadow colour
CREAM = (246, 231, 200)
SAFFRON = (242, 163, 58)
GLOW = (255, 186, 90)

FACT_PALETTES = {   # mirrors pipeline/explainer/make_video.py PALETTES: ink = scene background, block = highlighter colour
    'default': dict(ink=(26, 26, 46), block=(249, 237, 105)),
    'warm': dict(ink=(45, 27, 46), block=(254, 202, 87)),
    'ocean': dict(ink=(10, 22, 40), block=(116, 185, 255)),
    'nature': dict(ink=(26, 46, 26), block=(255, 234, 167)),
}


def font_path(name):
    for d in FONT_DIRS:
        if (d / name).is_file():
            return str(d / name)
    for d in FONT_DIRS:
        if (d / FACTS_FONT).is_file():
            return str(d / FACTS_FONT)
    raise FileNotFoundError(f'{name} not found in {", ".join(map(str, FONT_DIRS))}')


def wrap(text, max_chars, max_lines):
    """Greedy word wrap; widens the line when the text would not fit in max_lines."""
    words = text.split()
    while True:
        lines, cur = [], ''
        for w in words:
            if cur and len(cur) + 1 + len(w) > max_chars:
                lines.append(cur); cur = w
            else:
                cur = f'{cur} {w}'.strip()
        if cur:
            lines.append(cur)
        if len(lines) <= max_lines:
            return lines
        max_chars += 2


def fit_font(path, lines, max_w, max_h, start, floor=60, leading=1.0):
    size = start
    while size > floor:
        f = ImageFont.truetype(path, size)
        if max(f.getlength(l) for l in lines) <= max_w and size * leading * len(lines) <= max_h:
            return f
        size -= 4
    return ImageFont.truetype(path, floor)


def cover(img, W, H, zoom=1.0, anchor=(0.5, 0.5)):
    s = max(W / img.width, H / img.height) * zoom
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    left = min(max(round(img.width * anchor[0] - W / 2), 0), img.width - W)
    top = min(max(round(img.height * anchor[1] - H / 2), 0), img.height - H)
    return img.crop((left, top, left + W, top + H))


def vgradient(W, H, color, stops):
    """Vertical alpha ramp: stops = [(y_frac, alpha), ...] sorted by y."""
    g = Image.new('L', (1, H))
    px = g.load()
    for y in range(H):
        f = y / (H - 1)
        a = stops[0][1] if f <= stops[0][0] else stops[-1][1]
        for (y0, a0), (y1, a1) in zip(stops, stops[1:]):
            if y0 <= f <= y1:
                t = (f - y0) / max(y1 - y0, 1e-6)
                t = t * t * (3 - 2 * t)
                a = a0 + (a1 - a0) * t
        px[0, y] = int(a)
    layer = Image.new('RGBA', (W, H), color + (0,))
    layer.putalpha(g.resize((W, H)))
    return layer


def radial_glow(W, H, center, radius, color, peak):
    small = Image.new('L', (W // 8, H // 8), 0)
    d = ImageDraw.Draw(small)
    cx, cy, r = center[0] / 8, center[1] / 8, radius / 8
    for i in range(24, 0, -1):
        rr = r * i / 24
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=int(peak * (1 - i / 24) ** 1.6))
    mask = small.filter(ImageFilter.GaussianBlur(r / 6)).resize((W, H), Image.BILINEAR)
    layer = Image.new('RGBA', (W, H), color + (0,))
    layer.putalpha(mask)
    return layer


def save_jpeg(img, out, limit=2_000_000):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    q = 92
    while True:
        img.convert('RGB').save(out, 'JPEG', quality=q, optimize=True, progressive=True)
        if out.stat().st_size < limit or q <= 60:
            return out
        q -= 6


def sha1(path):
    return hashlib.sha1(Path(path).read_bytes()).hexdigest()


def note_path(thumb):
    return Path(thumb).with_suffix('.json')


def save_poster(img, out, title, by):
    """save_jpeg plus the note next to the file: this is a designed poster, the title it carries, who made it. The sha1
    ties the note to this very file, so a frame grab written over the poster later is not taken for one."""
    out = save_jpeg(img, out)
    note_path(out).write_text(json.dumps({'kind': 'poster', 'by': by, 'title': title, 'size': list(img.size), 'sha1': sha1(out)},
                                         ensure_ascii=False), encoding='utf-8')
    return out


def read_note(thumb):
    """The note of the poster at `thumb`, None when there is none or it belongs to another file."""
    thumb = Path(thumb)
    try:
        note = json.loads(note_path(thumb).read_text(encoding='utf-8'))
        return note if isinstance(note, dict) and note.get('sha1') == sha1(thumb) else None
    except (OSError, ValueError):
        return None


# ----------------------------------------------------------------------------- the title

def _stem(word):
    word = re.sub(r'[^a-z0-9]', '', str(word).lower())
    return word[:-1] if len(word) > 3 and word.endswith('s') else word


def clean_title(text):
    """One line: no hashtags, no emojis, no quotation marks round it, no full stop at its end."""
    t = re.sub(r'#\w+', ' ', str(text or '')).replace('\u2019', "'")
    t = re.sub(r"[^\w\s'?!&,:.\-]", ' ', t)
    return ' '.join(t.split()).strip(" .,:;-'")


def plain_question(text):
    """A question without its lead-in: "Did you know which animal has fingerprints?" -> "Which animal has fingerprints?".
    Left as it is when what follows the lead-in is not a question by itself."""
    t = clean_title(text)
    rest = LEAD_IN.sub('', t, count=1)
    if rest != t and rest.split() and rest.split()[0].lower() in ASKS:
        t = rest[:1].upper() + rest[1:]
    return t


def title_problems(text, avoid=(), kind='story'):
    """What keeps a title off the poster, [] when it can go on. `avoid` = words that would give the answer away.
    kind 'fact': the title is the reel's question and has to be a whole one."""
    (lo, hi), chars = TITLE_LIMITS.get(kind, TITLE_LIMITS['story'])
    words, problems = text.split(), []
    if not lo <= len(words) <= hi:
        problems.append(f'it has {len(words)} words, need {lo} to {hi}')
    if len(text) > chars:
        problems.append(f'it has {len(text)} characters, at most {chars}')
    if kind == 'fact' and not (text.endswith('?') and words and words[0].lower() in ASKS):
        problems.append('it is not a whole question: it has to start with a question word (Which, What, How, Why ...), '
                        'say what it asks about, and end with "?"')
    said = {_stem(w) for w in text.split()}
    told = sorted(w for w in {_stem(a) for a in avoid} if w and w in said)
    if told:
        problems.append('it gives the answer away (' + ', '.join(told) + ')')
    return problems


TITLE_SYSTEM = 'You write the few words that stand on a video thumbnail. Reply with ONE JSON object only, no markdown.'
TITLE_PROMPT = '''Video title: {title}
Narration of the video:
{script}

Write the title that stands on this Short's thumbnail: the words that make someone who is scrolling stop and tap.
- {lo} to {hi} words, at most {chars} characters in total. Title Case. No hashtags, no emojis, no quotation marks.
- It has to make sense by itself to someone who has not seen the video: a whole phrase, never a clipped piece of one.
- Words a ten-year-old knows.
{rule}
Return JSON: {{"title": "<the thumbnail title>"}}'''
TITLE_RULES = {
    'story': '- It is about THIS story: name the character or the strange thing at its heart. A promise or a puzzle, not a '
             'summary and not the full title again. Do not give the ending away. The form, from other stories: '
             '"The Mountains Had Wings", "A Curse on the King", "Why Shiva Drank Poison".',
    'fact': '- The video asks a question and answers it a few seconds in. Write that question, whole and as short as it can '
            'be said. It starts with a question word, names what it asks about (which food, which animal, which planet) and '
            'ends with "?". No lead-in such as "Did you know" or "Can you guess". Never give the answer away{avoid}.\n'
            '- Right: "Which Food Never Goes Bad?", "Which Animal Sleeps Standing Up?", "How Much Does a Cloud Weigh?". '
            'Wrong, because they do not say what: "Never Goes Bad?", "Sleeps Standing Up?".',
}


def catchy_title(title, script='', kind='story', avoid=(), provider='auto', model=''):
    """(the words for the poster, who wrote them). An LLM is asked for a catchy title about the video (kind 'story')
    or for the reel's question said whole and short (kind 'fact'): the generators' own fallback chain, two tries,
    TITLE_DEADLINE seconds in all. When none answers with a usable one, the video's own
    title goes on the poster, which wraps and shrinks it to fit. Never raises."""
    title = clean_title(title)
    try:
        for p in (HERE, HERE / 'notebooklm'):
            if str(p) not in sys.path:
                sys.path.insert(0, str(p))
        from generate_story import DEFAULT_MODEL, call_with_fallback
        from make_meta import parse_answer
    except Exception as e:  # requests is not installed, ...
        print(f'thumbnail title: no LLM here ({type(e).__name__}: {e}); the video title goes on the poster', flush=True)
        return title, 'video title'
    provider = 'gemini' if provider in ('', 'auto') else provider
    model = model or DEFAULT_MODEL.get(provider, '')
    words = sorted({_stem(a) for a in avoid} - {''})
    rule = TITLE_RULES.get(kind, TITLE_RULES['story']).format(avoid=f' (none of these words: {", ".join(words)})' if words else '')
    (lo, hi), chars = TITLE_LIMITS.get(kind, TITLE_LIMITS['story'])
    messages = [{'role': 'user', 'content': TITLE_PROMPT.format(title=title, script=str(script)[:4000], lo=lo, hi=hi, chars=chars, rule=rule)}]
    got = {}

    def ask():
        try:
            for _ in range(2):
                reply, _usage, p, m = call_with_fallback(provider, model, TITLE_SYSTEM, messages, 600)
                cand = clean_title(parse_answer(reply).get('title'))
                problems = title_problems(cand, avoid, kind) if cand else ['the reply had no "title"']
                if not problems:
                    got['title'], got['by'] = cand, f'{p} {m}'
                    return
                got['why'] = f'"{cand}": ' + '; '.join(problems)
                messages.extend([{'role': 'assistant', 'content': reply},
                                 {'role': 'user', 'content': 'That title cannot be used: ' + '; '.join(problems) + '. Return the JSON again with another one.'}])
        except (Exception, SystemExit) as e:   # SystemExit: no model answered
            got['why'] = str(e) if isinstance(e, SystemExit) else f'{type(e).__name__}: {e}'

    # a daemon thread: a request that still hangs after the deadline must not keep the step alive either
    t = threading.Thread(target=ask, daemon=True)
    t.start(); t.join(TITLE_DEADLINE)
    if 'title' in got:
        print(f'thumbnail title: "{got["title"]}" by {got["by"]}', flush=True)
        return got['title'], got['by']
    why = ' '.join(str(got.get('why', f'no answer within {TITLE_DEADLINE} s')).split())[:200]
    print(f'::warning title=Thumbnail title::no catchy title from an LLM ({why}); the video title goes on the poster', flush=True)
    return title, 'video title'


def layout_title(text, path, max_w, max_h, max_lines=3, cap=10_000, leading=1.06):
    """(lines, font size): the wrapping of `text` that lets it stand largest inside max_w x max_h."""
    probe = ImageFont.truetype(path, 100)
    words = text.split() or ['']
    best = None
    for width in range(max(len(w) for w in words), len(text) + 1):
        lines, cur = [], ''
        for w in words:
            if cur and len(cur) + 1 + len(w) > width:
                lines.append(cur); cur = w
            else:
                cur = f'{cur} {w}'.strip()
        lines.append(cur)
        if len(lines) > max_lines:
            continue
        size = min(100 * max_w / max(1.0, max(probe.getlength(l) for l in lines)), max_h / (leading * len(lines)), cap)
        if best is None or size > best[1] + 0.5:
            best = (lines, size)
    return best[0], max(12, int(best[1]))


def key_word(words):
    """Index of the word of a title that is set in the accent colour: its longest (the later one of two alike), -1
    for a title of one word."""
    bare = [re.sub(r'[^A-Za-z0-9]', '', w) for w in words]
    return max(range(len(words)), key=lambda i: (len(bare[i]), i)) if len(words) > 1 else -1


def put_title(img, title, band, font_name=FACTS_FONT, upper=True, max_lines=3, fill=WHITE, accent=GOLD, edge=EDGE, side=0.07):
    """Write the title into the band (top, bottom: shares of the height) of an RGBA image, centred and as large as the
    band allows: `fill` with its longest word in `accent`, a dark edge and a soft shadow, so it reads over any picture.
    Returns (lines, font size)."""
    W, H = img.size
    text = clean_title(title) or 'Watch This'
    text = text.upper() if upper else text
    leading = 1.06
    top, bottom = band[0] * H, band[1] * H
    path = font_path(font_name)
    lines, size = layout_title(text, path, W * (1 - 2 * side), (bottom - top) * 0.96, max_lines if len(text) <= 34 else max_lines + 1,
                               cap=W * 0.22, leading=leading)
    font = ImageFont.truetype(path, size)
    mark = key_word(text.split())
    lh, sw = size * leading, max(3, int(size * 0.07))
    y0 = top + ((bottom - top) - lh * len(lines)) / 2
    spots, n = [], 0
    for i, line in enumerate(lines):
        x = (W - font.getlength(line)) / 2
        for w in line.split():
            spots.append((x, y0 + i * lh, w, accent if n == mark else fill))
            x += font.getlength(w + ' '); n += 1
    shade = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for x, y, w, _ in spots:
        sd.text((x, y), w, font=font, fill=edge + (255,), stroke_width=sw, stroke_fill=edge + (255,))
    shade = shade.filter(ImageFilter.GaussianBlur(size * 0.09))
    shade.putalpha(shade.getchannel('A').point(lambda a: int(a * 0.75)))
    img.alpha_composite(shade, (0, int(size * 0.07)))
    d = ImageDraw.Draw(img)
    for x, y, w, colour in spots:
        d.text((x, y), w, font=font, fill=colour + (255,), stroke_width=sw, stroke_fill=edge + (255,))
    return lines, size


# ----------------------------------------------------------------------------- folk-art story

def folk_poster(art, title, out, band=(SAFE_TOP, 0.42), by='story', W=1080, H=1920):
    """art: the story's picture drawn for the poster, without words (PIL image or path); band: where the title stands,
    (top, bottom) as shares of the height, chosen by the caller so that it is clear of the figure's face. The picture
    is pushed back under the words, and the title is written in the Short's own white and gold."""
    art = Image.open(art) if not isinstance(art, Image.Image) else art
    img = cover(art.convert('RGB'), W, H).convert('RGBA')
    b0, b1 = band
    if b0 < 0.5:    # words above the figure: dark from the top edge down to just under them
        stops = [(0.0, 150), (b0, 190), (b1, 150), (min(0.999, b1 + 0.16), 0), (1.0, 0)]
    else:           # words under the face: dark from just above them to the foot of the poster
        stops = [(0.0, 0), (max(0.001, b0 - 0.16), 0), (b0, 150), (b1, 190), (1.0, 205)]
    img.alpha_composite(vgradient(W, H, EDGE, stops))
    put_title(img, title, band)
    return save_poster(img, out, title, by)


# ----------------------------------------------------------------------------- any video

def title_poster(frame, title, out, by='title poster'):
    """The poster of last resort, for a video whose own poster could not be made: a frame of it pushed far back (blurred
    and darkened, so the caption burnt into it no longer reads) and the title across the middle."""
    frame = Image.open(frame) if not isinstance(frame, Image.Image) else frame
    portrait = frame.height >= frame.width
    W, H = (1080, 1920) if portrait else (1280, 720)
    img = cover(frame.convert('RGB'), W, H, zoom=1.08).filter(ImageFilter.GaussianBlur(W * 0.035)).convert('RGBA')
    img = Image.blend(img, Image.new('RGBA', (W, H), EDGE + (255,)), 0.5)
    put_title(img, title, (0.26, 0.66) if portrait else (0.12, 0.88), max_lines=4)
    return save_poster(img, out, title, by)


def ensure(thumb, title='', video='', by=''):
    """(note, built): the poster at `thumb` as it stands afterwards and whether it had to be built here. A thumb.jpg
    with its own note is a designed poster and is left alone. Anything else is a frame some fallback wrote, or nothing
    at all: the title poster is made from it (or from a frame of `video`)."""
    thumb = Path(thumb)
    note = read_note(thumb)
    if note and note.get('kind') == 'poster':
        return note, False
    frame = None
    if thumb.is_file():
        try:
            frame = Image.open(thumb); frame.load()
        except Exception:
            frame = None
    if frame is None and video and Path(video).is_file():
        with tempfile.TemporaryDirectory() as tmp:
            shot = Path(tmp) / 'frame.jpg'
            dur = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(video)],
                                 capture_output=True, text=True).stdout.strip()
            at = float(dur) * 0.3 if dur.replace('.', '', 1).isdigit() else 1.0
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{at:.2f}', '-i', str(video), '-frames:v', '1', '-q:v', '2', str(shot)], check=True)
            frame = Image.open(shot); frame.load()
    if frame is None:
        raise FileNotFoundError(f'no thumbnail at {thumb} and no video to take a frame from')
    title_poster(frame, title, thumb, by=by or 'title poster')
    return read_note(thumb), True


# ----------------------------------------------------------------------------- mythology

def story_poster(bg, cut, hook, out, rays=None, light=None, W=1080, H=1920):
    """bg / cut / rays: PIL images or paths. light = (x, y) frame fractions of the divine light source, None = behind the hero."""
    bg = Image.open(bg) if not isinstance(bg, Image.Image) else bg
    cut = Image.open(cut) if not isinstance(cut, Image.Image) else cut
    img = cover(bg.convert('RGB'), W, H, zoom=1.06).convert('RGBA')
    # push the painting back: darker and a touch less saturated so the cream type and the lit hero carry the frame
    img = Image.blend(img, Image.new('RGBA', (W, H), INK + (255,)), 0.22)
    img.alpha_composite(vgradient(W, H, INK, [(0.0, 150), (0.46, 0), (0.72, 0), (1.0, 170)]))

    # hero: 84 % of the width; a tall full-body figure keeps its head in the lower two thirds and lets the feet run
    # off the bottom edge like a poster
    cut = cut.convert('RGBA')
    bbox = cut.getbbox()
    if bbox:
        cut = cut.crop(bbox)
    aspect = cut.width / cut.height
    hw = int(W * (0.98 if aspect > 1.1 else 0.84))
    hh = int(hw / aspect)
    top_min = int(H * 0.43)
    if hh > H - top_min:
        hy = top_min
    else:
        hy = H - hh + int(H * 0.012)
    hx = (W - hw) // 2
    hero = cut.resize((hw, hh), Image.LANCZOS)

    lx, ly = (light[0] * W, light[1] * H) if light else (W / 2, hy + hh * 0.18)
    img.alpha_composite(radial_glow(W, H, (lx, ly), W * 0.9, GLOW, 150))
    if rays:
        rays = Image.open(rays) if not isinstance(rays, Image.Image) else rays
        rs = int(W * 2.2)
        r = rays.convert('RGBA').resize((rs, rs), Image.BILINEAR)
        r.putalpha(r.getchannel('A').point(lambda a: int(a * 0.75)))
        img.alpha_composite(r, (int(lx - rs / 2), int(ly - rs / 2)))

    # hook: cream Yatra One over the darkened sky, with a plum edge so it still reads over a bright plate
    path = font_path(STORY_FONT)
    lines = wrap(hook, 11, 3)
    pad = int(W * 0.07)
    font = fit_font(path, lines, W - 2 * pad, H * 0.26, int(W * 0.22), floor=90, leading=0.98)
    lh = font.size * 0.98
    y = int(H * SAFE_TOP)   # until 26 Dec 2026 the hook began at 7.5 %, in the strip Instagram's grid cuts off
    text = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(text)
    for i, line in enumerate(lines):
        x = (W - font.getlength(line)) / 2
        td.text((x, y + i * lh), line, font=font, fill=INK + (255,), stroke_width=int(font.size * 0.06), stroke_fill=INK + (255,))
    shadow = text.filter(ImageFilter.GaussianBlur(font.size * 0.07))
    shadow.putalpha(shadow.getchannel('A').point(lambda a: int(a * 0.7)))
    img.alpha_composite(shadow, (0, int(font.size * 0.08)))
    img.alpha_composite(text)
    td2 = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        x = (W - font.getlength(line)) / 2
        td2.text((x, y + i * lh), line, font=font, fill=CREAM + (255,))

    # hero shadow then hero
    sil = Image.new('RGBA', hero.size, INK + (255,))
    sil.putalpha(hero.getchannel('A'))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh.alpha_composite(sil, (hx + 22, hy + 30))
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    sh.putalpha(sh.getchannel('A').point(lambda a: int(a * 0.55)))
    img.alpha_composite(sh)
    img.alpha_composite(hero, (hx, hy))

    # a thin saffron frame inset from the edge: the one piece of channel chrome, same on every poster
    d = ImageDraw.Draw(img)
    m, t = int(W * 0.028), 6
    d.rectangle((m, m, W - m, H - m), outline=SAFFRON + (255,), width=t)
    return save_poster(img, out, hook, 'mythology')


# ----------------------------------------------------------------------------- explainer

def stage_background(frame):
    """The stage behind the drawing is a flat colour or a vertical gradient: read it off the left edge, row by row."""
    return frame.crop((0, 0, 6, frame.height)).resize((1, frame.height), Image.BOX)


def drawing_mask(frame, bgcol, tol=22, speck=9):
    """Where the drawing is: pixels that differ from the stage background, with specks (stars, dust, thin rain lines)
    eroded away so a starfield does not count as the drawing. Returned at quarter resolution."""
    diff = ImageChops.difference(frame, bgcol.resize(frame.size)).convert('L')
    small = diff.resize((frame.width // 4, frame.height // 4), Image.BOX).point(lambda v: 255 if v > tol else 0)
    return small.filter(ImageFilter.MinFilter(speck)).filter(ImageFilter.MaxFilter(speck + 6))


def drawing_bbox(frame, bgcol):
    """Box around the dense part of the drawing. frame may be a 2x screenshot."""
    box = drawing_mask(frame, bgcol).getbbox()
    if not box:
        return (0, 0, frame.width, frame.height)
    return tuple(min(max(v * 4 + o, 0), lim) for v, o, lim in zip(box, (-12, -12, 12, 12), (frame.width, frame.height) * 2))


def facts_poster(frame, question, out, palette='default', W=None, H=None):
    """frame: the hook-scene screenshot without caption or labels (PIL image or path; a 2x render keeps the lines crisp),
    question: the video's title. The drawing is re-fitted into the space left under the question."""
    frame = Image.open(frame) if not isinstance(frame, Image.Image) else frame
    frame = frame.convert('RGB')
    W, H = W or frame.width, H or frame.height
    portrait = H > W
    pal = FACT_PALETTES.get(palette, FACT_PALETTES['default'])
    bgcol = stage_background(frame)
    path = font_path(FACTS_FONT)
    img = bgcol.resize((W, H), Image.BILINEAR)
    d = ImageDraw.Draw(img)

    if portrait:
        lines = wrap(question, 13, 4)
        pad = int(W * 0.06)
        font = fit_font(path, lines, W - 2 * pad - int(W * 0.1), H * 0.30, int(W * 0.125), floor=64, leading=1.22)
        x0, y = pad, int(H * SAFE_TOP)   # until 26 Dec 2026 the question began at 6 %, in the strip Instagram's grid cuts off
        region = (int(W * 0.04), int(y + font.size * 1.22 * len(lines) + H * 0.04), int(W * 0.96), int(H * 0.93))
    else:
        lines = wrap(question, 16, 4)
        pad = int(W * 0.05)
        font = fit_font(path, lines, W * 0.46, H * 0.80, int(W * 0.062), floor=48, leading=1.22)
        x0, y = pad, int((H - font.size * 1.22 * len(lines)) / 2)
        region = (int(W * 0.52), int(H * 0.06), int(W * 0.97), int(H * 0.94))

    # the drawing, as big as the region allows (capped so a tiny icon does not turn into a blurry giant); pasted with
    # a mask so the stage gradient under it stays continuous
    bx0, by0, bx1, by1 = drawing_bbox(frame, bgcol)
    art = frame.crop((bx0, by0, bx1, by1))
    mask = ImageChops.difference(art, bgcol.resize(frame.size).crop((bx0, by0, bx1, by1))).convert('L')
    mask = mask.point(lambda v: 255 if v > 12 else 0).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(9))
    mask = mask.filter(ImageFilter.GaussianBlur(1.5))
    rw, rh = region[2] - region[0], region[3] - region[1]
    s = min(rw / art.width, rh / art.height, 1.7 * W / frame.width)
    size = (max(1, int(art.width * s)), max(1, int(art.height * s)))
    img.paste(art.resize(size, Image.LANCZOS), (region[0] + (rw - size[0]) // 2, region[1] + (rh - size[1]) // 2),
              mask.resize(size, Image.LANCZOS))

    # the question on highlighter blocks, one per line, ragged like a marker over the sketch; blocks first so a
    # descender never hides under the next line's block
    lh = font.size * 1.22
    bxp, byp = int(font.size * 0.28), int(font.size * 0.12)
    asc, desc = font.getmetrics()
    for i, line in enumerate(lines):
        ty = y + i * lh
        d.rectangle((x0, ty - byp, x0 + font.getlength(line) + 2 * bxp, ty + asc + desc * 0.7 + byp), fill=pal['block'])
    for i, line in enumerate(lines):
        d.text((x0 + bxp, y + i * lh), line, font=font, fill=pal['ink'])
    return save_poster(img, out, question, 'fact')


# ----------------------------------------------------------------------------- CLI

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='kind', required=True)
    s = sub.add_parser('story')
    s.add_argument('--bg', required=True); s.add_argument('--cut', required=True); s.add_argument('--rays')
    s.add_argument('--light', nargs=2, type=float); s.add_argument('--text', required=True); s.add_argument('--out', required=True)
    f = sub.add_parser('facts')
    f.add_argument('--frame', required=True); f.add_argument('--text', required=True)
    f.add_argument('--palette', default='default', choices=sorted(FACT_PALETTES)); f.add_argument('--out', required=True)
    k = sub.add_parser('folk')
    k.add_argument('--art', required=True); k.add_argument('--text', required=True)
    k.add_argument('--band', nargs=2, type=float, default=[SAFE_TOP, 0.42]); k.add_argument('--out', required=True)
    t = sub.add_parser('title')
    t.add_argument('--frame', required=True); t.add_argument('--text', required=True); t.add_argument('--out', required=True)
    e = sub.add_parser('ensure', help='the last step of a Thumbnail stage: a designed poster with a title, never a bare frame')
    e.add_argument('--thumb', required=True); e.add_argument('--meta', default='', help='meta.json of the video: its title goes on a poster built here')
    e.add_argument('--title', default=''); e.add_argument('--video', default='', help='where a frame comes from when there is no thumb.jpg at all')
    a = ap.parse_args()
    if a.kind == 'ensure':
        return ensure_cli(a)
    if a.kind == 'story':
        out = story_poster(a.bg, a.cut, a.text, a.out, rays=a.rays, light=tuple(a.light) if a.light else None)
    elif a.kind == 'folk':
        out = folk_poster(a.art, a.text, a.out, band=tuple(a.band))
    elif a.kind == 'title':
        out = title_poster(a.frame, a.text, a.out)
    else:
        out = facts_poster(a.frame, a.text, a.out, a.palette)
    print(f'{out} {Path(out).stat().st_size // 1024} KB')


def ensure_cli(a):
    """Never fails the job: a video that is made goes out, with the best thumbnail there is."""
    title = a.title
    if not title and a.meta:
        try:
            meta = json.loads(Path(a.meta).read_text(encoding='utf-8'))
            title = str(meta.get('title') or meta.get('topic') or '')
        except (OSError, ValueError):
            title = ''
    try:
        note, built = ensure(a.thumb, title or 'Watch This', a.video)
    except Exception as e:
        print(f'::warning title=Thumbnail::no thumbnail could be made ({type(e).__name__}: {e}); the video goes out without one', flush=True)
        return
    kb = Path(a.thumb).stat().st_size // 1024
    size = 'x'.join(str(v) for v in note.get('size', []))
    if built:
        print(f'::warning title=Thumbnail::the designed poster of this video was not made; a title poster was built from a frame instead', flush=True)
    print(f'thumbnail: {"title poster built from a frame" if built else "designed poster"} ({note.get("by")}), "{note.get("title")}", {size}, {kb} KB', flush=True)
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a', encoding='utf-8') as f:
            f.write('### Thumbnail\n\n| | |\n|---|---|\n'
                    f'| Kind | {"title poster built from a frame (the designed poster was not made)" if built else "designed poster"}, {note.get("by")} |\n'
                    f'| Title on it | {str(note.get("title")).replace("|", "/")} |\n| File | {size}, {kb} KB |\n\n')


if __name__ == '__main__':
    main()
