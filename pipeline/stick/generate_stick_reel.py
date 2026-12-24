#!/usr/bin/env python3
"""LLM writes src/data.ts + src/scenes.tsx for the stickman fact reel kit and lists the objects its scenes show
(objects.json); every object is then drawn as an SVG illustration by its own LLM call (src/objects.ts), the way the
Meta AI fact video draws what it talks about. Mechanical checks, tsc, headless stills and a motion check gate it.

usage:
  generate_stick_reel.py --topic T --narration work/narration.json --project work/reel --kit .github/skills/stickman-reel \
                   --slug my-fact [--page-name NAME] [--notes ...] [--provider auto|gemini|...] [--model M] [--attempts 3] [--chrome PATH]

--project is a copy of <kit>/template with node_modules installed, public/voice.mp3 + public/fonts + public/sfx prepared
and src/rms.json generated. On success the files are written to the project and copied to <kit>/facts/<slug>/.
"""
import argparse, json, os, re, shutil, sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from generate_story import DEFAULT_MODEL, call_with_fallback, parse_files, read, run  # noqa: E402
sys.path.insert(0, str(HERE))
import jsexpr  # noqa: E402

ALLOWED_IMPORTS = {'react', 'remotion', './theme', './chrome', './figures', './props', './kit', './data'}
SFX_NAMES = {'tick', 'pop', 'stamp', 'printer', 'whoosh', 'ding', 'boing', 'drum', 'tada', 'pad'}
FIGURE_RE = re.compile(r'<(Stick|Walker|Crowd)\b')
# what counts as showing the thing a line talks about: a drawn object, or one of the kit props that is a thing itself
SHOWS_RE = re.compile(r'<(Obj|Planet|Earth|Sun|Moon|Clock|Bars|Counter|Heart|Bulb)\b')
OBJ_TAG_RE = re.compile(r'<Obj\b')
OBJ_USE_RE = re.compile(r'<Obj\b[^>]*?\bname=(?:"([^"]+)"|\'([^\']+)\'|\{\s*[\'"]([^\'"]+)[\'"]\s*\})')
OBJ_NAME = re.compile(r'^[a-z][a-z0-9-]{1,23}$')
OBJ_MIN, OBJ_MAX = 2, 6
OBJ_BOX = 400  # every object is drawn in a 400 x 400 box; <Obj w> scales it
OBJ_W, OBJ_W_MIN = 260, 220  # <Obj w> when a scene leaves it out; every object is shown at least once this wide
GROUND = 620  # y of the ground line in the 540 x 960 design space (kit.tsx)
PROP_TAGS = ('Obj', 'Planet', 'Earth', 'Moon', 'Clock', 'Countdown', 'Sun', 'Stamp', 'Big', 'Heart', 'Check', 'QMark', 'Exclaim', 'Bars', 'Label', 'Counter')
OVER_TAGS = PROP_TAGS + ('Bubble',)   # compared with each other; a speech bubble belongs next to the host, so not with the host
# how much of the smaller of two props the other may cover before they count as drawn on top of each other: words (a
# stamp, a headline, a label, a number) hardly any, two pictures a little, a small badge (a tick, a question mark) may
# sit on a corner
WORD_TAGS, BADGE_TAGS = ('Stamp', 'Big', 'Label', 'Counter', 'Bubble'), ('Check', 'QMark', 'Exclaim', 'Heart')
SHARE = {'word': 0.15, 'picture': 0.3, 'badge': 0.6}
SAMPLES = 9                 # moments of a scene at which its props are placed
CONTAINERS = ('g', 'Card', 'Board', 'Thought', 'svg')   # what can shift the props written inside it
STAGE = (8, 112, 532, 630)
GROUND_RE = re.compile(r'<(Ground|Sky|Room|Stage3)\b')   # the backgrounds that draw the ground line
LINE = (270, GROUND, 270, 4)                              # that line, as something words keep clear of  # left, top, right, bottom of where a prop may be put (tag chip above, caption card below)
SVG_SHAPES = {'circle', 'ellipse', 'rect', 'polygon', 'polyline', 'path', 'line'}
SVG_BAD = {'script', 'style', 'image', 'foreignObject', 'animate', 'animateTransform', 'animateMotion', 'set', 'text', 'filter', 'use', 'a'}
DRAW_SYSTEM = f'''You draw ONE object as a flat cartoon illustration in SVG, for a stickman fact reel. Return the SVG only: no markdown fences, no explanation.
Rules:
- Root: <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {OBJ_BOX} {OBJ_BOX}">. Transparent background: no plate, frame or full-size rect behind the object.
- The object fills the box: it spans at least 300 px in its longer direction, is centred on (200, 200) and stays inside 10 to 390.
- Draw the thing itself so that it is recognised at a glance, built from 6 to 14 layered shapes (circle, ellipse, rect with rx,
  polygon, path, line): the silhouette first, then the parts that make it what it is (ears, a nose, leaves, windows, wheels),
  then one to three small highlight or shadow shapes. Never a box with a word in it, never an abstract symbol.
- Show it from the side it is known by: an animal, a vehicle or a tool from the side with its whole body (head, legs or
  wheels, tail), a face, a building or a bottle from the front. Proportions as in a children's picture book.
- Doodle look, so it matches the reel: every main shape has stroke="#141414" stroke-width="6" stroke-linejoin="round"
  stroke-linecap="round" and a flat fill. Real things keep their real colours (a koala is grey, a leaf green, the Sun yellow,
  blood red, water blue). At most one linearGradient or radialGradient (inside <defs>).
- No <text>, <image>, <script>, <style>, <foreignObject>, <use>, <filter>, no animation elements, no CSS classes, no href; attributes only.'''
MOTION_MIN = 0.5  # % of scene-zone pixels that change (> 24 grey levels) between two stills of one scene; a static scene is ~0, a figure that only idles ~1.5
PUNCT = '।,.!?“”"\'‘’…()[]{}:;—-'
CAP_LINE_MAX = 38  # contract says 34; a little slack
BENGALI = re.compile(r'[\u0980-\u09FF]')
NUM = r'(-?\d+(?:\.\d+)?)'
CAP_RE = re.compile(r'\{\s*s:\s*' + NUM + r'\s*,\s*e:\s*' + NUM + r'\s*,\s*t:\s*(?P<q>[\'"`])(?P<t>(?:\\.|(?!(?P=q)).)*)(?P=q)', re.S)
SCENE_RE = re.compile(r'\{\s*s:\s*' + NUM + r'\s*,\s*e:\s*' + NUM + r'\s*,\s*C:\s*(\w+)\s*,?\s*\}')
TAG_RE = re.compile(r'\{\s*s:\s*' + NUM + r'\s*,\s*e:\s*' + NUM + r'\s*,\s*tag:')
SFX_RE = re.compile(r'\[\s*[\'"](\w+)[\'"]\s*,\s*' + NUM + r'\s*,\s*' + NUM + r'\s*\]')
NPX = 'npx.cmd' if os.name == 'nt' else 'npx'
NODE = 'node'


def pause_windows(narr):
    """(start, end) of every silence inserted by [pause N]: the gap before a line that has pause_before > 0."""
    out, lines = [], narr['lines']
    for i, L in enumerate(lines):
        if L.get('pause_before', 0) > 0 and i > 0:
            out.append((lines[i - 1]['t1'], L['t0']))
    return out


def words(s):
    s = re.sub(r'\{([^}]*)\}', r'\1', s).replace('\\n', ' ')
    return [w.strip(PUNCT).lower() for w in s.split() if w.strip(PUNCT)]


def english_only(src, narr, fname):
    """The narration is English (no Bengali letters) -> no Bengali text may appear in the generated file."""
    if any(BENGALI.search(L['text']) for L in narr['lines']):
        return []
    hits = [l.strip()[:60] for l in src.splitlines() if BENGALI.search(l)]
    return [f'{fname}: Bengali text found but the narration is English; write every tag/label/caption in English: ' + ' | '.join(hits[:4])] if hits else []


