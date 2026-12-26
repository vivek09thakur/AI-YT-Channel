#!/usr/bin/env python3
"""make_thumb.py --project work/reel --fact <kit>/facts/<slug> --out final/thumb.jpg [--script work/script.txt --video final/reel.mp4 --chrome PATH --provider auto --title "..." --seed N]

The poster of a stickman fact reel: the Thumbnail stage of the stickman workflow.

Until 26 Dec 2026 the thumbnail was the frame at 30 % of the reel. The answer is spoken about a quarter of the way
in, so that frame was the answer scene: the cover told the fact before anyone had tapped. This renders the kit's
Thumb composition (template/src/Thumb.tsx) as one still instead:

  the title   the reel's question, whole: "Which Food Never Goes Bad?", not "Never Goes Bad?" (the first cover, on
              26 Dec 2026, read like that and did not say what was being asked). The reel's own title is that question
              and goes on the cover as it is when it is one (starts with a question word, ends with "?", 3 to 8 words,
              at most 44 characters); a longer one is said shorter by an LLM under the same rules
              (thumbnail.catchy_title). Never a word that gives the answer away: the words of the answer line that
              the two intro questions do not say, and the words of the reel's `fact` that its question does not say.
  the object  one of the reel's own drawn objects next to the host: the first one an intro scene shows, else the first
              one of the reel whose name and description do not use those words; none left, a big question mark.
  the scene   the reel's own background: that of the scene which shows the object (a night sky, a sky with clouds, a
              stage, a room, with its colours and its ground), else that of the first scene. The first covers all
              stood on one spotlight and only changed colour; now they differ the way the reels do.
  the host    its pose changes from reel to reel (the run number).

Never leaves the reel without a thumbnail: when the still cannot be rendered, the title poster is made from the frame
finalize_reel.py wrote (thumbnail.ensure). Exit 1 only when there is neither.
"""
import argparse, json, os, re, subprocess, sys, time, zlib
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import thumbnail as TH   # noqa: E402

TITLE_BOX = (476, 272)   # the title's band in Thumb.tsx (TITLE.w, TITLE.h), for the line breaks
# the kit's backgrounds (kit.tsx) and what of each the cover takes over: its colours and its switches
BACKDROPS = {'Flat': (('color',), ('dots',)), 'Spot': (('color', 'spot'), ()), 'Sky': (('sky', 'ground'), ('clouds', 'sun')),
             'Space': (('color',), ()), 'Room': (('wall', 'floor'), ('window',)), 'Stage3': (('color',), ())}
HEX = r'#[0-9a-fA-F]{3,8}'
FRAME = 12               # of the 30 frames of the Thumb composition: past the Stage's fade-in on a cut
NPX = 'npx.cmd' if os.name == 'nt' else 'npx'


def kit_tools():
    """generate_stick_reel, which knows how a reel's scenes and narration are read; None when it cannot be imported
    (its LLM client needs `requests`): the poster is then made without an object and without the answer's words."""
    try:
        sys.path.insert(0, str(HERE))
        import generate_stick_reel as G
        return G
    except Exception as e:
        print(f'thumbnail: the scene reader is not available here ({type(e).__name__}: {e})', flush=True)
        return None


def paragraphs(narr):
    out = []
    for L in narr.get('lines', []):
        if L.get('para', True) or not out:
            out.append([L])
        else:
            out[-1].append(L)
    return out


def answer_words(G, narr):
    """Stems of the words that give the answer away: what the answer line says that the intro questions do not, without
    the small words. "Do you know which country has more time zones than any other?" / "France has twelve time zones!"
    gives france and twelve. Empty when the narration is not in the picker's shape (questions, then the answer)."""
    at = G.answer_start(narr)
    if at is None:
        return set()
    asked, told = [], []
    for para in paragraphs(narr):
        if para[0]['t0'] < at - 0.01:
            asked += [w for L in para for w in G.words(L['text'])]
        elif abs(para[0]['t0'] - at) <= 0.01:
            told += [w for L in para for w in G.words(L['text'])]
    known = {TH._stem(w) for w in asked}
    return {TH._stem(w) for w in told if w not in G.STOP and len(w) > 2} - known - {''}


def fact_words(G, meta):
    """Stems of the words the reel's `fact` says and its question does not (meta.json: fact against title, question and
    topic). The cover carries that question, so these are what answers it, whatever the narration's intro let slip:
    a reel titled "Which animal sleeps standing up?" that says "horses" in its first line still keeps the horse off
    its cover."""
    asked = {TH._stem(w) for k in ('title', 'question', 'topic') for w in G.words(str(meta.get(k) or ''))}
    return {TH._stem(w) for w in G.words(str(meta.get('fact') or '')) if w not in G.STOP and len(w) > 2} - asked - {''}


def tells(text, avoid):
    return bool({TH._stem(w) for w in re.split(r'[^A-Za-z0-9]+', str(text)) if w} & set(avoid))


