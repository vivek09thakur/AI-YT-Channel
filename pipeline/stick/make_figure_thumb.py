#!/usr/bin/env python3
"""make_figure_thumb.py --reel work/reel --kit .github/skills/stick-figure --fact <kit>/facts/<slug> --out final/thumb.jpg
       [--script work/script.txt --video final/reel.mp4 --chrome PATH --provider auto --title "..." --seed N]

The poster of a stick-figure fact reel: the Thumbnail stage for the stick-figure engine. Same cover as the classic
engine's (make_thumb.py), drawn by this engine (engine/web/poster.js):

  the title   the reel's own question, whole, when it fits a cover; otherwise an LLM says it shorter. Never a word that
              gives the answer away (make_thumb.answer_words / fact_words).
  the object  one of the reel's drawn objects: the first one an intro shot shows, else the first of the reel, that
              does not tell the answer; none left, a big question mark.
  the scene   the reel's own background: that of the shot which shows the object, else that of the first shot.
  the host    its pose changes from reel to reel (the run number).

What the shots show is not read from the code: the page is run (render.js check) and reports what it drew.
Never leaves the reel without a thumbnail: when the still cannot be rendered, the title poster is made from a frame of
the reel (thumbnail.ensure). Exit 1 only when there is neither.
"""
import argparse, json, os, subprocess, sys, time, zlib
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import thumbnail as TH          # noqa: E402
import make_thumb as MT         # noqa: E402
import generate_figure_reel as F   # noqa: E402


def shown(rep, answer):
    """(objects of the intro shots, objects of the later shots, name -> the background of the shot that shows it, the
    first shot's background), read from the engine's report."""
    intro, later, behind, first = [], [], {}, None
    starts = [s['start'] for s in rep.get('shots') or []]
    for sm in rep.get('samples') or []:
        bg = next(({'name': it['name'], 'o': it.get('o') or {}} for it in sm['items'] if it['kind'] == 'bg'), None)
        if first is None and bg and sm['i'] == 0:
            first = bg
        for it in sm['items']:
            if it['kind'] != 'obj' or it.get('w', 0) < F.OBJ_SEEN or not it.get('known', True):
                continue
            name = it['name']
            (intro if answer is not None and starts[sm['i']] < answer - 0.05 else later).append(name)
            if bg and name not in behind:
                behind[name] = bg
    return list(dict.fromkeys(intro)), list(dict.fromkeys(later)), behind, first


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--reel', required=True, help='the scratch folder whose web/ holds this reel (render_figure_reel.py built it)')
    ap.add_argument('--kit', required=True)
    ap.add_argument('--fact', required=True, help='the fact dir with meta.json, narration.json and objects.json')
    ap.add_argument('--out', required=True)
    ap.add_argument('--title', default='', help='the words on the poster; left out, the reel\'s own question or an LLM\'s shorter one')
    ap.add_argument('--script', default='')
    ap.add_argument('--video', default='', help='where a frame comes from when the still cannot be rendered')
    ap.add_argument('--chrome', default=os.environ.get('CHROME', '')); ap.add_argument('--provider', default='auto'); ap.add_argument('--model', default='')
    ap.add_argument('--seed', type=int, default=None)
    a = ap.parse_args()
    t0 = time.time()
    reel, kit, fact = Path(a.reel).resolve(), Path(a.kit).resolve(), Path(a.fact)

    def load(name, default):
        try:
            return json.loads((fact / name).read_text(encoding='utf-8'))
        except (OSError, ValueError):
            return default
    meta, narr, declared = load('meta.json', {}), load('narration.json', {}), load('objects.json', [])
    G = MT.kit_tools()
    avoid = (MT.answer_words(G, narr) if narr.get('lines') else set()) | MT.fact_words(G, meta) if G else set()
    plain, fits = MT.own_question(meta, avoid) if G else (TH.plain_question(meta.get('title') or '') or 'Did You Know?', False)
    if a.title:
        title, by = TH.clean_title(a.title), 'given'
    elif fits:
        title, by = plain, "the reel's own question"
        print(f'thumbnail title: "{title}", the reel\'s own question', flush=True)
    else:
        script = Path(a.script).read_text(encoding='utf-8', errors='replace') if a.script and Path(a.script).is_file() \
            else ' '.join(str(L.get('text', '')) for L in narr.get('lines', []))
        title, by = TH.catchy_title(plain, script, 'fact', avoid=avoid, provider=a.provider, model=a.model)
    try:
        obj, bg = '', None
        try:
            if not (reel / 'web' / 'index.html').is_file():
                shots_src, objects_text, objects_src, n2 = F.load_fact(fact)
                F.build_web(kit, reel, shots_src, objects_src or F.placeholder_objects(F.check_objects(objects_text)[0]), n2)
            rep, err = F.run_check(kit, reel, a.chrome)
            if err:
                raise RuntimeError(err)
            answer = G.answer_start(narr) if G and narr.get('lines') else None
            intro, later, behind, first = shown(rep, answer)
            said = {str(o.get('name')): str(o.get('draw', '')) for o in declared if isinstance(o, dict)}
            drawn = set(rep.get('objects') or []) - set(rep.get('undrawn') or [])
            marked = {str(o.get('name')) for o in declared if isinstance(o, dict) and o.get('answer')}   # the writer's own word that it tells the answer
            obj = next((n for n in intro + later if n in drawn and n not in marked and not MT.tells(n + ' ' + said.get(n, ''), avoid)), '')
            bg = behind.get(obj) or first
        except Exception as e:   # no object and no backdrop is a poster with a question mark on a card, not a failure
            print(f'thumbnail: what the reel shows could not be read ({type(e).__name__}: {str(e)[:200]})', flush=True)
        seed = a.seed if a.seed is not None else int(os.environ.get('GITHUB_RUN_NUMBER') or zlib.crc32(fact.name.encode()))
        lines, mark = MT.title_lines(title)
        props = reel / 'poster-props.json'
        props.write_text(json.dumps(dict(lines=lines, mark=mark, obj=obj, seed=seed, bg=bg)), encoding='utf-8')
        png = reel / 'poster.png'
        png.unlink(missing_ok=True)
        r = subprocess.run(['node', str(kit / 'engine' / 'tools' / 'render.js'), 'poster', str(props), str(png)], cwd=reel, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=180, env={**os.environ, **F.node_env(kit, a.chrome)})
        if r.returncode or not png.is_file():
            raise RuntimeError('the poster page failed: ' + ' '.join(((r.stdout or '') + (r.stderr or '')).split())[-300:])
        img = Image.open(png).convert('RGB')
        if img.size != (1080, 1920):
            raise RuntimeError(f'the still is {img.size[0]}x{img.size[1]}, not 1080x1920')
        TH.save_poster(img, a.out, title, f'stickman (stick-figure engine), title by {by}')
        print(f'thumbnail: {" / ".join(lines)} | object {obj or "none (question mark)"} | backdrop {bg["name"] if bg else "a card"} | '
              f'answer words kept off it: {", ".join(sorted(avoid)) or "none"} | {time.time() - t0:.0f}s', flush=True)
    except Exception as e:
        print(f'::warning title=Thumbnail::the poster could not be rendered ({type(e).__name__}: {str(e)[:300]}); '
              'a title poster is made from a frame of the reel instead', flush=True)
        try:
            TH.ensure(a.out, title, a.video, by=f'title poster, title by {by}')
        except Exception as e2:
            sys.exit(f'no thumbnail: {type(e2).__name__}: {e2}')


if __name__ == '__main__':
    main()