def block(src, name):
    """Text of `export const NAME ... ;` up to the next top-level export."""
    m = re.search(r'export const ' + name + r'\b', src)
    if not m:
        return ''
    rest = src[m.end():]
    n = re.search(r'\nexport ', rest)
    return rest[:n.start()] if n else rest


STOP = set('''the a an and or but so if then than that this these those there here it its is are was were be been being
have has had do does did not no yes with from into onto over under about after before while when where which who whom
whose what why how all any each every some many much more most few less least very just also only even still yet too
can could will would shall should may might must of to in on at by for as up out off down our your their his her my me
we you they them he she him i us one two three because into like than them he's it's isn't don't doesn't'''.split())
CAP_WRAP = 34


def wrap_rows(text, width=CAP_WRAP):
    rows, cur = [], ''
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > width:
            rows.append(cur); cur = w
        else:
            cur = f'{cur} {w}' if cur else w
    if cur:
        rows.append(cur)
    return rows


def mark_key(rows):
    """Wrap the most 'important' word of a caption in {braces}: longest non-stopword, ties -> earlier."""
    best = None
    for ri, r in enumerate(rows):
        for wi, w in enumerate(r.split()):
            core = w.strip(PUNCT)
            if len(core) >= 4 and core.lower() not in STOP and (best is None or len(core) > best[0]):
                best = (len(core), ri, wi)
    if best is None:
        return rows
    _, ri, wi = best
    ws = rows[ri].split()
    w = ws[wi]
    lead = w[:len(w) - len(w.lstrip(PUNCT))]
    core = w.strip(PUNCT)
    trail = w[len(lead) + len(core):]
    ws[wi] = f'{lead}{{{core}}}{trail}'
    return rows[:ri] + [' '.join(ws)] + rows[ri + 1:]


def ts_str(s):
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"


def auto_caps(narr):
    """Deterministic CAPS from narration.json: wrap at CAP_WRAP, <=2 rows per caption, long lines split into several
    captions with time shared in proportion to their character count. Used when the LLM's captions fail the checks."""
    out = []
    for L in narr['lines']:
        rows = wrap_rows(L['text'])
        chunks = [rows[i:i + 2] for i in range(0, len(rows), 2)] or [['']]
        weights = [len(' '.join(c)) or 1 for c in chunks]
        t, span = L['t0'], L['t1'] - L['t0']
        for c, w in zip(chunks, weights):
            e = t + span * w / sum(weights)
            text = ts_str(chr(1).join(mark_key(c))).replace(chr(1), '\\n')  # \x01 keeps the row break out of the escaper
            out.append(f'  {{ s: {t:.2f}, e: {e:.2f}, t: {text} }},')
            t = e
    return 'export const CAPS: Cap[] = [\n' + '\n'.join(out) + '\n];\n'


def replace_caps(src, new_block):
    m = re.search(r'export const CAPS\b', src)
    if not m:
        return src
    rest = src[m.end():]
    n = re.search(r'\nexport ', rest)
    end = m.end() + (n.start() + 1 if n else len(rest))
    return src[:m.start()] + new_block + src[end:]


def check_data(src, narr):
    errs = []
    total = narr['duration']
    for need in ("import rms from './rms.json'", 'export const RMS', 'export const TOTAL', 'export const CAPS',
                 'export const SPEAK', 'export const SCENE_TAGS', 'export const SFX'):
        if need not in src:
            errs.append(f'data.ts: missing `{need}`')
    m = re.search(r'export const TOTAL\s*=\s*' + NUM, src)
    if m and abs(float(m.group(1)) - total) > 0.051:
        errs.append(f'data.ts: TOTAL must be {total} (got {m.group(1)})')
    caps = [(float(a), float(b), t) for a, b, _, t in CAP_RE.findall(block(src, 'CAPS'))]
    lines = narr['lines']
    if not caps:
        errs.append('data.ts: CAPS is empty or not parseable (use `{ s: 1.2, e: 3.4, t: \'...\' }` literals)')
    elif not (0.8 * len(lines) <= len(caps) <= 2 * len(lines) + 2):
        errs.append(f'data.ts: {len(caps)} captions for {len(lines)} narration lines; write one caption per line (split a long line in two at most)')
    prev_e = -1
    for i, (s, e, t) in enumerate(caps):
        if s < 0 or e > total + 0.01 or e <= s:
            errs.append(f'data.ts: caption {i} has s={s} e={e}; need 0 <= s < e <= TOTAL={total}')
        if s < prev_e - 0.05:
            errs.append(f'data.ts: caption {i} starts at {s} before the previous one ends ({prev_e}); captions must not overlap')
        prev_e = e
        rows = t.split('\\n')
        if len(rows) > 2:
            errs.append(f'data.ts: caption {i} has {len(rows)} lines; max 2 (`\\n` once)')
        for r in rows:
            plain = re.sub(r'[{}]', '', r)
            if len(plain) > CAP_LINE_MAX:
                errs.append(f'data.ts: caption {i} line "{plain[:34]}…" is {len(plain)} chars; max 34 per line, break with \\n or split the caption')
        if t.count('{') != t.count('}') or t.count('{') > 3:
            errs.append(f'data.ts: caption {i}: use 1-2 balanced {{key}} marks')
        if '{' not in t and len(words(t)) > 4:
            errs.append(f'data.ts: caption {i} has no {{key word}}; mark one')
    if caps:
        narr_words = [w for L in lines for w in words(L['text'])]
        cap_words = [w for _, _, t in caps for w in words(t)]
        nset, cset = set(narr_words), set(cap_words)
        miss = [w for w in nset if w not in cset]
        extra = [w for w in cset if w not in nset]
        if len(miss) > max(1, 0.1 * len(nset)):
            errs.append('data.ts: captions drop narration words: ' + ' '.join(miss[:12]) + ' (captions must contain the exact narration text)')
        if len(extra) > max(1, 0.1 * len(cset)):
            errs.append('data.ts: captions contain words that are not in the narration: ' + ' '.join(extra[:12]))
        # every narration line should be covered by a caption that starts within its time span
        for L in lines:
            if not any(L['t0'] - 0.35 <= s <= L['t1'] for s, _, _ in caps):
                errs.append(f"data.ts: no caption starts inside line {L['i']} ({L['t0']}-{L['t1']}s: {L['text'][:40]}…)")
    for s, e in ((float(a), float(b)) for a, b in TAG_RE.findall(block(src, 'SCENE_TAGS'))):
        if e > total + 0.01 or e <= s:
            errs.append(f'data.ts: SCENE_TAG {s}-{e} outside 0..{total}')
    for name, s, v in SFX_RE.findall(block(src, 'SFX')):
        if name not in SFX_NAMES:
            errs.append(f'data.ts: SFX "{name}" does not exist ({", ".join(sorted(SFX_NAMES - {"pad", "tick"}))})')
        if float(s) > total or float(v) > 1:
            errs.append(f'data.ts: SFX {name} at {s}s vol {v}: second must be <= TOTAL and volume <= 1')
    return errs


def tags(body, names):
    """(start, tag, attribute text) of every JSX element in `body` whose tag is in `names`. Braces are followed, so the
    `>` of an expression such as {t > 12 ? 'a' : 'b'} does not end the tag."""
    for m in re.finditer(r'<(' + '|'.join(names) + r')\b', body):
        depth, i = 0, m.end()
        while i < len(body) and not (body[i] == '>' and depth == 0):
            depth += (body[i] == '{') - (body[i] == '}')
            i += 1
        yield m.start(), m.group(1), body[m.end():i]


def elements(body, names):
    return [(tag, attrs) for _, tag, attrs in tags(body, names)]