def poster_object(G, scenes_src, narr, declared, drawn, avoid):
    """Name of the drawn object that goes on the poster, '' for none. declared = the rows of objects.json (name, draw),
    drawn = the names objects.ts really has. Objects of the intro scenes come first, then the rest in scene order; one
    whose name or description uses a word of the answer is passed over."""
    clean = G.code_only(scenes_src)
    at = G.answer_start(narr)
    intro, later = [], []
    for s, _e, c in G.SCENE_RE.findall(G.block(clean, 'SCENES')):
        comp = G.scene_body(clean, c)
        if not comp:
            continue
        for m in G.OBJ_USE_RE.finditer(comp.group(1)):
            name = next(g for g in m.groups() if g)
            (intro if at is not None and float(s) < at - 0.05 else later).append(name)
    said = {str(o.get('name')): str(o.get('draw', '')) for o in declared if isinstance(o, dict)}
    for name in intro + later:
        if name in drawn and not tells(name + ' ' + said.get(name, ''), avoid):
            return name
    return ''


def own_question(meta, avoid):
    """(the reel's own question for the cover, whether it can go on as it is). meta.json carries it as `title`, and
    with a lead-in ("Did you know ...") as `question` and `topic`. The first of them that is a whole question within
    the cover's limits and tells nothing of the answer is taken as it is; otherwise the first that tells nothing, for
    an LLM to say shorter."""
    asked = [TH.plain_question(meta.get(k) or '') for k in ('title', 'question', 'topic')]
    asked = [q for q in dict.fromkeys(asked) if q and not tells(q, avoid)]
    for q in asked:
        if not TH.title_problems(q, avoid, 'fact'):
            return q, True
    return (asked[0] if asked else 'Did You Know?'), False


def colour_of(attrs, name):
    """A colour prop the way the cover takes it: a key of the kit's palette (color={C.navy} -> 'navy') or a hex colour.
    None when the prop is not there or is worked out while the reel runs."""
    m = re.search(r'(?<![\w.])' + name + r'=(?:\{\s*C\.(\w+)\s*\}|\{\s*[\'"](' + HEX + r')[\'"]\s*\}|[\'"](' + HEX + r')[\'"])', attrs)
    return next((g for g in m.groups() if g), None) if m else None


def switch_of(attrs, name):
    """A switch such as `sun`, `sun={true}` or `clouds={false}`: True / False, None when it is not written that way."""
    m = re.search(r'(?<![\w.=])' + name + r'(?:=\{\s*(true|false)\s*\})?(?=\s|/|$)', attrs)
    return None if not m else m.group(1) != 'false'


def backdrop(G, scenes_src, obj=''):
    """The background the cover stands on, as Thumb.tsx takes it: {kind, colors, flags, floor, ground}; None when no
    scene has a kit background. The scene that shows `obj` comes first, then the scenes in order."""
    clean = G.code_only(scenes_src)
    bodies = []
    for _s, _e, c in G.SCENE_RE.findall(G.block(clean, 'SCENES')):
        comp = G.scene_body(clean, c)
        if comp:
            bodies.append(comp.group(1))
    shows = [b for b in bodies if obj and any(obj in m.groups() for m in G.OBJ_USE_RE.finditer(b))]
    for body in shows + bodies:
        found = next(iter(G.tags(body, tuple(BACKDROPS))), None)
        if not found:
            continue
        _at, kind, attrs = found
        colours, switches = BACKDROPS[kind]
        scene = dict(kind=kind, colors={n: v for n in colours for v in [colour_of(attrs, n)] if v},
                     flags={n: v for n in switches for v in [switch_of(attrs, n)] if v is not None}, floor=False)
        ground = next(iter(G.tags(body, ('Ground',))), None)
        if ground:
            scene['floor'] = True
            tint = colour_of(ground[2], 'color')
            if tint:
                scene['ground'] = tint
        return scene
    return None


def title_lines(title, max_lines=3):
    """(lines, index of the word in red): the title in capitals, broken the way that lets it stand largest in the
    poster's title band. Measured with Poppins Bold, which runs about as wide as the kit's Baloo; Thumb.tsx measures
    the real thing and scales it to fit."""
    text = (TH.clean_title(title) or 'Did You Know?').upper()
    # a line is a sticker: its padding and border take 76 px of the width at the size the text is 100 px, and the
    # stickers stand 1.25 lines apart
    lines, _ = TH.layout_title(text, TH.font_path(TH.FACTS_FONT), TITLE_BOX[0] - 76, TITLE_BOX[1], max_lines if len(text) <= 30 else max_lines + 1,
                               leading=1.25)
    return lines, TH.key_word(text.split())


