#!/usr/bin/env python3
"""The stick-figure engine of the stickman reel (.github/skills/stick-figure): an LLM writes the shots of a fact reel
as canvas code on the kit (shots.js) and lists the objects it shows (objects.json); every object is then drawn as an
SVG illustration by its own LLM call, as in the classic engine. Nothing is taken on trust: the shots are run in
headless Chrome and what they draw is measured (errors, speed, flat frames, motion, where every figure, object and
word stands), and only a reel that passes is written.

usage:
  generate_figure_reel.py --topic T --narration work/narration.json --reel work/reel --kit .github/skills/stick-figure \
        --slug my-fact [--notes ...] [--provider auto|gemini|...] [--model M] [--attempts 4] [--chrome PATH]
  generate_figure_reel.py --check-only --fact <kit>/facts/<slug> --reel work/reel --kit <kit>      no LLM: every check on a written fact
  generate_figure_reel.py --build-only --fact <kit>/facts/<slug> --reel work/reel --kit <kit>      only assemble <reel>/web for a render

--reel is a scratch folder: <reel>/web is the page the engine renders (engine/web + this reel's shots.js, objects.js,
words.js). On success the fact is written to <kit>/facts/<slug>/ (shots.js, objects.json, objects.js, narration.json,
meta.json, cues.json).
"""
import argparse, json, os, re, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

W, H = 1080, 1920
SAFE = (40, 150, 1040, 1250)      # left, top, right, bottom of where a face, a picture or a word may stand (captions below)
OBJ_BIG = 380                     # every object is shown at least once this wide (px of the 1080 frame)
OBJ_SEEN = 150                    # smaller copies (a rain of them, a grid) are not compared with anything
SHOT_MIN, SHOT_MAX = 1.0, 9.0
SLOW_MS = 400                     # a shot whose frames take longer than this on average is too slow to render (blur, thousands of shapes)
MOTION_MIN = 0.5                  # % of the picture's pixels that change between 30 % and 70 % of a shot
TEXT_MAX = 26                     # characters of one on-screen text; the captions carry the sentence
SHARE = {'head': 0.2, 'word': 0.15, 'picture': 0.35}
SFX_NAMES = {'pop', 'whoosh', 'thud', 'boing', 'ding', 'sparkle', 'tick', 'riser', 'tada', 'stamp', 'heartbeat', 'scribble'}
OBJ_NAME = re.compile(r'^[a-z][a-z0-9-]{1,23}$')
OBJ_MIN, OBJ_MAX = 2, 6
# what a shot has no business with: the page it runs in, the network, the clock, chance (frames are rendered by several
# workers, so the same second must give the same picture)
BANNED = ('fetch', 'XMLHttpRequest', 'WebSocket', 'Image', 'importScripts', 'eval', 'Function', 'require', 'import', 'localStorage', 'sessionStorage',
          'indexedDB', 'document', 'navigator', 'location', 'postMessage', 'Worker', 'setTimeout', 'setInterval', 'requestAnimationFrame',
          'alert', 'Date', 'performance')
NODE = 'node'


def G():
    """generate_stick_reel: the LLM client, the object illustrator and the narration readers are shared with the classic
    engine. Imported late, so that the checks work where `requests` is not installed."""
    import generate_stick_reel
    return generate_stick_reel


def read(p):
    return Path(p).read_text(encoding='utf-8')


# ---------------------------------------------------------------- narration -> caption words
def _norm(w):
    return re.sub(r'[^a-z0-9]', '', w.lower())


def line_words(L):
    """[(word as written, start, end)] of one narration line. The voice's own word times (tts.py) are matched to the
    words of the script; a word it has no time for, and a line without word times, is spread over the line by length."""
    toks = L['text'].split()
    if not toks:
        return []
    t0, t1 = float(L['t0']), float(L['t1'])
    times = [None] * len(toks)
    spoken = [(str(w), float(s), float(e)) for w, s, e in L.get('words') or []]
    if spoken:
        import difflib
        sm = difflib.SequenceMatcher(a=[_norm(t) for t in toks], b=[_norm(w) for w, _, _ in spoken], autojunk=False)
        for blk in sm.get_matching_blocks():
            for k in range(blk.size):
                times[blk.a + k] = spoken[blk.b + k][1]
    if times[0] is None:
        times[0] = t0
    weight = [max(1, len(_norm(t))) for t in toks]
    i = 0
    while i < len(toks):          # fill every run of unknown starts between two known ones (or the line's end) by length
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(toks) and times[j] is None:
            j += 1
        a, b = times[i - 1], (times[j] if j < len(toks) else t1)
        span = sum(weight[i - 1:j])
        acc = weight[i - 1]
        for k in range(i, j):
            times[k] = a + (b - a) * acc / span
            acc += weight[k]
        i = j
    out = []
    for k, tok in enumerate(toks):
        s = max(t0, min(t1, times[k]))
        e = times[k + 1] if k + 1 < len(toks) else t1
        out.append((tok, round(s, 3), round(max(s + 0.05, min(e, s + 1.2)), 3)))
    return out