def lit(attrs, name, default=None):
    """A numeric prop: {270}, or the number an expression starts with ({270 + shake(f, 0, 6)}); `default` when the
    prop is missing or is not a number."""
    m = re.search(r'(?<![\w.])' + name + r'=\{\s*' + NUM + r'\s*(?:[-+*][^}]*)?\}', attrs)
    return float(m.group(1)) if m else default


def expr_of(attrs, name):
    """The expression of a `name={...}` prop, None when the prop is not there."""
    m = re.search(r'(?<![\w.])' + name + r'=\{', attrs)
    if not m:
        return None
    depth, i = 1, m.end()
    while i < len(attrs) and depth:
        depth += (attrs[i] == '{') - (attrs[i] == '}')
        i += 1
    return attrs[m.end():i - 1]


def prop_box(tag, attrs, num=None):
    """(x, y, half width, half height) of what a prop covers, or None when its place is not known. `num` reads a
    numeric prop: by default the plain number it is written as; timeline() passes one that works expressions out."""
    num = num or (lambda name, default=None: lit(attrs, name, default))
    x, y = num('x'), num('y')
    if x is None or y is None:
        return None
    chars = len((re.search(r'\btext=(["\'])(.*?)\1', attrs) or [0, 0, ''])[2])
    if tag == 'Obj':
        half = 0.36 * num('w', OBJ_W)   # a drawing fills about three quarters of its square
        return x, y, half, half
    if tag in ('Planet', 'Earth', 'Clock', 'Moon', 'Countdown'):
        r = num('r', {'Moon': 30, 'Countdown': 70}.get(tag, 60))
        return x, y, r, r
    if tag in ('Sun', 'Heart', 'Check'):
        half = {'Sun': 62, 'Heart': 36, 'Check': 40}[tag] * num('s', 1)
        return x, y, half, half
    if tag == 'Stamp':
        return x, y, (chars * 30 + 50) / 2, 34
    if tag == 'Big':
        size = num('size', 54)
        return x, y - size * 0.07, (chars * size * 0.58 + 40) / 2, size * 0.65
    if tag in ('QMark', 'Exclaim'):
        size = num('size', 120)
        return x, y, size * 0.22, size * 0.4
    if tag == 'Bars':
        n = len(re.findall(NUM, (re.search(r'values=\{\[(.*?)\]\}', attrs) or [0, ''])[1])) or 2
        w, h = n * num('w', 56) + (n - 1) * num('gap', 24), num('h', 200)
        return x, y - h / 2 + 5, w / 2, h / 2 + 30
    if tag == 'Label' and chars:        # handwriting without a box; y is its baseline
        size = num('size', 28)
        wide = chars * size * 0.42
        anchor = (re.search(r'\banchor=(["\'])(\w+)\1', attrs) or [0, 0, 'middle'])[2]
        return x + {'start': wide / 2, 'end': -wide / 2}.get(anchor, 0), y - size * 0.28, wide / 2, size * 0.5
    if tag == 'Counter':                # the number it counts up to, with its prefix and suffix; y is its baseline
        to, size = num('to'), num('size', 72)
        if to is None:
            return None
        chars = len(f'{to:,.{int(num("decimals", 0))}f}') + sum(len(m.group(2)) for m in re.finditer(r'\b(?:prefix|suffix)=(["\'])(.*?)\1', attrs))
        return x, y - size * 0.3, chars * size * 0.56 / 2, size * 0.45
    if tag == 'Bubble' and chars:
        size = num('size', 26)
        return x, y + 8, (num('w') or max(60, chars * size * 0.55 + 36)) / 2, (size * 1.2 + 22) / 2 + 10
    return None


def hosts(body, everyone=False):
    """(x, feet y, scale) of every plain stickman in a scene whose place is a number: a <Stick> without a colour, and
    where a <Walker> comes to rest."""
    out = []
    for tag, attrs in elements(body, ('Stick', 'Walker')):
        if not everyone and re.search(r'\bcolor=', attrs):   # `everyone`: the coloured figures too
            continue
        s = lit(attrs, 's', 1.0)
        if tag == 'Walker':
            m = re.search(r'\bto=\{\[\s*' + NUM + r'\s*,\s*(GROUND|' + NUM[1:-1] + r')\s*\]\}', attrs)
            if m:
                out.append((float(m.group(1)), GROUND if m.group(2) == 'GROUND' else float(m.group(2)), s))
        else:
            x, y = lit(attrs, 'x'), GROUND if re.search(r'\by=\{\s*GROUND\s*\}', attrs) else lit(attrs, 'y')
            if x is not None and y is not None:
                out.append((x, y, s))
    return out


def check_layout(c, body):
    """A prop that is drawn across the host: the reels of 24 Dec 2026 had an arrow through its body and a planet behind
    its head, and the first reel written against the rule "keep the host's column free" still put a gauge behind the
    head and a stamp across the face. Compared: the host's head and chest against what each prop covers, where both
    stand at plain numbers."""
    errs = []
    for hx, hy, s in hosts(body):
        top, bottom, half = hy - 272 * s, hy - 105 * s, 48 * s
        for tag, attrs in elements(body, PROP_TAGS):
            box = prop_box(tag, attrs)
            if not box:
                continue
            x, y, hw, hh = box
            if abs(x - hx) < half + hw - 8 and y + hh > top + 8 and y - hh < bottom - 8:
                name = re.search(r'\b(?:name|text)=(["\'])(.*?)\1', attrs)
                what = f'<{tag}' + (f' "{name.group(2)}"' if name else '') + '>'
                side = f'x >= {hx + half + hw + 15:.0f}' if hx + half + hw + 15 <= 540 - hw * 0.6 else f'x <= {hx - half - hw - 15:.0f}'
                errs.append(f'scenes.tsx: {c} draws {what} at ({x:.0f}, {y:.0f}) across the host, who stands at x={hx:.0f} with head and chest from '
                            f'y={top:.0f} to y={bottom:.0f}. Keep the host\'s column free: move the prop beside it ({side}), or wholly above its '
                            f'head (lowest point above y={top - 10:.0f}), or move the host to the other side')
    return errs


def guard(body, start):
    """How the element at `start` is switched on: None = always there, (condition, True) for `{cond && <X/>}` and the
    first arm of a ternary, (condition, False) for its second arm, False when that cannot be read."""
    head = body[:start].rstrip()
    if head.endswith('('):
        head = head[:-1].rstrip()
    arm = 2 if head.endswith('&&') else 1 if head.endswith('?') or head.endswith(':') else 0
    if not arm:
        return None
    second, head, depth, mark = head.endswith(':'), head[:-arm], 0, None
    for i in range(len(head) - 1, -1, -1):
        depth += (head[i] in '})') - (head[i] in '{(')
        if depth < 0:
            if head[i] != '{' or (second and mark is None):
                return False
            return head[i + 1:mark].strip(), not second
        if second and depth == 0 and head[i] == '?' and mark is None:
            mark = i
    return False


def groups(body, start):
    """The <g transform=...> groups the element at `start` is written inside, outermost first: their transforms as
    text ('' for a group without one). None when it sits in something that places its children itself (a Card)."""
    marks = [(i, tag, attrs) for i, tag, attrs in tags(body[:start], CONTAINERS) if not attrs.rstrip().endswith('/')]
    marks += [(m.start(), '/', '') for m in re.finditer(r'</(?:' + '|'.join(CONTAINERS) + r')\s*>', body[:start])]
    stack = []
    for _, tag, attrs in sorted(marks):
        if tag == '/':
            if stack:
                stack.pop()
        else:
            stack.append((tag, attrs))
    out = []
    for tag, attrs in stack:
        m = re.search(r'\btransform=(?:"([^"]*)"|\{`([^`]*)`\})', attrs)
        if tag != 'g' or (not m and 'transform=' in attrs):
            return None
        out.append((m.group(1) if m.group(1) is not None else m.group(2)) if m else '')
    return out


