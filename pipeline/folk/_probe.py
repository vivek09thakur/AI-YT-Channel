"""_probe.py (run by check_story.py in a subprocess with secrets scrubbed) - imports the story and renders sampled frames.
Prints one JSON line: {"problems": [...], "warnings": [...], "pacing": [...], "frames": n}. Must never crash itself; every failure becomes a problem.

"pacing" is the opening (the first OPEN frames, 10 s), checked on its own in the portrait pass because that is where a
Short is kept or swiped away: on the story channel 62 % of the plays left at the first frame and half of the rest
between second 4 and 10, over shots that held one pose under a label. Three rules: a title on the very first frame,
OPEN_SHOTS shots starting inside the opening, and no stretch longer than STILL frames in which nothing about the
figures changes (a cut, a pose / expression / prop, a figure entering, leaving or moving). They are kept apart from
"problems" so the caller can decide: check_story.py counts them as problems unless asked not to, generate_folk.py lets a
story that only misses these go out when the model cannot do better."""
import argparse, importlib.util, json, os, sys, traceback

ap = argparse.ArgumentParser(); ap.add_argument('--story', required=True); ap.add_argument('--step', type=int, default=15); ap.add_argument('--sheet', default=None)
a = ap.parse_args()
ASPECT = os.environ.get('FOLK_ASPECT', 'shorts'); TAG = f'[{ASPECT}] '
OPEN, OPEN_SHOTS, STILL = 300, 4, 90                 # frames of the opening, shots that start in it, longest stretch the cast may hold still
MOVING = ('walk', 'run', 'fly')                      # poses whose limbs move by themselves: a figure in one of them is never still
problems, warnings, pacing = [], [], []
FINAL = {'problems': problems, 'warnings': warnings, 'pacing': pacing, 'frames': 0}


def done():
    print(json.dumps(FINAL)); sys.exit(0)


def tb(e, limit=6):
    lines = traceback.format_exception(type(e), e, e.__traceback__, limit=limit)
    story_base = os.path.basename(a.story)
    keep = [l.rstrip() for l in lines if story_base in l or 'folk2d' in l or not l.startswith('  File')]
    return '\n'.join(keep[-8:])[:1200]


try:
    import numpy as np
    import folk2d
    from folk2d import cast, animals, timeline, fit
    from folk2d import draw as D
    from folk2d.draw import OW, OH
    ENGINE = os.path.dirname(os.path.abspath(folk2d.__file__ if not hasattr(folk2d, '__path__') else list(folk2d.__path__)[0]))
    sys.path.insert(0, os.path.join(ENGINE, 'audio'))
    import instruments as INSTR
    _sp = importlib.util.spec_from_file_location('folk_audio', os.path.join(ENGINE, 'audio', 'audio.py')); _am = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_am)
    CUE_ALIASES = _am.CUE_ALIASES
except Exception as e:
    problems.append('engine failed to import (pipeline bug, not the story): ' + tb(e)); done()

# ---- import the story
try:
    spec = importlib.util.spec_from_file_location('story', a.story); S = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(os.path.abspath(a.story))); spec.loader.exec_module(S)
except KeyError as e:
    problems.append(f'phrase lookup failed while importing story.py: {e}. Use verbatim substrings of the phrases in the brief.'); done()
except Exception as e:
    problems.append('story.py failed to import: ' + tb(e)); done()

T = getattr(S, 'T', None)
if not isinstance(T, timeline.Timeline): problems.append('T must be `Timeline()` from folk2d.timeline'); done()
total = T.total
for miss, actual in T.misses:
    problems.append(f'phrase lookup {miss!r} did not match any phrase exactly (nearest: {actual!r}); copy the phrase text verbatim from the brief')

# ---- shots
shots = getattr(S, 'SHOTS', None)
if not isinstance(shots, (list, tuple)) or not shots: problems.append('SHOTS is empty or not a list'); done()
try:
    shots = [(str(n), int(x), int(y)) for n, x, y in shots]
except Exception:
    problems.append('SHOTS must be a list of (name, first_frame, last_frame_exclusive)'); done()
if shots[0][1] != 0: problems.append(f'first shot {shots[0][0]!r} must start at frame 0 (starts at {shots[0][1]})')
if shots[-1][2] != total: problems.append(f'last shot {shots[-1][0]!r} must end at T.total={total} (ends at {shots[-1][2]})')
for i, (n, x, y) in enumerate(shots):
    if y <= x: problems.append(f'shot {n!r} is empty or reversed ({x}..{y}); check SHOT_DEFS order against the narration order')
    if i and x != shots[i - 1][2]: problems.append(f'shots {shots[i - 1][0]!r} and {n!r} do not join ({shots[i - 1][2]} vs {x})')
    if n not in getattr(S, 'FN', {}): problems.append(f'FN has no entry for shot {n!r}')