def caption_words(narr):
    """The WORDS list of the engine's captions (main.js): {w, s, e, line}."""
    return [{'w': w, 's': s, 'e': e, 'line': L['i']} for L in narr['lines'] for w, s, e in line_words(L)]


# ---------------------------------------------------------------- the page
def strip_code(src):
    """The source without comments and without the inside of its strings, same length: what is left is code."""
    blank = lambda m: re.sub(r'[^\n]', ' ', m.group())
    src = re.sub(r'/\*.*?\*/', blank, src, flags=re.S)
    src = re.sub(r'(?<![:\\])//[^\n]*', blank, src)
    return re.sub(r'''(['"`])((?:\\.|(?!\1).)*)\1''', lambda m: m.group(1) + re.sub(r'[^\n]', ' ', m.group(2)) + m.group(1), src, flags=re.S)


def static_check(src):
    errs = []
    code = strip_code(src)
    if 'SHOTS.push' not in code:
        errs.append('shots.js: no `SHOTS.push({ start, end, tr, draw(ctx, lt, t) { ... } })`; every shot is pushed onto SHOTS')
    if re.search(r'\b(const|let|var)\s+SHOTS\b', code):
        errs.append('shots.js: do not declare SHOTS; it exists, push onto it')
    for name in BANNED:
        if re.search(r'(?<![\w.$])' + name + r'\b(?!\s*:)', code):
            errs.append(f'shots.js: `{name}` is not available to a shot. Draw with ctx and the kit only; use t for time and rng(seed) for chance')
    if re.search(r'\bMath\s*\.\s*random\b', code):
        errs.append('shots.js: Math.random() gives every frame a different picture; use rng(seed) from lib.js, made once outside the shot')
    if re.search(r'\.\s*filter\s*=', code):
        errs.append('shots.js: ctx.filter (blur) takes about 10 seconds a frame without a graphics card; leave it out')
    return errs


def syntax_check(src):
    """node --check on the file as the page loads it: a syntax error with its line, which the browser does not give."""
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / 'shots.js'
        f.write_text(wrap_shots(src), encoding='utf-8')
        try:
            r = subprocess.run([NODE, '--check', str(f)], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60)
        except (OSError, subprocess.TimeoutExpired):
            return []
    if r.returncode == 0:
        return []
    out = (r.stderr or '').splitlines()
    at = next((m for m in (re.search(r'shots\.js:(\d+)', l) for l in out) if m), None)
    what = next((l.strip() for l in out if 'Error' in l), 'SyntaxError')
    line = int(at.group(1)) - 1 if at else 0
    text = src.splitlines()[line - 1].strip()[:120] if 0 < line <= len(src.splitlines()) else ''
    return [f'shots.js does not parse: {what}' + (f' at line {line}: `{text}`' if line else '')]


def wrap_shots(src):
    """shots.js as the page loads it: inside a function, so that a helper named like something of the kit shadows it
    instead of stopping the page, and with SHOTS / SFX handed over when the file declared its own."""
    return ('(() => {\n' + src.rstrip() + '\n'
            ';if (typeof SHOTS !== "undefined" && SHOTS !== window.SHOTS) window.SHOTS.push(...SHOTS);\n'
            'if (typeof SFX !== "undefined" && SFX !== window.SFX) window.SFX = SFX;\n})();\n')


def objects_js(drawn):
    """objects.js: name -> the inside of a 400 x 400 SVG box, or null for an object no model could draw (a name card)."""
    return ('// Written by pipeline/stick/generate_figure_reel.py: the objects of this reel (objects.json), each drawn by an LLM.\n'
            'window.OBJECTS = ' + json.dumps(drawn, indent=1, ensure_ascii=False) + ';\n')