def shifted(transforms, scope):
    """How far `transforms` (see groups) move what is inside them: the sum of their translate(a, b). None when one of
    them scales or its numbers cannot be worked out."""
    dx = dy = 0.0
    for tr in transforms:
        if 'scale(' in tr or 'matrix(' in tr:
            return None
        at = tr.find('translate(')
        if at < 0:
            continue
        depth, parts, part = 1, [], ''
        for ch in tr[at + len('translate('):]:
            depth += (ch in '({') - (ch in ')}')
            if depth == 0:
                break
            if ch == ',' and depth == 1:
                parts.append(part)
                part = ''
            else:
                part += ch
        vals = [jsexpr.evaluate(re.sub(r'^\s*\$\{(.*)\}\s*$', r'\1', p, flags=re.S), scope) for p in parts + [part]]
        if len(vals) > 2 or not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals):
            return None
        dx, dy = dx + vals[0], dy + (vals[1] if len(vals) == 2 else 0)
    return dx, dy


def timeline(body, s=0.0, e=3.0):
    """Every prop of a scene with what it covers at SAMPLES moments of it: dicts with `label`, `kind`, `tag`, `start`
    (where its tag begins), `attrs`, `guard` and `boxes`, one (x, y, half width, half height) per moment, None when
    the prop is not on screen then (not popped in yet, or its `cond && <X/>` is false). A place written as an
    expression is worked out (jsexpr), also inside <g transform="translate(a,b)">, so a prop that moves is followed.
    A prop whose place cannot be worked out is left out."""
    frames = max(1, int(round((e - s) * 30)))
    consts = jsexpr.declared(body)
    scopes = [jsexpr.Scope(int((i + 0.5) * frames / SAMPLES), s, frames, consts) for i in range(SAMPLES)]
    out = []
    for start, tag, attrs in tags(body, OVER_TAGS):
        cond, around = guard(body, start), groups(body, start)
        if cond is False or around is None:
            continue
        boxes = []
        for scope in scopes:
            box, shown = None, True
            if cond:
                v = jsexpr.evaluate(cond[0], scope)
                if v is None:
                    boxes = None
                    break
                shown = bool(v) == cond[1]
            if shown and tag != 'Counter' and expr_of(attrs, 'k') is not None:   # a Counter's k is how far it has counted
                v = jsexpr.evaluate(expr_of(attrs, 'k'), scope)
                shown = not (isinstance(v, (int, float)) and v < 0.3)
            if shown:
                def num(name, default=None, attrs=attrs, scope=scope):
                    src = expr_of(attrs, name)
                    if src is None:
                        return default
                    v = jsexpr.evaluate(src, scope)
                    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else lit(attrs, name, default)
                box, shift = prop_box(tag, attrs, num), shifted(around, scope)
                if box is None or shift is None:
                    boxes = None
                    break
                box = (box[0] + shift[0], box[1] + shift[1], box[2], box[3])
            boxes.append(box)
        if boxes and any(boxes):
            name = re.search(r'\b(?:name|text)=(["\'])(.*?)\1', attrs)
            out.append({'label': f'<{tag}' + (f' "{name.group(2)}"' if name else '') + '>', 'tag': tag, 'start': start, 'attrs': attrs, 'guard': cond,
                        'kind': 'word' if tag in WORD_TAGS else 'badge' if tag in BADGE_TAGS else 'picture', 'boxes': boxes})
    return out


def over(a, b, kind):
    w = min(a[0] + a[2], b[0] + b[2]) - max(a[0] - a[2], b[0] - b[2])
    h = min(a[1] + a[3], b[1] + b[3]) - max(a[1] - a[3], b[1] - b[3])
    return w > 0 and h > 0 and w * h >= SHARE[kind] * 4 * min(a[2] * a[3], b[2] * b[3])


def clashes(items):
    """(top, under, moment) for every two props that are on top of each other for more than half of the moments at
    which both are on screen. A prop that flies past another, or hits it at the end of its way, is not one."""
    out = []
    for i, a in enumerate(items):
        for b in items[i + 1:]:
            kind = 'badge' if 'badge' in (a['kind'], b['kind']) else 'word' if 'word' in (a['kind'], b['kind']) else 'picture'
            both = [n for n in range(SAMPLES) if a['boxes'][n] and b['boxes'][n]]
            hits = [n for n in both if over(a['boxes'][n], b['boxes'][n], kind)]
            if 2 * len(hits) > len(both):
                # the one to move: the words when one of the two is words, else the one written later (it is drawn on top)
                top, under = (a, b) if a['kind'] == 'word' and b['kind'] != 'word' else (b, a)
                out.append((top, under, hits[0]))
    return out


def grounded(body, items):
    """The words of a scene that are written across its ground line (a label put at y={GROUND}): the line strikes them through."""
    if not GROUND_RE.search(body):
        return []
    return [it for it in items if it['kind'] == 'word' and any(b and b[1] - b[3] < GROUND - 2 and b[1] + b[3] > GROUND + 2 for b in it['boxes'])]


def check_overlaps(c, body, s=0.0, e=3.0):
    """Two props drawn on top of each other: the real reels of 24 Dec 2026 had a stamp across the picture it named and
    a lightning bolt on the Sun. Compared pair by pair at SAMPLES moments of the scene (see timeline), so labels,
    numbers and props that move are in it, and props that take turns in one place are not held against each other."""
    errs, items = [], timeline(body, s, e)
    for it in grounded(body, items):
        x, y, w, h = next(b for b in it['boxes'] if b)
        at = lit(it['attrs'], 'y')
        errs.append(f'scenes.tsx: {c} writes {it["label"]} across the ground line (y={GROUND}), which strikes it through. Put it above the line'
                    + (f' (y <= {at + GROUND - 6 - y - h:.0f})' if at is not None else '') + ' or under it in the ground band'
                    + (f' (y >= {at + GROUND + 8 - y + h:.0f})' if at is not None else ''))
    for top, under, n in clashes(items):
        (tx, ty, tw, th), (ux, uy, uw, uh) = top['boxes'][n], under['boxes'][n]
        where = [w for ok, w in ((uy - uh - 2 * th - 12 >= 118, f'above it (y <= {uy - uh - th - 12:.0f})'),
                                 (ux + uw + 2 * tw + 12 <= 532, f'right of it (x >= {ux + uw + tw + 12:.0f})'),
                                 (ux - uw - 2 * tw - 12 >= 8, f'left of it (x <= {ux - uw - tw - 12:.0f})'),
                                 (uy + uh + 2 * th + 12 <= 600, f'below it (y >= {uy + uh + th + 12:.0f})')) if ok]
        moving = any(len({b for b in it['boxes'] if b}) > 1 for it in (top, under))
        errs.append(f'scenes.tsx: {c} draws {top["label"]} at ({tx:.0f}, {ty:.0f}) on top of {under["label"]} at ({ux:.0f}, {uy:.0f})'
                    + (' for most of the time both are on screen' if moving else '') + '. Every prop has a place of its own: '
                    + (f'move {top["label"]} ' + ' or '.join(where) if where else 'make one of them smaller')
                    + ', or show them one after the other. Words belong in the headline strip (y 150-215) or beside the picture, never across it')
    return errs


def free_spot(boxes, blocked, gap=10):
    """The smallest shift (dx, dy) that takes `boxes` (one prop, at the moments it is on screen) clear of everything in
    `blocked` and keeps it on the stage. None when there is no room."""
    best = None
    for dx in range(-400, 401, 10):
        for dy in range(-400, 401, 10):
            far = dx * dx + dy * dy
            if best and far >= best[0]:
                continue
            if all(STAGE[0] <= x + dx - w and x + dx + w <= STAGE[2] and STAGE[1] <= y + dy - h and y + dy + h <= STAGE[3]
                   and not any(abs(x + dx - bx) < w + bw + gap and abs(y + dy - by) < h + bh + gap for bx, by, bw, bh in blocked)
                   for x, y, w, h in boxes):
                best = (far, dx, dy)
    return best[1:] if best else None