def render(project, props, png, chrome='', timeout=300):
    """One still of the Thumb composition with these props; raises when Remotion does not write it."""
    project = Path(project).resolve()
    pfile = project / 'thumb-props.json'
    pfile.write_text(json.dumps(dict(props, still=True)), encoding='utf-8')
    cmd = [NPX, 'remotion', 'still', 'src/index.ts', 'Thumb', str(png), '--frame', str(FRAME), f'--props={pfile}', '--gl', 'swangle', '--log', 'warn']
    if chrome:
        cmd += ['--browser-executable', chrome]
    r = subprocess.run(cmd, cwd=project, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout)
    if r.returncode or not Path(png).is_file():
        raise RuntimeError(f'remotion still failed ({r.returncode}): ' + ' '.join(((r.stdout or '') + (r.stderr or '')).split())[-400:])
    return png


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--project', required=True, help='the prepared Remotion project (node_modules, public/fonts, this reel\'s src files)')
    ap.add_argument('--fact', required=True, help='the fact dir with meta.json, narration.json and objects.json')
    ap.add_argument('--out', required=True)
    ap.add_argument('--title', default='', help='the words on the poster; left out, an LLM writes them')
    ap.add_argument('--script', default='', help='the narration, for the LLM')
    ap.add_argument('--video', default='', help='where a frame comes from when the still cannot be rendered and no thumb.jpg is there')
    ap.add_argument('--chrome', default=''); ap.add_argument('--provider', default='auto'); ap.add_argument('--model', default='')
    ap.add_argument('--seed', type=int, default=None, help='picks colours and pose; default the run number, else from the slug')
    a = ap.parse_args()
    t0 = time.time()
    project, fact = Path(a.project), Path(a.fact)

    def load(name, default):
        try:
            return json.loads((fact / name).read_text(encoding='utf-8'))
        except (OSError, ValueError):
            return default
    meta, narr, declared = load('meta.json', {}), load('narration.json', {}), load('objects.json', [])
    G = kit_tools()
    avoid = (answer_words(G, narr) if narr.get('lines') else set()) | fact_words(G, meta) if G else set()
    plain, fits = own_question(meta, avoid)
    if a.title:
        title, by = TH.clean_title(a.title), 'given'
    elif fits:
        title, by = plain, "the reel's own question"
        print(f'thumbnail title: "{title}", the reel\'s own question', flush=True)
    else:
        # too long for a cover, or not a question: an LLM says it shorter. When none answers it goes on as it is.
        script = Path(a.script).read_text(encoding='utf-8', errors='replace') if a.script and Path(a.script).is_file() \
            else ' '.join(str(L.get('text', '')) for L in narr.get('lines', []))
        title, by = TH.catchy_title(plain, script, 'fact', avoid=avoid, provider=a.provider, model=a.model)
    try:
        obj, scene = '', None
        if G:
            try:
                scenes = (project / 'src' / 'scenes.tsx').read_text(encoding='utf-8')
                drawn = set(G.declared_objects((project / 'src' / 'objects.ts').read_text(encoding='utf-8')))
                obj = poster_object(G, scenes, narr, declared if isinstance(declared, list) else [], drawn, avoid)
            except Exception as e:   # no object is a poster with a question mark, not a failure
                print(f'thumbnail: no object for the poster ({type(e).__name__}: {e})', flush=True)
            try:
                scene = backdrop(G, (project / 'src' / 'scenes.tsx').read_text(encoding='utf-8'), obj)
            except Exception as e:   # no backdrop is the kit's spotlight, not a failure
                print(f'thumbnail: the reel\'s background could not be read ({type(e).__name__}: {e})', flush=True)
        seed = a.seed if a.seed is not None else int(os.environ.get('GITHUB_RUN_NUMBER') or zlib.crc32(fact.name.encode()))
        lines, mark = title_lines(title)
        png = render(project, dict(lines=lines, mark=mark, obj=obj, seed=seed, scene=scene), (project / 'out' / 'thumb.png').resolve(), a.chrome)
        img = Image.open(png).convert('RGB')
        if img.size != (1080, 1920):
            raise RuntimeError(f'the still is {img.size[0]}x{img.size[1]}, not 1080x1920')
        TH.save_poster(img, a.out, title, f'stickman, title by {by}')
        look = f'{scene["kind"]} {" ".join(scene["colors"].values())}'.strip() if scene else f'the kit\'s spotlight, look {seed % 6}'
        print(f'thumbnail: {" / ".join(lines)} | object {obj or "none (question mark)"} | backdrop {look} | '
              f'answer words kept off it: {", ".join(sorted(avoid)) or "none"} | {time.time() - t0:.0f}s', flush=True)
    except Exception as e:
        print(f'::warning title=Thumbnail::the poster could not be rendered ({type(e).__name__}: {str(e)[:300]}); '
              'a title poster is made from a frame of the reel instead', flush=True)
        try:
            # the frame finalize_reel.py wrote is the answer scene: blurred and darkened behind the title it tells nothing
            TH.ensure(a.out, title, a.video, by=f'title poster, title by {by}')
        except Exception as e2:
            sys.exit(f'no thumbnail: {type(e2).__name__}: {e2}')


if __name__ == '__main__':
    main()