def build_web(kit, reel, shots_src, objects_src, narr):
    """<reel>/web: the engine's page with this reel's files."""
    web = Path(reel) / 'web'
    shutil.rmtree(web, ignore_errors=True)
    shutil.copytree(Path(kit) / 'engine' / 'web', web)
    (web / 'shots.js').write_text(wrap_shots(shots_src), encoding='utf-8')
    (web / 'objects.js').write_text(objects_src, encoding='utf-8')
    (web / 'words.js').write_text('const WORDS=' + json.dumps(caption_words(narr)) + ';\n', encoding='utf-8')
    return web


def node_env(kit, chrome=''):
    """NODE_PATH for render.js (playwright-core lives in engine/node_modules) and the browser it starts."""
    env = {'NODE_PATH': os.pathsep.join(p for p in (str(Path(kit) / 'engine' / 'node_modules'), os.environ.get('NODE_PATH', '')) if p)}
    if chrome or os.environ.get('CHROME'):
        env['CHROME'] = chrome or os.environ['CHROME']
    return env


def run_check(kit, reel, chrome='', timeout=420):
    """render.js check -> (report, error). A page that hangs or a browser that does not start is an error, not a crash."""
    import subprocess
    reel = Path(reel)
    out = reel / 'report.json'
    out.unlink(missing_ok=True)
    try:
        r = subprocess.run([NODE, str(Path(kit) / 'engine' / 'tools' / 'render.js'), 'check', str(out), str(reel / 'check')], cwd=reel, capture_output=True,
                           text=True, encoding='utf-8', errors='replace', timeout=timeout, env={**os.environ, **node_env(kit, chrome)})
    except subprocess.TimeoutExpired:
        return None, f'shots.js: the page did not finish within {timeout} s; a loop never ends or a shot draws far too much'
    if not out.is_file():
        return None, 'the shots could not be run in the browser: ' + ' '.join(((r.stdout or '') + (r.stderr or '')).split())[-600:]
    return json.loads(out.read_text(encoding='utf-8')), None