def scene_body(src, c):
    """The match whose group 1 is the code of scene component `c`."""
    return re.search(r'(?:export\s+)?const\s+' + c + r'\b[^=]*=\s*(.*?)(?=\n(?:export\s+)?const\s+\w+\s*[:=]|\nexport const SCENES|\Z)', src, re.S)


MOVE = {name: re.compile(r'((?<![\w.])' + name + r'=\{\s*)' + NUM + r'(?=\s*(?:[-+][^{}]*)?\})') for name in 'xy'}


def settle(src, narr, everything=True):
    """What the checks would send back as a layout fault is put right here instead. Always: words written across the
    ground line are lifted off it (as mechanical as the captions, no reason to ask the writer). With `everything`
    (the writer's last attempt): a prop on top of another or across the host as well, so that neither an overlap nor
    a lost reel comes of it. The prop goes to the nearest free place of its scene (the leading number of its x and y
    is rewritten, so one that moves keeps its way); a stamp, a label or a badge that has no room is taken out.
    Returns (source, notes). What can be neither moved nor taken out stays, and the checks that follow fail on it."""
    notes = []
    for _ in range(40):
        clean, job = code_only(src), None
        for s, e, c in ((float(a), float(b), c) for a, b, c in SCENE_RE.findall(block(clean, 'SCENES'))):
            comp = scene_body(clean, c)
            if not comp:
                continue
            body = comp.group(1)
            items = timeline(body, s, e)
            columns = [(hx, hy - 188.5 * k, 48 * k, 83.5 * k) for hx, hy, k in hosts(body)]   # head and chest, as in check_layout
            pairs = [(it, None) for it in grounded(body, items)]
            if everything:
                pairs += [(top, under) for top, under, _ in clashes(items)]
                pairs += [(it, None) for it in items if it['tag'] in PROP_TAGS for hx, hy, hw, hh in columns
                          if any(b and abs(b[0] - hx) < hw + b[2] - 8 and abs(b[1] - hy) < hh + b[3] - 8 for b in it['boxes'])]
            if pairs:
                # where nothing is moved to: every figure from its hair to its feet (the check itself guards head and chest)
                figures = {(hx, hy - 150 * k, 60 * k, 150 * k) for hx, hy, k in hosts(body, everyone=True)}
                if GROUND_RE.search(body):
                    figures.add(LINE)   # held against words only, see below
                job = (c, comp.start(1), items, figures, pairs[0])
                break
        if not job:
            break
        c, at, items, figures, pair = job
        done = False
        for it in [p for p in pair if p]:
            a0 = at + it['start'] + 1 + len(it['tag'])
            attrs = src[a0:a0 + len(it['attrs'])]
            if not (MOVE['x'].search(attrs) and MOVE['y'].search(attrs)):
                continue
            blocked = {b for o in items if o is not it for b in o['boxes'] if b} | (figures if it['kind'] == 'word' else figures - {LINE})
            spot = free_spot({b for b in it['boxes'] if b}, blocked) or free_spot({b for b in it['boxes'] if b}, blocked, gap=0)
            if spot:
                for name, d in zip('xy', spot):
                    attrs = MOVE[name].sub(lambda m, d=d: f'{m.group(1)}{float(m.group(2)) + d:g}', attrs, count=1)
                src = src[:a0] + attrs + src[a0 + len(it['attrs']):]
                notes.append(f'{c}: {it["label"]} moved by ({spot[0]:+d}, {spot[1]:+d}) to a place of its own')
                done = True
                break
        if not done:
            for it in [p for p in pair if p and p['kind'] != 'picture' and p['attrs'].rstrip().endswith('/')]:
                a0 = at + it['start']
                src = src[:a0] + ('' if it['guard'] is None else 'null') + src[a0 + 1 + len(it['tag']) + len(it['attrs']) + 1:]
                notes.append(f'{c}: {it["label"]} taken out, there is no room for it')
                done = True
                break
        if not done:
            notes.append(f'{c}: {pair[0]["label"]} could not be given a place of its own')
            break
    return src, notes


def answer_start(narr):
    """The second at which the answer is spoken, None when the narration is not in the picker's shape. Paragraphs are
    the intro questions (two; reels written before 24 Dec 2026 and scripts given by hand may have one) and then the
    answer ("...!"). Everything before that second is the intro."""
    paras = []
    for L in narr['lines']:
        if L.get('para', True) or not paras:
            paras.append([L])
        else:
            paras[-1].append(L)
    if len(paras) < 3 or not str(paras[0][-1]['text']).rstrip().endswith('?'):
        return None
    return next((p[0]['t0'] for p in paras[1:3] if str(p[-1]['text']).rstrip().endswith('!')), None)


def code_only(src):
    """The source without its comments: a comment that mentions <Stick> or <Obj> is not a figure or an object."""
    blank = lambda m: re.sub(r'[^\n]', ' ', m.group())   # same length, so a place in it is the same place in the source
    return re.sub(r'//[^\n]*', blank, re.sub(r'/\*.*?\*/', blank, src, flags=re.S))


def check_scenes(src, narr):
    errs = []
    total = narr['duration']
    hosted = 0
    src = code_only(src)
    answer = answer_start(narr)
    for mod in re.findall(r'^\s*import\s[^;]*?from\s+[\'"]([^\'"]+)[\'"]', src, re.M):
        if mod not in ALLOWED_IMPORTS:
            errs.append(f'scenes.tsx: import "{mod}" is not allowed (only react, remotion, ./theme, ./chrome, ./figures, ./props, ./kit, ./data)')
    if re.search(r'\bstaticFile\b|\bImg\b|<img', src):
        errs.append('scenes.tsx: no images/staticFile; draw everything with SVG')
    scenes = [(float(a), float(b), c) for a, b, c in SCENE_RE.findall(block(src, 'SCENES'))]
    if len(scenes) < 3:
        errs.append('scenes.tsx: SCENES must list at least 3 `{ s, e, C }` entries (plain number literals)')
        return errs
    if abs(scenes[0][0]) > 0.011:
        errs.append(f'scenes.tsx: first scene must start at 0 (got {scenes[0][0]})')
    if abs(scenes[-1][1] - total) > 0.011:
        errs.append(f'scenes.tsx: last scene must end at TOTAL={total} (got {scenes[-1][1]})')
    bounds = sorted({round(x, 2) for L in narr['lines'] for x in (L['t0'], L['t1'])})
    pauses = pause_windows(narr)
    for i, (s, e, c) in enumerate(scenes):
        if e - s < 1.0:
            errs.append(f'scenes.tsx: scene {i} ({c}) lasts {e - s:.2f}s; minimum 1.2 s')
        if e - s > 12 and i != len(scenes) - 1:
            errs.append(f'scenes.tsx: scene {i} ({c}) lasts {e - s:.1f}s; split it (max 10 s)')
        if i and abs(scenes[i - 1][1] - s) > 0.011:
            errs.append(f'scenes.tsx: gap/overlap between scene {i - 1} (ends {scenes[i - 1][1]}) and scene {i} (starts {s}); e of one must equal s of the next')
        if 0 < i and min(abs(s - b) for b in bounds) > 0.75:
            errs.append(f'scenes.tsx: cut at {s}s is inside a narration line; cut at a line boundary (one of {", ".join(str(b) for b in bounds if abs(b - s) < 3) or "the line start/end times"})')
        comp = scene_body(src, c)
        if not comp:
            errs.append(f'scenes.tsx: scene component {c} is not defined')
            continue
        body = comp.group(1)
        hosted += bool(FIGURE_RE.search(body))
        if '<Stage' not in body and not re.search(r'<[A-Z]\w*\s+\{\.\.\.p\}', body):
            errs.append(f'scenes.tsx: {c} does not render <Stage dur={{dur}}>; every scene must wrap its SVG in Stage')
        if not FIGURE_RE.search(body) and not SHOWS_RE.search(body):
            errs.append(f'scenes.tsx: {c} shows nothing; every scene needs the thing its line talks about (an <Obj> or a kit prop such as Planet, Clock, Bars, Counter) or the host (<Stick> / <Walker> / <Crowd>)')
        elif i in (0, len(scenes) - 1) and not FIGURE_RE.search(body):
            errs.append(f'scenes.tsx: {c} is the {"hook" if i == 0 else "closing"} scene and needs the host (<Stick> or <Walker>)')
        elif answer is not None and s < answer - 0.3 and not FIGURE_RE.search(body):
            errs.append(f'scenes.tsx: {c} ({s}-{e}s) is part of the intro, which runs until the answer at {answer}s; the host stays on screen through '
                        'the whole intro (<Stick> where the <Walker> of the first scene came to rest)')
        if re.search(r'<(div|span|p|h\d|img)\b', body):
            errs.append(f'scenes.tsx: {c} uses HTML elements inside Stage; only SVG elements render there')
        errs += check_layout(c, body) + check_overlaps(c, body, s, e)
    # optional [pause N] in a hand-written script: the line after the silence must start a new scene
    for ps, pe in pauses:
        if not any(abs(s - pe) < 0.3 for s, _, _ in scenes):
            errs.append(f'scenes.tsx: start a new scene at {pe}s (the narration resumes after a {ps}-{pe}s pause)')
    if len(scenes) >= 5 and hosted == len(scenes):
        errs.append('scenes.tsx: the host is in every scene; it belongs in the hook, the answer and the closing scene and otherwise only where it has '
                    'something to do. Give at least one explanation scene to the object alone (large, in the middle, no <Stick>)')
    if len(scenes) < max(3, int(total / 8)):
        errs.append(f'scenes.tsx: only {len(scenes)} scenes for {total}s; aim for one cut every 3-6 s')
    return errs