if len(shots) < 3: problems.append(f'only {len(shots)} shots; use 8-16 shots so the picture changes with the narration')
if problems: done()

# ---- cues / music
LIB = set(INSTR.LIB)
cues = getattr(S, 'CUES', None)
if not isinstance(cues, (list, tuple)): problems.append('CUES must be a list of (frame, name, gain)')
else:
    bad = {}
    for c in cues:
        try:
            fr, name = int(c[0]), str(c[1]).strip().lower(); canon = CUE_ALIASES.get(name, name)
            if canon not in LIB: bad.setdefault(f'unknown cue name {name!r} (use: {" ".join(sorted(LIB))})', 0)
            if not 0 <= fr <= total: bad.setdefault(f'cue frame {fr} outside 0..{total}', 0)
        except Exception:
            bad.setdefault(f'malformed cue {c!r}', 0)
    problems += list(bad)
    if len(cues) < max(4, len(shots) // 2): warnings.append(f'only {len(cues)} sound cues; aim for one per phrase start')
M = getattr(S, 'MUSIC', None)
if not isinstance(M, dict): problems.append('MUSIC must be a dict(stop=, back=, sa=, mood=, tempo=)')
elif str(M.get('mood', 'bright')).lower() not in ('bright', 'dark', 'calm'): problems.append(f'MUSIC mood {M.get("mood")!r} must be bright, dark or calm')

# ---- count characters per frame by wrapping the drawing functions the story sees; remember which outfits / animals were actually drawn
COUNT = {'n': 0}; DRAWN, BEASTS = set(), set()
SIG, TITLES = [], []                                 # the cast of the frame being drawn (who, where, how large, which pose) and its screen titles
real_char, real_animal, real_act, real_text = cast.draw_char, animals.draw_animal, cast.act, D.Canvas.text
def _arg(args, kw, i, name, default=None): return kw.get(name, args[i] if len(args) > i else default)
def _cell(v, step):
    try: return round(float(v) / step)
    except Exception: return 0
def wrap_char(*args, **kw):
    COUNT['n'] += 1
    o = kw.get('o', args[4] if len(args) > 4 else None)
    key = cast.outfit_key(o) or ('<custom>' if isinstance(o, dict) else f'?{o}')
    DRAWN.add(key)
    SIG.append(('char', key, _cell(_arg(args, kw, 1, 'x', 0), 40), _cell(_arg(args, kw, 2, 'y', 0), 40), _cell(_arg(args, kw, 3, 's', 1), 0.2), bool(_arg(args, kw, 6, 'flip', False))))
    return real_char(*args, **kw)
def wrap_animal(*args, **kw):
    COUNT['n'] += 1
    k = kw.get('kind', args[1] if len(args) > 1 else None)
    if isinstance(k, str): k = k.strip().lower(); BEASTS.add(animals.ALIASES.get(k, k))
    SIG.append(('animal', str(k), _cell(_arg(args, kw, 2, 'x', 0), 40), _cell(_arg(args, kw, 3, 'y', 0), 40), _cell(_arg(args, kw, 4, 's', 1), 0.2)))
    return real_animal(*args, **kw)
def wrap_act(f, name='stand', seed=0, flip=False, **over):
    try: SIG.append(('pose', cast.pose_name(name), *(str(over.get(k)) for k in ('expr', 'hold', 'holdL', 'view'))))
    except Exception: pass
    return real_act(f, name, seed, flip, **over)
def wrap_text(self, s, x, y, size, *args, **kw):
    try:
        if str(s).strip() and float(size) >= 48 and not kw.get('par', 0.0) and float(kw.get('scale', 1.0)) >= 0.9 and float(kw.get('alpha', 1.0)) >= 0.9: TITLES.append(str(s))
    except Exception: pass
    return real_text(self, s, x, y, size, *args, **kw)
D.Canvas.text = wrap_text
for mod in (S, cast, animals, folk2d):
    if getattr(mod, 'draw_char', None) is real_char: mod.draw_char = wrap_char
    if getattr(mod, 'draw_animal', None) is real_animal: mod.draw_animal = wrap_animal
    if getattr(mod, 'act', None) is real_act: mod.act = wrap_act
try:                                                                                        # literal outfit names in draw_char(...)/draw_animal(...) calls, for frames the sampler skips
    import ast
    for node in ast.walk(ast.parse(open(a.story, encoding='utf-8').read())):
        if not isinstance(node, ast.Call): continue
        fn = getattr(node.func, 'id', None) or getattr(node.func, 'attr', None)
        if fn == 'draw_char':
            v = next((k.value for k in node.keywords if k.arg == 'o'), node.args[4] if len(node.args) > 4 else None)
            if isinstance(v, ast.Constant) and cast.outfit_key(v.value): DRAWN.add(cast.outfit_key(v.value))
        elif fn == 'draw_animal':
            v = next((k.value for k in node.keywords if k.arg == 'kind'), node.args[1] if len(node.args) > 1 else None)
            if isinstance(v, ast.Constant) and isinstance(v.value, str): BEASTS.add(animals.ALIASES.get(v.value.lower(), v.value.lower()))
except Exception:
    pass

# ---- the opening (portrait pass only): a dry pass over its frames records what the cast looks like, nothing is rasterised
def opening():
    out = []; end = min(OPEN, total); secs = lambda f: f'{f / 30:.1f} s'
    starts = [x for _, x, _ in shots]
    cuts = [p['f0'] for p in T.ph if 30 < p['f0'] < end - 15]                       # where the narration lets a shot start
    def phrases_in(a, b): return [p['text'] for p in T.ph if a + 15 < p['f0'] < b - 15 and p['f0'] not in starts][:3]
    sig = {}; keep = D.FIT, D.MEASURE
    D.FIT, D.MEASURE = None, True
    try:
        for f in range(0, end, 3):
            del SIG[:], TITLES[:]
            try: S.render_frame(f)
            except Exception: pass                                                 # reported by the sampled render below
            sig[f] = tuple(sorted(SIG))
            if f == 0 and not TITLES:
                out.append('frame 0 shows no title. The 2-3 word pop title of shot 1 must stand on the very first frame at full size, because that frame is '
                           'what a viewer swipes past: start it before frame 0, `title(c, "CANNOT LIFT IT", f, -4)`, and do not fade it in.')
    finally:
        D.FIT, D.MEASURE = keep
        del SIG[:], TITLES[:], D.FIGURES[:]
    inside = [x for x in starts if x < end]
    need = min(OPEN_SHOTS, 1 + len(cuts))
    if len(inside) < need:
        free = [p['text'] for p in T.ph if p['f0'] in cuts and p['f0'] not in starts]
        out.append(f'only {len(inside)} shot(s) start in the first {secs(end)}; {need} must (a cut every 2-3 seconds while a stranger decides whether to stay). '
                   'Start new shots at these phrases: ' + '; '.join(f'"{t}"' for t in free[:4]))
    last, prev, frozen = 0, 0, []
    for f in sorted(sig)[1:] + [end]:
        moved = (f == end or sig[f] != sig[prev] or any(prev < x <= f for x in starts)
                 or any(e[0] == 'pose' and e[1] in MOVING for e in sig[f]))
        if moved:
            if f - last > STILL and (f < end or total > end):
                name = next((n for n, x, y in shots if x <= last < y), '?'); at = phrases_in(last, f)
                frozen.append(f'{secs(last)} to {secs(f)} (shot {name!r}' + ('; a phrase that starts inside: ' + '; '.join(f'"{t}"' for t in at) if at else '') + ')')
            last = f
        if f != end: prev = f
    if frozen:
        out.append(f'the figures hold still for more than {STILL / 30:.0f} seconds in the opening: ' + ', '.join(frozen) + '. In the first 10 seconds something about the '
                   'figures must change at least that often, at a phrase start or a word: another pose, expression or prop (`"shout" if f >= T.start("...") else "stand"`, '
                   '`T.word("...", 3)`), a second figure brought in with pop(), a figure moved with lerp / prog, or a cut to a new shot. A title, sparks or the camera alone do not count.')
    return out

if ASPECT == 'shorts':
    try: pacing += [TAG + p for p in opening()]
    except Exception as e: warnings.append('opening check skipped: ' + tb(e).splitlines()[-1][:200])

# ---- sample frames
sample = []
for n, x, y in shots:
    sample += [x, (x + y) // 2, max(x, y - 1)]
sample += list(range(0, total, max(1, a.step)))
sample = sorted(set(f for f in sample if 0 <= f < total))
shot_of = {}
for n, x, y in shots:
    for f in sample:
        if x <= f < y: shot_of[f] = n
chars = {n: [] for n, _, _ in shots}
errors = {}; flat = []; slow = []; mids = {}
import time
render = fit.Renderer(S)                                                                    # frames as the renderer draws them: portrait shots zoomed in on their cast
for _, x, _ in shots: render.fit(x)                                                         # measured up front, so the dry pass does not count as characters drawn below
for f in sample:
    COUNT['n'] = 0; t0 = time.time()
    try:
        img = render(f)
    except Exception as e:
        key = tb(e).splitlines()[-1][:160]
        errors.setdefault(key, []).append(f); continue
    dt = time.time() - t0
    if dt > 6: slow.append((f, dt))
    try:
        if img is None or img.size != (OW, OH): problems.append(f'render_frame({f}) must return c.finish() ({OW}x{OH} image), got {None if img is None else img.size}'); break
        arr = np.asarray(img.convert('L').resize((96, 54 if OW > OH else 96)), dtype=np.float32)
        near_cut = any(x <= f < x + 8 for _, x, _ in shots)      # a white flash on a cut is fine
        if arr.std() < 6 and not (near_cut and arr.mean() > 150): flat.append(f)
    except Exception as e:
        problems.append(f'render_frame({f}) returned something that is not a PIL image: {e}'); break
    chars[shot_of[f]].append(COUNT['n'])
    for n, x, y in shots:
        if f == (x + y) // 2: mids[n] = img
FINAL['frames'] = len(sample)
for key, fs in errors.items():
    fs = sorted(fs); problems.append(f'{TAG}render_frame raised at frames {fs[:6]}{"..." if len(fs) > 6 else ""} (shot {shot_of.get(fs[0])!r}): {key}')
    full = None
    try: render(fs[0])
    except Exception as e: full = tb(e)
    if full: problems[-1] += '\n' + full
if flat: problems.append(f'{TAG}frames {flat[:8]} are nearly blank / single-colour; every frame needs a sky, ground, characters')
if slow: warnings.append(f'{TAG}slow frames (>6s at FOLK_SS=1): {[(f, round(d, 1)) for f, d in slow[:5]]}; simplify the shot')
for i, (n, x, y) in enumerate(shots):
    cs = chars[n]
    if not cs: continue
    empty = sum(1 for c in cs if c == 0)
    if empty and i < len(shots) - 1: problems.append(f'shot {n!r} draws no character or animal in {empty} of {len(cs)} sampled frames; every shot must call draw_char/draw_animal in every frame')
    elif empty == len(cs): problems.append(f'final shot {n!r} never draws a character; show the hero on the title card')
if cast.WARNINGS:
    seen = []
    for w in cast.WARNINGS:
        if w not in seen: seen.append(w)
    problems += [f'{w}' for w in seen[:12]]

# ---- canon: a character the title or narration names must be drawn with its own outfit, not a look-alike (bhairava for Narasimha, warrior for Garuda)
if '<custom>' not in DRAWN:
    try:
        miss = cast.canon_missing(os.environ.get('FOLK_TOPIC', ''), [p.get('text', '') for p in T.ph], DRAWN, BEASTS)
    except Exception as e:
        miss = []; warnings.append(f'canon check skipped: {e}')
    used = ', '.join(sorted(k for k in DRAWN if not k.startswith('?'))) or 'nothing'
    for k, look in miss:
        alt = ' or '.join(x for x in cast.SATISFIES.get(k, ()) if x != k)
        problems.append(f"the title/narration names {k.title()} but story.py never draws outfit '{k}'{' (or ' + alt + ')' if alt else ''}; it drew: {used}. "
                        f"Every named character must use its own outfit so the look matches the name{' (' + look + ')' if look else ''}.")

# ---- contact sheet of shot midpoints
if a.sheet and mids:
    try:
        from PIL import Image, ImageDraw
        ims = [mids[n] for n, _, _ in shots if n in mids]; cols = 4 if OW < OH else 3
        tw = 270 if OW < OH else 480; th = int(tw * OH / OW); rows = (len(ims) + cols - 1) // cols
        sheet = Image.new('RGB', (tw * cols, th * rows), (20, 14, 30)); d = ImageDraw.Draw(sheet)
        for i, im in enumerate(ims):
            sheet.paste(im.resize((tw, th)), ((i % cols) * tw, (i // cols) * th)); d.text(((i % cols) * tw + 6, (i // cols) * th + 4), shots[i][0], fill=(255, 255, 255))
        os.makedirs(os.path.dirname(os.path.abspath(a.sheet)), exist_ok=True); sheet.save(a.sheet, quality=85)
    except Exception as e:
        warnings.append(f'could not write contact sheet: {e}')
done()