def sheet(reel):
    """A contact sheet of the stills render.js check wrote (one per shot), for the run's artifact."""
    try:
        from PIL import Image
        files = sorted((Path(reel) / 'check').glob('s_*.jpg'))
        if not files:
            return
        tiles = [Image.open(f).convert('RGB').resize((270, 480)) for f in files]
        im = Image.new('RGB', (270 * min(7, len(tiles)), 480 * ((len(tiles) + 6) // 7)), 'white')
        for i, t in enumerate(tiles):
            im.paste(t, (270 * (i % 7), 480 * (i // 7)))
        (Path(reel) / 'debug').mkdir(exist_ok=True)
        im.save(Path(reel) / 'debug' / 'sheet.png')
    except Exception as e:   # a sheet is for people; it never decides anything
        print(f'    no contact sheet ({type(e).__name__}: {e})')


# ---------------------------------------------------------------- what the report says
def area(b):
    return max(0, b[2] - b[0]) * max(0, b[3] - b[1])


def share(a, b):
    """How much of the smaller of two boxes the other covers."""
    inter = area((max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])))
    small = min(area(a), area(b))
    return inter / small if small else 0.0


def on_screen(b):
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    return 0 < cx < W and 0 < cy < H


def outside(b):
    """Which side of the safe area a box crosses, '' when it is inside."""
    if b[3] > SAFE[3]:
        return f'reaches down to y {b[3]}, into the captions (keep it above y {SAFE[3] - 10})'
    if b[1] < SAFE[1]:
        return f'reaches up to y {b[1]} (keep it below y {SAFE[1] + 70})'
    if b[0] < SAFE[0] or b[2] > SAFE[2]:
        return f'reaches from x {b[0]} to x {b[2]} (keep it between x {SAFE[0] + 60} and x {SAFE[2] - 60})'
    return ''


def stems(text):
    try:
        import thumbnail as TH
        stem = TH._stem
    except Exception:
        stem = lambda w: w.lower().rstrip('s')
    return {stem(w) for w in re.split(r'[^A-Za-z0-9]+', str(text)) if len(w) > 2} - {''}


def answer_words(narr):
    """(stems of the words that give the answer away: what the answer line says that the questions before it do not,
    the second the answer starts, stems of what the questions say). (set(), None, set()) when the narration is not in
    the picker's shape."""
    g = G()
    at = g.answer_start(narr)
    if at is None:
        return set(), None, set()
    asked = stems(' '.join(L['text'] for L in narr['lines'] if L['t0'] < at - 0.01))
    told = next((p for p in _paragraphs(narr) if abs(p[0]['t0'] - at) <= 0.01), [])
    small = g.STOP
    return {s for L in told for w in g.words(L['text']) if w not in small for s in stems(w)} - asked, at, asked


def akin(a, b):
    """Two words of one family: india / indian, japan / japanese, horse / horses."""
    n = min(len(a), len(b))
    return n >= 4 and a[:max(4, n - 2)] == b[:max(4, n - 2)]


def telling(objs, avoid, asked, shown_with_answer):
    """Names of the objects that give the answer away when they are seen: the ones the writer marked ("answer": true),
    the ones whose name or description uses a word of the answer or one of its family, and the one thing the answer
    shot shows when the questions did not name it (the Swiss flag under "SWITZERLAND!")."""
    out = set()
    for o in objs:
        name = str(o.get('name', ''))
        said = stems(name.replace('-', ' ') + ' ' + str(o.get('draw', '')))
        named = stems(name.replace('-', ' '))
        if o.get('answer') or said & avoid or any(akin(a, b) for a in named for b in avoid):
            out.add(name)
        elif shown_with_answer == {name} and not (named & asked or any(akin(a, b) for a in named for b in asked)):
            out.add(name)
    return out


def _paragraphs(narr):
    out = []
    for L in narr['lines']:
        if L.get('para', True) or not out:
            out.append([L])
        else:
            out[-1].append(L)
    return out


def check_objects(text):
    """objects.json -> (objects, errors)."""
    try:
        objs = json.loads(text)
    except json.JSONDecodeError as e:
        return [], [f'objects.json is not valid JSON: {e}']
    if not isinstance(objs, list) or not all(isinstance(o, dict) for o in objs):
        return [], ['objects.json must be a JSON list of { "name": "...", "draw": "..." } entries']
    errs, names = [], [str(o.get('name', '')) for o in objs]
    if not OBJ_MIN <= len(objs) <= OBJ_MAX:
        errs.append(f'objects.json lists {len(objs)} objects; list {OBJ_MIN} to {OBJ_MAX}, the things the narration talks about')
    for o, n in zip(objs, names):
        if not OBJ_NAME.match(n):
            errs.append(f'objects.json: name {n!r} must be lowercase letters, digits and dashes (2-24 characters), e.g. "koala" or "blood-cell"')
        if not 15 <= len(str(o.get('draw', '')).strip()) <= 320:
            errs.append(f'objects.json: "{n}" needs a "draw" text of 15 to 320 characters that says what the object looks like (shape, parts, colours)')
    for n in sorted({n for n in names if names.count(n) > 1}):
        errs.append(f'objects.json: "{n}" is listed twice')
    return objs, errs


def clean_sfx(sfx, total):
    """The sound cues a shot list asked for, without what the mixer cannot place: (cues, what was dropped)."""
    out, dropped = [], []
    for c in sfx if isinstance(sfx, list) else []:
        try:
            name, at, vol = str(c[0]), float(c[1]), float(c[2]) if len(c) > 2 else 0.4
        except (TypeError, ValueError, IndexError):
            dropped.append(str(c)[:40]); continue
        if name not in SFX_NAMES or not 0 <= at <= total:
            dropped.append(f'{name}@{at}'); continue
        out.append([name, round(at, 2), round(min(1.0, max(0.05, vol)), 2)])
    return sorted(out, key=lambda c: c[1])[:28], dropped


def check_report(rep, narr, objs):
    """The engine's report on a shot list -> (errors that send it back, layout faults). A layout fault sends it back as
    well, except on the writer's last attempt: a word that sits a little low must not cost the day's reel."""
    errs, layout = [], []
    total = float(narr['duration'])
    for e in rep.get('errors') or []:
        errs.append(f'shots.js does not run: {e}')
    shots = rep.get('shots') or []
    if len(shots) < 5:
        errs.append(f'shots.js: {len(shots)} shots; a reel has 8 to 11 (SHOTS.push for each)')
        return errs, layout
    if abs(shots[0]['start']) > 0.011:
        errs.append(f'shots.js: the first shot must start at 0 (got {shots[0]["start"]})')
    if abs(shots[-1]['end'] - total) > 0.051:
        errs.append(f'shots.js: the last shot must end at TOTAL = {total} (got {shots[-1]["end"]})')
    for i, s in enumerate(shots):
        d = s['end'] - s['start']
        if not s.get('draws'):
            errs.append(f'shots.js: shot {i + 1} has no draw(ctx, lt, t) function')
        if i and abs(shots[i - 1]['end'] - s['start']) > 0.011:
            errs.append(f'shots.js: shot {i} ends at {shots[i - 1]["end"]} and shot {i + 1} starts at {s["start"]}; the end of one is the start of the next')
        if d < SHOT_MIN:
            errs.append(f'shots.js: shot {i + 1} lasts {d:.2f} s; at least 1.2 s')
        if d > SHOT_MAX:
            errs.append(f'shots.js: shot {i + 1} lasts {d:.1f} s; cut it in two (2 to 5 s a shot, the longest 7 s)')
        if s.get('tr') not in ('whip', 'cut'):
            errs.append(f'shots.js: shot {i + 1} has tr {s.get("tr")!r}; use "whip" or "cut"')
    if len(shots) < max(6, int(total / 4.5)):
        errs.append(f'shots.js: only {len(shots)} shots for {total} s; cut every 2 to 5 s (a long line is two shots: the wide one, then a close look)')
    by = {}
    for sm in rep.get('samples') or []:
        by.setdefault(sm['i'], []).append(sm)
    for i, sams in sorted(by.items()):
        bad = next((sm for sm in sams if sm.get('error')), None)
        if bad:
            errs.append(f'shots.js: shot {i + 1} throws at {bad["t"]} s: {bad["error"]}')
        ms = sum(sm['ms'] for sm in sams) / len(sams)
        if ms > SLOW_MS:
            errs.append(f'shots.js: shot {i + 1} takes {ms:.0f} ms a frame, too slow to render; it draws far too many shapes (or blurs)')
    for m in rep.get('motion') or []:
        if min(m['sdA'], m['sdB']) < 6:
            errs.append(f'shots.js: shot {m["i"] + 1} is a flat colour; it has no background or its content is off screen')
        elif m['pct'] < MOTION_MIN:
            errs.append(f'shots.js: shot {m["i"] + 1} does not move (only {m["pct"]} % of the picture changes between 30 % and 70 % of it); '
                        'drive positions, poses and pop() from t')
    # everything below is said in the same round, so that one rewrite can put all of it right

    figure = lambda sm: [it for it in sm['items'] if it['kind'] == 'figure' and it['name'] == 'person']
    hosted = {i: sum(1 for sm in sams if figure(sm)) / len(sams) for i, sams in by.items()}
    avoid, answer, asked = answer_words(narr)
    last = len(shots) - 1
    # what the answer shot shows, large, once its colours are there: when it is one thing, that thing is the answer's picture
    at_answer = next((i for i, s in enumerate(shots) if answer is not None and s['start'] <= answer + 0.3 < s['end']), None)
    with_answer = {it['name'] for sm in by.get(at_answer, []) for it in sm['items']
                   if it['kind'] == 'obj' and it.get('w', 0) >= OBJ_SEEN and not it.get('hidden')}
    tells = telling(objs, avoid, asked, with_answer) if answer is not None else set()
    for i, s in enumerate(shots):
        intro = answer is not None and s['start'] < answer - 0.3
        if (i in (0, last) or intro) and hosted.get(i, 0) < 0.6:
            what = 'the first shot' if i == 0 else 'the last shot' if i == last else f'part of the intro, which runs until the answer at {answer} s'
            errs.append(f'shots.js: shot {i + 1} ({s["start"]}-{s["end"]} s) is {what} and needs the host on screen (figure(ctx, {{...}}))')
        if intro:
            for sm in by.get(i, []):
                told = next((it for it in sm['items'] if (it['kind'] == 'text' and stems(it['name']) & avoid)
                             or (it['kind'] == 'obj' and not it.get('hidden')        # a silhouette tells nothing yet
                                 and (it['name'] in tells or stems(it['name'].replace('-', ' ')) & avoid))), None)
                if told:
                    errs.append(f'shots.js: shot {i + 1} is asked before the answer and already shows "{told["name"]}", which gives it away; '
                                'nothing in the intro shows, names or hints at the answer' + (' (the answer\'s picture may stand there as a silhouette: '
                                f'drawObj(ctx, "{told["name"]}", ..., {{ sil: true }}); another picture may take its place)' if told['kind'] == 'obj' else ''))
                    break
    if len(shots) >= 5 and all(hosted.get(i, 0) >= 0.5 for i in range(len(shots))):
        errs.append('shots.js: the host is in every shot; give at least one explanation shot to the object or the diagram alone (no figure)')

    names = [o['name'] for o in objs]
    widest, texts = {}, {}
    for sm in rep.get('samples') or []:
        for it in sm['items']:
            if it['kind'] == 'obj':
                if not it.get('known', True) and it['name'] not in names:
                    widest.setdefault(('?', it['name']), 0)
                widest[it['name']] = max(widest.get(it['name'], 0), it.get('w', 0))
            elif it['kind'] == 'text' and len(it['name']) > TEXT_MAX:
                texts[it['name']] = sm['i']
    for key in [k for k in widest if isinstance(k, tuple)]:
        errs.append(f'shots.js: drawObj(ctx, "{key[1]}", ...) is not in objects.json ({", ".join(names) or "empty"}); list it there with a "draw" text')
    for n in names:
        if n not in widest:
            errs.append(f'objects.json: "{n}" is never shown; put drawObj(ctx, "{n}", ...) into the shot whose line talks about it, or leave it out')
        elif widest[n] < OBJ_BIG:
            errs.append(f'shots.js: "{n}" is never shown wider than {widest[n]} px, too small to be seen for what it is; show every object at least once '
                        f'at w 400-520 (smaller extra copies are fine)')
    for t, i in texts.items():
        errs.append(f'shots.js: shot {i + 1} writes "{t[:40]}..." on screen ({len(t)} characters); on-screen words are 1 to 3 (the captions carry the sentence)')

    # where things stand: the safe area, and nothing resting on top of something else
    for i, sams in sorted(by.items()):
        seen, out, pairs, both = {}, {}, {}, {}
        for sm in sams:
            things = []
            for it in sm['items']:
                if it['kind'] == 'figure' and it['name'] == 'person':
                    things.append(('head', 'the host\'s head' if len(figure(sm)) == 1 else 'a figure\'s head', it['head']))
                elif it['kind'] == 'obj' and it.get('w', 0) >= OBJ_SEEN:
                    things.append(('picture', f'"{it["name"]}"', it['box']))
                elif it['kind'] == 'text' and it['name'].strip():
                    things.append(('word', f'the words "{it["name"][:24]}"', it['box']))
            for kind, label, box in things:
                if not on_screen(box):
                    continue
                seen[label] = seen.get(label, 0) + 1
                why = outside(box)
                if why:
                    out.setdefault(label, []).append(why)
            for a in range(len(things)):
                for b in range(a + 1, len(things)):
                    (ka, la, ba), (kb, lb, bb) = things[a], things[b]
                    if la == lb or not (on_screen(ba) and on_screen(bb)):
                        continue
                    limit = SHARE['head'] if 'head' in (ka, kb) else SHARE['word'] if 'word' in (ka, kb) else SHARE['picture']
                    key = tuple(sorted((la, lb)))
                    both.setdefault(key, set()).add(sm['t'])
                    if share(ba, bb) > limit:
                        pairs.setdefault(key, set()).add(sm['t'])
        for label, why in out.items():
            if len(why) > 0.4 * seen[label]:
                layout.append(f'shots.js: shot {i + 1}: {label} {why[len(why) // 2]}')
        for key, ts in pairs.items():
            if len(ts) >= 2 and len(ts) > 0.5 * len(both[key]):
                layout.append(f'shots.js: shot {i + 1}: {key[0]} and {key[1]} are drawn on top of each other (at {min(ts)}-{max(ts)} s); give each a place of its own')
    return errs, layout


# ---------------------------------------------------------------- one written fact
def load_fact(fact):
    fact = Path(fact)
    return read(fact / 'shots.js'), read(fact / 'objects.json'), (read(fact / 'objects.js') if (fact / 'objects.js').is_file() else None), json.loads(read(fact / 'narration.json'))


def placeholder_objects(objs):
    return objects_js({o['name']: None for o in objs})


def examine(kit, reel, shots_src, objects_text, objects_src, narr, chrome=''):
    """Every check on one shot list -> (objects, cues, errors, layout faults)."""
    objs, errs = check_objects(objects_text)
    errs = static_check(shots_src) + errs
    errs = errs or syntax_check(shots_src)
    if errs:
        return objs, None, errs, []
    build_web(kit, reel, shots_src, objects_src or placeholder_objects(objs), narr)
    rep, err = run_check(kit, reel, chrome)
    if err:
        return objs, None, [err], []
    sheet(reel)
    errs, layout = check_report(rep, narr, objs)
    sfx, dropped = clean_sfx(rep.get('sfx'), float(narr['duration']))
    if dropped:
        print('    sound cues left out: ' + ', '.join(dropped[:8]))
    answer = answer_words(narr)[1] if not errs else None
    cues = {'total': float(narr['duration']), 'shots': [{k: s[k] for k in ('start', 'end', 'tr')} for s in rep.get('shots') or []], 'sfx': sfx, 'answer': answer,
            'undrawn': rep.get('undrawn') or []}
    return objs, cues, errs, layout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topic', default='')
    ap.add_argument('--narration', default='')
    ap.add_argument('--reel', required=True)
    ap.add_argument('--kit', required=True)
    ap.add_argument('--slug', default='')
    ap.add_argument('--fact', default='')
    ap.add_argument('--page-name', default='')
    ap.add_argument('--notes', default='')
    ap.add_argument('--provider', default='gemini')
    ap.add_argument('--model', default='')
    ap.add_argument('--attempts', type=int, default=4)
    ap.add_argument('--chrome', default=os.environ.get('CHROME', ''))
    ap.add_argument('--check-only', action='store_true', help='no LLM: run every check on the fact in --fact')
    ap.add_argument('--build-only', action='store_true', help='no LLM, no checks: assemble <reel>/web from the fact in --fact')
    a = ap.parse_args()
    kit, reel = Path(a.kit).resolve(), Path(a.reel).resolve()
    reel.mkdir(parents=True, exist_ok=True)

    if a.check_only or a.build_only:
        shots_src, objects_text, objects_src, narr = load_fact(a.fact)
        if a.build_only:
            objs, errs = check_objects(objects_text)
            build_web(kit, reel, shots_src, objects_src or placeholder_objects(objs), narr)
            print(f'built {reel / "web"}')
            return
        _, _, errs, layout = examine(kit, reel, shots_src, objects_text, objects_src, narr, a.chrome)
        print('\n'.join(f'  {e}' for e in errs + layout) if errs or layout else 'OK: all checks pass')
        sys.exit(1 if errs or layout else 0)

    g = G()
    provider = a.provider if a.provider != 'auto' else 'gemini'
    model = a.model or g.DEFAULT_MODEL[provider]
    narr = json.loads(read(a.narration))
    web, ex = kit / 'engine' / 'web', kit / 'example'
    system = read(HERE.parent / 'prompt' / 'CONTRACT_STICKFIGURE.md')
    system += '\n\n## lib.js (easing, keyframes, shapes, text: all available to a shot)\n```js\n' + read(web / 'lib.js') + '```\n'
    system += '\n## kit.js (camera, backgrounds, the figure, drawn objects, words and numbers: all available to a shot)\n```js\n' + read(web / 'kit.js').split('// ---------- probe')[0] + '```\n'
    ex_narr = json.loads(read(ex / 'narration.json'))
    system += '\n## EXAMPLE narration (a 29.5 s fact about clouds)\n```\n' + brief_lines(ex_narr) + '\n```\n'
    system += '\n## EXAMPLE shots.js (that reel; copy the structure, the motion and the energy, write new shots for the new fact)\n```js\n' + read(ex / 'shots.js') + '```\n'
    system += '\n## EXAMPLE objects.json (the objects those shots show with drawObj)\n```json\n' + read(ex / 'objects.json') + '```\n'

    pauses = g.pause_windows(narr)
    user = (f"TOPIC: {a.topic}\nDURATION (TOTAL) = {narr['duration']} s. The voice ends at {narr['lines'][-1]['t1']} s.\n"
            + ''.join(f"PAUSE: {ps} - {pe} s (silence in the narration; start a new shot at {pe} s)\n" for ps, pe in pauses)
            + f"\nNARRATION (line, start s - end s, text; under it every word with the second it is spoken):\n{brief_lines(narr)}\n\n"
            + (f"NOTES (the fact, what to draw):\n{a.notes}\n\n" if a.notes.strip() else '')
            + 'Write meta.json, shots.js and objects.json for this narration.')
    messages = [{'role': 'user', 'content': user}]
    total_in = total_out = 0
    files, drawn = {}, {}
    for attempt in range(1, a.attempts + 1):
        print(f'--- attempt {attempt}/{a.attempts} ({provider} {model})')
        text, usage, used_provider, used_model = g.call_with_fallback(provider, model, system, messages, 16000)
        total_in += usage.get('prompt_tokens') or 0; total_out += usage.get('completion_tokens') or 0
        print(f'    tokens in {usage.get("prompt_tokens")} out {usage.get("completion_tokens")}')
        new = g.parse_files(text)
        files = {**files, **new}
        errs = [f'missing block for {m}' for m in ('meta.json', 'shots.js', 'objects.json') if m not in files]
        if not new:
            errs = ['your reply contained no `=== FILE: name ===` blocks; reply with the three files only, no prose'] + errs
        meta, objs, cues, layout = {}, [], None, []
        if not errs:
            try:
                meta = json.loads(files['meta.json'])
            except json.JSONDecodeError as e:
                errs.append(f'meta.json is not valid JSON: {e}')
        if not errs:
            objs, cues, errs, layout = examine(kit, reel, files['shots.js'], files['objects.json'], None, narr, a.chrome)
            errs += g.english_only(files['shots.js'], narr, 'shots.js')
        if not errs:
            # the shots run: now the objects are drawn (once each, kept over a rewrite) and everything is measured again
            # on the real drawings, because where a thing stands depends on what the illustrator made of it
            tin, tout = g.draw_objects(objs, a.topic, provider, model, drawn)
            total_in += tin; total_out += tout
            card = lambda o: drawn[(o['name'], o['draw'])] == g.name_card(o['name'])   # what the illustrator leaves when no model could draw it
            objects_src = objects_js({o['name']: (None if card(o) else drawn[(o['name'], o['draw'])]) for o in objs})
            objs, cues, errs, layout = examine(kit, reel, files['shots.js'], files['objects.json'], objects_src, narr, a.chrome)
            bad = [n for n in (cues or {}).get('undrawn') or [] if n in {o['name'] for o in objs} and not card(next(o for o in objs if o['name'] == n))]
            if bad:   # a drawing the browser cannot read becomes a name card too
                print(f'::warning title=Object not drawn::{", ".join(bad)}: the browser could not read the drawing; the name on a card stands in')
        if not errs and layout and attempt == a.attempts:
            print('::warning title=Stickman layout::the last attempt still has ' + f'{len(layout)} layout fault(s); the reel is made with them: ' + ' | '.join(layout)[:600])
            layout = []
        if not errs and not layout:
            out = kit / 'facts' / a.slug
            out.mkdir(parents=True, exist_ok=True)
            (out / 'shots.js').write_text(files['shots.js'], encoding='utf-8')
            (out / 'objects.json').write_text(json.dumps(objs, indent=1, ensure_ascii=False), encoding='utf-8')
            (out / 'objects.js').write_text(objects_src, encoding='utf-8')
            (out / 'cues.json').write_text(json.dumps(cues, indent=1), encoding='utf-8')
            shutil.copy2(a.narration, out / 'narration.json')
            meta = {**meta, 'topic': a.topic, 'page_name': a.page_name, 'voice': narr.get('voice'), 'duration': narr['duration'], 'engine': 'stick-figure',
                    'provider': used_provider, 'model': used_model, 'attempts': attempt, 'input_tokens': total_in, 'output_tokens': total_out,
                    'objects': [o['name'] for o in objs]}
            (out / 'meta.json').write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding='utf-8')
            print(f'OK: facts/{a.slug} runs, moves and stands where it should. tokens total in {total_in} out {total_out}')
            return
        problems = errs + layout
        print('    problems:\n' + '\n'.join(f'      {e[:400]}' for e in problems))
        messages += [{'role': 'assistant', 'content': text},
                     {'role': 'user', 'content': 'The checks reported these problems. Return ALL THREE files again (meta.json, shots.js, objects.json), each complete inside its own '
                                                 '`=== FILE: name ===` block, no prose:\n\n' + '\n'.join(problems[:30])}]
    sys.exit(f'gave up after {a.attempts} attempts')


def brief_lines(narr):
    rows = []
    for L in narr['lines']:
        rows.append(f"{L['i']:3d}  {L['t0']:6.2f} - {L['t1']:6.2f}  {L['text']}")
        rows.append('       ' + '  '.join(f'{w}@{s:.2f}' for w, s, _ in line_words(L)))
    return '\n'.join(rows)


if __name__ == '__main__':
    main()