def check_objects(text, scenes_src):
    """objects.json against the scenes -> (objects, errors): every object is shown by an <Obj name="...">, and every <Obj>
    names a listed object with a literal string."""
    try:
        objs = json.loads(text)
    except json.JSONDecodeError as e:
        return [], [f'objects.json is not valid JSON: {e}']
    if not isinstance(objs, list) or not all(isinstance(o, dict) for o in objs):
        return [], ['objects.json must be a JSON list of { "name": "...", "draw": "..." } entries']
    errs, names, scenes_src = [], [str(o.get('name', '')) for o in objs], code_only(scenes_src)
    if not OBJ_MIN <= len(objs) <= OBJ_MAX:
        errs.append(f'objects.json lists {len(objs)} objects; list {OBJ_MIN} to {OBJ_MAX}, the things the narration talks about that the kit has no prop for')
    for o, n in zip(objs, names):
        if not OBJ_NAME.match(n):
            errs.append(f'objects.json: name {n!r} must be lowercase letters, digits and dashes (2-24 characters), e.g. "koala" or "blood-cell"')
        if not 15 <= len(str(o.get('draw', '')).strip()) <= 320:
            errs.append(f'objects.json: "{n}" needs a "draw" text of 15 to 320 characters that says what the object looks like (shape, parts, colours)')
    for n in sorted({n for n in names if names.count(n) > 1}):
        errs.append(f'objects.json: "{n}" is listed twice')
    used = [a or b or c for a, b, c in OBJ_USE_RE.findall(scenes_src)]
    if len(used) != len(OBJ_TAG_RE.findall(scenes_src)):
        errs.append('scenes.tsx: every <Obj> needs a literal name, e.g. <Obj name="koala" ... /> (no variable, no expression)')
    for n in sorted(set(used) - set(names)):
        errs.append(f'scenes.tsx: <Obj name="{n}"> is not in objects.json ({", ".join(names) or "empty"}); list it there with a "draw" text')
    for n in [n for n in dict.fromkeys(names) if n not in used]:
        errs.append(f'objects.json: "{n}" is never shown; put <Obj name="{n}" ... /> into the scene whose line talks about it, or leave it out')
    widest = {}
    for _, attrs in elements(scenes_src, ('Obj',)):
        m = OBJ_USE_RE.search('<Obj' + attrs + '>')
        n = next((v for v in (m.groups() if m else ()) if v), '')
        widest[n] = max(widest.get(n, 0), lit(attrs, 'w', OBJ_W if not re.search(r'(?<![\w.])w=', attrs) else OBJ_W_MIN))
    for n, w in widest.items():
        if n in names and w < OBJ_W_MIN:
            errs.append(f'scenes.tsx: "{n}" is never shown larger than w={w:.0f}, too small to be seen for what it is. Show every object at least '
                        'once at w 240-340 (320-420 when it has the scene to itself); smaller extra copies of it are fine')
    return objs, errs


def declared_objects(ts_src):
    """The names in an objects.ts (the keys of OBJECTS)."""
    return re.findall(r'^\s*["\']?([a-z][a-z0-9-]*)["\']?\s*:', block(ts_src, 'OBJECTS'), re.M)


def clean_object(text, name):
    """An LLM's SVG drawing of one object -> (markup for the inside of a 400 x 400 box, error or None). Strips fences and
    everything that is not a drawing (script, style, image, text, event handlers, a plate behind the object), fits another
    viewBox into the box and prefixes the ids, so two objects in one scene cannot share a gradient."""
    text = re.sub(r'^```[a-zA-Z]*\s*|\s*```$', '', text.strip(), flags=re.M)
    a, b = text.find('<svg'), text.rfind('</svg>')
    if a < 0 or b < 0:
        return None, 'no <svg> ... </svg> in the reply'
    try:
        root = ET.fromstring(re.sub(r'\sxlink:href=', ' href=', text[a:b + 6]))
    except ET.ParseError as e:
        return None, f'not well-formed XML ({e})'
    tag = lambda el: el.tag.split('}')[-1]
    if tag(root) != 'svg':
        return None, 'root element is not <svg>'
    try:
        x0, y0, w, h = (float(v) for v in re.split(r'[ ,]+', (root.get('viewBox') or '').strip()))
    except ValueError:
        x0, y0, w, h = 0.0, 0.0, float(OBJ_BOX), float(OBJ_BOX)
    if w <= 0 or h <= 0:
        return None, 'viewBox has no size'
    parents = {c: p for p in root.iter() for c in p}
    for el, par in parents.items():
        if tag(el) in SVG_BAD:
            par.remove(el)

    def num(el, k, full):
        v = (el.get(k) or '0').strip()
        try:
            return float(v[:-1]) / 100 * full if v.endswith('%') else float(re.sub(r'[a-z]+$', '', v))
        except ValueError:
            return 0.0
    for el in list(root):   # a plate behind the object
        if tag(el) == 'rect' and num(el, 'width', w) >= 0.94 * w and num(el, 'height', h) >= 0.94 * h:
            root.remove(el)
    shapes = sum(1 for el in root.iter() if tag(el) in SVG_SHAPES)
    if shapes < 4:
        return None, f'only {shapes} shapes; draw the object from 6 to 14 layered shapes'
    ids = {el.get('id') for el in root.iter() if el.get('id')}
    for el in root.iter():
        for k in list(el.attrib):
            if k.lower().startswith('on') or k in ('class', 'style') or k.split('}')[-1] == 'href':
                del el.attrib[k]
            elif k == 'id':
                el.set(k, f'o-{name}-{el.attrib[k]}')
            elif '#' in el.attrib[k]:   # url(#gradient); a colour like #141414 is not an id of this drawing
                el.set(k, re.sub(r'#([A-Za-z_][\w.-]*)', lambda m: f'#o-{name}-{m.group(1)}' if m.group(1) in ids else m.group(0), el.attrib[k]))
    ET.register_namespace('', 'http://www.w3.org/2000/svg')
    inner = ''.join(ET.tostring(c, encoding='unicode') for c in root)
    inner = re.sub(r'\s+xmlns(:\w+)?="[^"]*"', '', inner)
    inner = re.sub(r'>\s+<', '><', inner).strip()
    if (x0, y0, w, h) != (0.0, 0.0, float(OBJ_BOX), float(OBJ_BOX)):
        k = OBJ_BOX / max(w, h)
        inner = f'<g transform="translate({(OBJ_BOX - w * k) / 2 - x0 * k:.2f},{(OBJ_BOX - h * k) / 2 - y0 * k:.2f}) scale({k:.4f})">{inner}</g>'
    if len(inner) > 24000:
        return None, f'the drawing is {len(inner)} characters long; keep it to 6 to 14 simple shapes'
    return inner, None


def name_card(name):
    """What stands in for an object no model could draw: its name on a card."""
    label = re.sub(r'[^A-Z0-9 ]', '', name.replace('-', ' ').upper())[:14]
    return ('<rect x="30" y="130" width="340" height="140" rx="28" fill="#FFD93D" stroke="#141414" stroke-width="6"/>'
            f'<text x="200" y="217" text-anchor="middle" font-family="Baloo" font-weight="800" font-size="{46 if len(label) <= 9 else 34}" fill="#141414">{label}</text>')


def draw_objects(objs, topic, provider, model, drawn):
    """One LLM call per object that is not in `drawn` yet (three tries each), so a rewrite of the scenes does not draw
    the same thing again. An object no model could draw becomes a name card: a drawing never costs the day's reel.
    Returns the tokens spent (in, out)."""
    tin = tout = 0
    for o in objs:
        key = (o['name'], o['draw'])
        if key in drawn:
            continue
        user = f"Object: {o['name']}\nWhat to draw: {o['draw']}\nIt illustrates this fact reel: {topic}"
        messages, svg, err = [{'role': 'user', 'content': user}], None, None
        for _ in range(3):
            try:
                text, usage, _, _ = call_with_fallback(provider, model, DRAW_SYSTEM, messages, 4000)
            except SystemExit as e:
                err = f'no LLM could answer ({str(e)[:160]})'
                break
            tin += usage.get('prompt_tokens') or 0; tout += usage.get('completion_tokens') or 0
            svg, err = clean_object(text, o['name'])
            if not err:
                break
            print(f'    object {o["name"]}: retry ({err})')
            messages = [{'role': 'user', 'content': user}, {'role': 'assistant', 'content': text[:8000]},
                        {'role': 'user', 'content': f'That SVG was rejected: {err}. Return the corrected SVG only.'}]
        if err:
            print(f'::warning title=Object not drawn::"{o["name"]}" could not be drawn ({err}); its name on a card stands in')
            svg = name_card(o['name'])
        else:
            print(f'    object {o["name"]}: drawn ({len(svg)} chars)')
        drawn[key] = svg
    return tin, tout


def objects_ts(objs, drawn):
    rows = [f'  {json.dumps(o["name"])}: {json.dumps(drawn[(o["name"], o["draw"])])},' for o in objs]
    return ('// Written by pipeline/stick/generate_stick_reel.py: the objects of this reel (objects.json), each drawn by an LLM.\n'
            'export const OBJECTS: Record<string, string> = {\n' + '\n'.join(rows) + '\n};\n')


def tsc(project):
    rc, out = run([NPX, 'tsc', '--noEmit', '-p', 'tsconfig.json'], project, timeout=300)
    if rc:
        return ['tsc --noEmit failed:\n' + '\n'.join(l for l in out.splitlines() if 'error' in l.lower())[:3000]]
    return []


def stills(project, narr, scenes, chrome, max_scenes=12):
    """Render two frames per scene (30 % and 70 % in); flag flat frames and scenes where nothing moves between the two;
    build a contact sheet in project/debug. Stills are rendered with inputProps {still:true} so the Stage push-in is off
    and any difference between the two frames is real scene motion."""
    from PIL import Image, ImageChops, ImageStat
    fps = 30
    last = int(round(narr['duration'] * fps)) - 1
    picks = scenes if len(scenes) <= max_scenes else [scenes[int(i * len(scenes) / max_scenes)] for i in range(max_scenes)]
    pairs = [(c, min(last, int(round((s + 0.3 * (e - s)) * fps))), min(last, int(round((s + 0.7 * (e - s)) * fps)))) for s, e, c in picks]
    frames = sorted({f for _, a, b in pairs for f in (a, b)})
    outdir = project / 'out' / 'stills'
    shutil.rmtree(outdir, ignore_errors=True)
    env = {'BROWSER': chrome} if chrome else {}
    rc, out = run([NODE, 'tools/stills.mjs', str(outdir), *map(str, frames)], project, env, timeout=1200)
    if rc:
        return [f'rendering stills failed (exit {rc}); the composition throws at runtime:\n' + out[-3000:]]
    errs, tiles = [], []
    zone = (0, 230, 1080, 1440)  # scene zone only (no chrome, no captions)

    def load(f):
        p = outdir / f'f_{f:05d}.png'
        return Image.open(p).convert('L').crop(zone) if p.exists() else None

    for c, fa, fb in pairs:
        a, b = load(fa), load(fb)
        if a is None or b is None:
            errs.append(f'stills for {c} (frames {fa}, {fb}) were not produced'); continue
        for f, im in ((fa, a), (fb, b)):
            sd = ImageStat.Stat(im).stddev[0]
            if sd < 6:
                errs.append(f'scene {c} at t={f / fps:.1f}s renders as a flat colour (stddev {sd:.1f}); it is missing <Stage>, a background or its content is off-screen')
        diff = ImageChops.difference(a, b).point(lambda v: 255 if v > 24 else 0)
        motion = 100 * diff.histogram()[255] / (diff.width * diff.height)
        if motion < MOTION_MIN:
            errs.append(f'scene {c} does not move between t={fa / fps:.1f}s and t={fb / fps:.1f}s (only {motion:.2f}% of the pixels change); '
                        'animate it: drive poses/positions from f or t (ramp, Walker, pose changes, pop() on props that appear during the scene)')
        tiles.append(Image.open(outdir / f'f_{fa:05d}.png').convert('RGB').resize((270, 480)))
    if tiles:
        sheet = Image.new('RGB', (270 * min(7, len(tiles)), 480 * ((len(tiles) + 6) // 7)), 'white')
        for i, t in enumerate(tiles):
            sheet.paste(t, (270 * (i % 7), 480 * (i // 7)))
        (project / 'debug').mkdir(exist_ok=True)
        sheet.save(project / 'debug' / 'sheet.png')
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topic', required=True)
    ap.add_argument('--narration', required=True)
    ap.add_argument('--project', required=True)
    ap.add_argument('--kit', required=True)
    ap.add_argument('--slug', required=True)
    ap.add_argument('--page-name', default='')
    ap.add_argument('--notes', default='')
    ap.add_argument('--provider', default='gemini')
    ap.add_argument('--model', default='')
    ap.add_argument('--attempts', type=int, default=3)
    ap.add_argument('--chrome', default=os.environ.get('BROWSER', ''))
    ap.add_argument('--skip-stills', action='store_true')
    ap.add_argument('--check-only', action='store_true', help='no LLM: run every check (data, scenes, tsc, stills, motion) on the files already in --project/src')
    a = ap.parse_args()
    provider = a.provider if a.provider != 'auto' else 'gemini'
    model = a.model or DEFAULT_MODEL[provider]
    project, kit = Path(a.project).resolve(), Path(a.kit).resolve()
    narr = json.loads(read(a.narration))
    tsrc = kit / 'template' / 'src'

    if a.check_only:
        files = {'data.ts': read(project / 'src' / 'data.ts'), 'scenes.tsx': read(project / 'src' / 'scenes.tsx')}
        have = declared_objects(read(project / 'src' / 'objects.ts'))
        missing = sorted({x or y or z for x, y, z in OBJ_USE_RE.findall(code_only(files['scenes.tsx']))} - set(have))
        errs = (check_data(files['data.ts'], narr) + check_scenes(files['scenes.tsx'], narr)
                + [f'scenes.tsx: <Obj name="{n}"> is not in src/objects.ts ({", ".join(have) or "empty"})' for n in missing]) or tsc(project)
        if not errs and not a.skip_stills:
            scenes = [(float(s), float(e), c) for s, e, c in SCENE_RE.findall(block(files['scenes.tsx'], 'SCENES'))]
            errs = stills(project, narr, scenes, a.chrome)
        print('\n'.join(f'  {e}' for e in errs) if errs else 'OK: all checks pass')
        sys.exit(1 if errs else 0)

    system = read(HERE.parent / 'prompt' / 'CONTRACT_STICKMAN.md')
    for f, label in (('theme.ts', 'theme.ts (colours C, FPS, T, clamp, SPRING/BOUNCY/SOFT)'),
                     ('figures.tsx', 'figures.tsx (Stick, Walker, Crowd: the stick-figure rig, poses and faces)'),
                     ('props.tsx', 'props.tsx (text, cards, counters, icons, objects, CTA widgets)'),
                     ('kit.tsx', 'kit.tsx (useT, sp, ramp, shake, mouthOpen, backgrounds, GROUND, Desk, Board)'),
                     ('chrome.tsx', 'chrome.tsx (Stage + Overlay: read-only, shows where tag/captions are drawn)')):
        system += f'\n\n## {label}\n```tsx\n' + read(tsrc / f) + '```\n'
    system += '\n\n## EXAMPLE data.ts (a 35 s fact about Venus; copy the SHAPE, write the new content)\n```ts\n' + read(tsrc / 'data.ts') + '```\n'
    system += '\n## EXAMPLE scenes.tsx (same video; copy the structure, motion and quality, adapt the scenes to the new fact)\n```tsx\n' + read(tsrc / 'scenes.tsx') + '```\n'
    system += '\n## EXAMPLE objects.json (the objects those scenes show with <Obj>)\n```json\n' + read(kit / 'template' / 'objects.json') + '```\n'

    pauses = pause_windows(narr)
    narr_txt = '\n'.join(f"{L['i']:3d}  {L['t0']:7.2f} - {L['t1']:7.2f}  {L['text']}" for L in narr['lines'])
    user = (f"TOPIC: {a.topic}\nDURATION (TOTAL) = {narr['duration']} s. The voice ends at {narr.get('audio_duration', narr['lines'][-1]['t1'])} s.\n"
            + (f"PAGE NAME: {a.page_name}\n" if a.page_name else '')
            + ''.join(f"PAUSE: {ps} - {pe} s (silence in the narration; start a new scene at {pe} s)\n" for ps, pe in pauses)
            + f"\nNARRATION (index, start s, end s, text):\n{narr_txt}\n\n"
            + (f"NOTES (the fact, what to draw):\n{a.notes}\n\n" if a.notes.strip() else '')
            + 'Write meta.json, data.ts, scenes.tsx and objects.json for this narration.')
    messages = [{'role': 'user', 'content': user}]
    total_in = total_out = 0
    files, drawn = {}, {}
    for attempt in range(1, a.attempts + 1):
        print(f'--- attempt {attempt}/{a.attempts} ({provider} {model})')
        # always start from the preferred model: a 503 fallback on one attempt should not downgrade the rest
        text, usage, used_provider, used_model = call_with_fallback(provider, model, system, messages, 16000)
        total_in += usage.get('prompt_tokens') or 0; total_out += usage.get('completion_tokens') or 0
        print(f'    tokens in {usage.get("prompt_tokens")} out {usage.get("completion_tokens")}')
        new = parse_files(text)
        files = {**files, **new}
        if 'scenes.tsx' in files:
            # words on the ground line are lifted at once; on the last attempt a prop on top of another is put right
            # here as well, not sent back and not let through
            try:
                files['scenes.tsx'], notes = settle(files['scenes.tsx'], narr, everything=attempt == a.attempts)
            except Exception as e:  # the repair must never be what costs the reel
                notes = [f'not tried ({type(e).__name__}: {e})']
            if notes:
                print('    layout put right:\n' + '\n'.join(f'      {n}' for n in notes))
        errs = [f'missing block for {m}' for m in ('meta.json', 'data.ts', 'scenes.tsx', 'objects.json') if m not in files]
        if not new:
            errs = ['your reply contained no `=== FILE: name ===` blocks; reply with the four files only, no prose'] + errs
        meta = {}
        if not errs:
            try:
                meta = json.loads(files['meta.json'])
            except json.JSONDecodeError as e:
                errs.append(f'meta.json is not valid JSON: {e}')
        if not errs:
            errs = check_data(files['data.ts'], narr)
            if any('caption' in e.lower() for e in errs) and 'export const CAPS' in files['data.ts']:
                # weak models rarely get the caption typography right; captions are mechanical, so rebuild them from the narration
                files['data.ts'] = replace_caps(files['data.ts'], auto_caps(narr))
                print(f'    captions rebuilt from narration ({len(errs)} caption problems fixed automatically)')
                errs = check_data(files['data.ts'], narr)
        objs = []
        if not errs:
            objs, errs = check_objects(files['objects.json'], files['scenes.tsx'])
            errs = (check_scenes(files['scenes.tsx'], narr) + errs
                + english_only(files['data.ts'], narr, 'data.ts') + english_only(files['scenes.tsx'], narr, 'scenes.tsx'))
        if not errs:
            tin, tout = draw_objects(objs, a.topic, provider, model, drawn)
            total_in += tin; total_out += tout
            (project / 'src' / 'objects.ts').write_text(objects_ts(objs, drawn), encoding='utf-8')
            (project / 'src' / 'data.ts').write_text(files['data.ts'], encoding='utf-8')
            (project / 'src' / 'scenes.tsx').write_text(files['scenes.tsx'], encoding='utf-8')
            (project / 'src' / 'brand.ts').write_text(f'export const PAGE_NAME: string = {json.dumps(a.page_name, ensure_ascii=False)};\n', encoding='utf-8')
            errs = tsc(project)
            if not errs and not a.skip_stills:
                scenes = [(float(s), float(e), c) for s, e, c in SCENE_RE.findall(block(files['scenes.tsx'], 'SCENES'))]
                errs = stills(project, narr, scenes, a.chrome)
        if not errs:
            out = kit / 'facts' / a.slug
            out.mkdir(parents=True, exist_ok=True)
            for f in ('data.ts', 'scenes.tsx', 'brand.ts', 'objects.ts'):
                shutil.copy2(project / 'src' / f, out / f)
            (out / 'objects.json').write_text(json.dumps(objs, indent=1, ensure_ascii=False), encoding='utf-8')
            shutil.copy2(a.narration, out / 'narration.json')
            meta = {**meta, 'topic': a.topic, 'page_name': a.page_name, 'voice': narr.get('voice'), 'duration': narr['duration'],
                    'provider': used_provider, 'model': used_model, 'attempts': attempt, 'input_tokens': total_in, 'output_tokens': total_out,
                    'objects': [o['name'] for o in objs]}
            (out / 'meta.json').write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding='utf-8')
            (project / 'meta.json').write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding='utf-8')
            print(f'OK: facts/{a.slug} passes checks, tsc, stills and motion. tokens total in {total_in} out {total_out}')
            return
        print('    problems:\n' + '\n'.join(f'      {e[:400]}' for e in errs))
        messages += [{'role': 'assistant', 'content': text},
                     {'role': 'user', 'content': 'The checks reported these problems. Return ALL FOUR files again (meta.json, data.ts, scenes.tsx, objects.json), each complete inside its own `=== FILE: name ===` block, no prose:\n\n' + '\n'.join(errs)}]
    sys.exit(f'gave up after {a.attempts} attempts')


if __name__ == '__main__':
    main()
