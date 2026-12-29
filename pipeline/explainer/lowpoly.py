#!/usr/bin/env python3
"""lowpoly.py: the fact reel played as a low-poly 3D scene (the look of a PlayStation 1 game).

The engine is .github/skills/low-poly/engine/web: a three.js page that builds every scene of a reel from a kit of
places, people, creatures and props and draws any moment of it on request (window.frame(t)). Nothing in it is written
per video. What changes from one video to the next is one JSON object, the stage plan, which Meta AI fills in from the
fixed lists of pipeline/prompt/CONTRACT_LOWPOLY.md; lowpoly_plan.normalise() makes whatever comes back playable.

    write_plan()  ask for the plan (up to three times, told what was wrong) and keep the best one
    make_reel()   plan + script + voice timing -> the reel the stage plays, with the spoken words as captions
    build_web()   a copy of the engine with that reel in it
    inspect()     load it in Chromium once: look at a few moments of every scene (script errors, an empty picture) and
                  take the poster's picture, a moment of the hook scene without words; poster() puts the title on it
    render()      every frame, by one Chromium per two cores, to final.mp4 with the voice

    python pipeline/explainer/lowpoly.py --example --out work/lowpoly          the kit's own example, without sound
    python pipeline/explainer/lowpoly.py --plan plan.json --script phase1_script.json --timing timing.json --out DIR [--voice DIR/audio/voice.wav]

WebGL runs without a graphics card (SwiftShader). 24 frames a second. CHROME = a Chrome to use instead of
Playwright's Chromium. Needs: ffmpeg, pip install playwright Pillow, playwright install chromium.
"""
import argparse, base64, functools, http.server, io, json, math, os, shutil, statistics, subprocess, sys, threading, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'pipeline'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import speech  # noqa: E402
import lowpoly_plan  # noqa: E402

ENGINE = REPO / '.github' / 'skills' / 'low-poly' / 'engine'
EXAMPLE = REPO / '.github' / 'skills' / 'low-poly' / 'example'
CONTRACT = REPO / 'pipeline' / 'prompt' / 'CONTRACT_LOWPOLY.md'
GL = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-webgl']
RENDER_LIMIT = 900   # seconds for all the frames, far more than they take; a run that is stuck is made flat instead
FPS = 24             # a fifth fewer frames than 30, and nearer to the games the look is from (Instagram wants 23 or more)
CRF = 23


# ----------------------------------------------------------------------------- plan -> reel

def plan_prompt(script, topic, note=''):
    """(system, user) for the stage director. `note` is what a lane adds to the contract for this video (brainrot.stage_note)."""
    lines = []
    for s in script['scenes']:
        lines.append(f'{s["id"]} ({s.get("part", "content")}): "{s["narration"]}"')
        if s.get('visual_intent'):
            lines.append(f'    the script writer pictured: {s["visual_intent"]}')
    ids = ', '.join(s['id'] for s in script['scenes'])
    user = (f'Topic: {topic}\nTitle: {script.get("title", topic)}\n\nThe script, scene by scene (what the narrator says):\n' + '\n'.join(lines)
            + (f'\n\n{note}' if note else '')
            + f'\n\nWrite the stage plan for these {len(script["scenes"])} scenes ({ids}). Return only the JSON object.')
    return CONTRACT.read_text(encoding='utf-8'), user


def spoken(script, timing):
    """Every word of the video with its time, scene by scene; a scene the voice gave no word times for is spread."""
    out = []
    for sc, tm in zip(script['scenes'], timing['scenes']):
        words = tm.get('words')
        if not words:
            words = [{**w, 's': w['s'] + tm['voice_start'], 'e': w['e'] + tm['voice_start']} for w in speech.spread(sc['narration'], tm['voice_dur'], lead=0.0)]
            tm = {**tm, 'words': words}
        out.append(tm)
    return out


def captions_of(scenes):
    """The captions of a reel: the spoken words in phrases of up to 18 letters (what fits at the large size). Where the
    voice marks the end of a line (a word with "br": the lines of a rhyme, brainrot.make_voice) no phrase runs over it."""
    chunks = [[]]
    for w in (w for s in scenes for w in s['words']):
        chunks[-1].append(w)
        if w.get('br'):
            chunks.append([])
    out = [p for c in chunks if c for p in speech.phrases(c, max_chars=18)]
    if len([c for c in chunks if c]) > 1:
        for p, nxt in zip(out, out[1:]):                   # as speech.phrases does within a chunk: on screen until the next one, or a moment
            last = p['words'][-1]['e']
            p['e'] = nxt['s'] if nxt['s'] - last <= 0.6 else last + 0.25
    return out


def make_reel(plan, script, timing):
    timing = {**timing, 'scenes': spoken(script, timing)}
    reel, notes = lowpoly_plan.normalise(plan, script, timing)
    reel['captions'] = captions_of(timing['scenes'])
    return reel, notes


def write_plan(script, timing, topic, ask, tries=2, note=''):
    """(plan, reel, notes). ask(system, user) -> the writer's JSON object. A plan that lost too much is sent back once
    with what was wrong (one prompt more is cheaper than the ten of a flat video); the plan that lost least is played,
    unless even that one is not worth it (RuntimeError)."""
    system, user = plan_prompt(script, topic, note)
    best, err = None, None
    for k in range(tries):
        u = user if not err else user + f'\n\nYour previous plan was rejected: {err}. Return the corrected JSON object only.'
        try:
            plan = ask(system, u)
            reel, notes = make_reel(plan, script, timing)
            err = lowpoly_plan.problems(plan, script, notes)
            bad = sum(1 for level, _ in notes if level == 'bad')
            if isinstance(plan, dict) and plan.get('cast') and plan.get('scenes') and (best is None or bad < best[3]):
                best = (plan, reel, notes, bad)
            if not err:
                break
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            err = f'{type(e).__name__}: {e}'
        print(f'    stage plan: try {k + 1} sent back ({err})', file=sys.stderr, flush=True)
    if best is None or best[3] > 2 * len(script['scenes']):
        raise RuntimeError(f'no stage plan worth playing ({err})')
    return best[0], best[1], best[2]


# ----------------------------------------------------------------------------- the stage in a browser

class Quiet(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript', '.woff2': 'font/woff2'}

    def log_message(self, *a):
        pass


def build_web(reel, folder):
    folder = Path(folder)
    shutil.rmtree(folder, ignore_errors=True)
    shutil.copytree(ENGINE / 'web', folder)
    (folder / 'reel.js').write_text('window.REEL = ' + json.dumps(reel, ensure_ascii=False) + ';\n', encoding='utf-8')
    return folder


def open_stage(pw, web):
    """(browser, page, server) with the stage loaded; RuntimeError with the page's own words when it did not start."""
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(web)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    exe = os.environ.get('CHROME')
    browser = pw.chromium.launch(args=GL, **({'executable_path': exe} if exe else {}))
    said = []
    try:
        page = browser.new_page(viewport={'width': 640, 'height': 1000})
        page.on('pageerror', lambda e: said.append(str(e)))
        page.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html')
        try:
            page.wait_for_function('window.READY !== undefined', timeout=45000)
            page.evaluate('window.READY')
        except Exception as e:
            said.append(str(e).splitlines()[0])
        said = page.evaluate('window.ERRORS || []') + said
        if said or not page.evaluate('typeof window.frame === "function"'):
            raise RuntimeError('the stage did not start: ' + '; '.join(dict.fromkeys(said or ['no frame()']))[:600])
    except Exception:
        browser.close(); srv.shutdown()
        raise
    return browser, page, srv


def inspect(web, reel):
    """(faults, picture): the stage is loaded once. faults: what is wrong with the picture, [] when every scene shows
    something (a few moments of each are drawn and looked at). picture: the PNG the poster is made of, a moment of the
    video without its words and with the cast standing low in the frame: late in the hook scene, or in one of the next
    two where someone is larger in the picture."""
    from playwright.sync_api import sync_playwright
    faults, picture = [], None
    with sync_playwright() as pw:
        browser, page, srv = open_stage(pw, web)
        try:
            for s in reel['scenes']:
                dur = s['end'] - s['start']
                looks = [page.evaluate('t => window.probe(t)', s['start'] + dur * k) for k in (0.12, 0.38, 0.62, 0.88)]
                if all(statistics.pstdev(p['grey']) < 5 for p in looks):
                    faults.append(f'{s["id"]}: a flat picture')
                if not any(b[2] > 0.03 and b[0] < 0.97 and b[3] > 0.03 and b[1] < 0.97 for p in looks for b in p['actors'].values()):
                    faults.append(f'{s["id"]}: nobody in the picture')
            first = reel['scenes'][0]
            times = [first['start'] + (first['end'] - first['start']) * 0.72, first['end'] - 0.5]
            times += [s['start'] + (s['end'] - s['start']) * 0.6 for s in reel['scenes'][1:3]]

            def score(t):
                boxes = [b for b in page.evaluate('t => window.probe(t)', t)['actors'].values() if b[0] > -0.05 and b[2] < 1.05 and b[3] > 0.1 and b[1] < 0.95]
                return min(max([(b[2] - b[0]) * (b[3] - b[1]) for b in boxes] or [0]), 0.3) + 0.05 * min(len(boxes), 2)   # someone large, better two
            if not faults:
                data = page.evaluate('t => window.frame(t, false, true)', max(times, key=score))
                picture = base64.b64decode(data.split(',', 1)[1])
            errs = page.evaluate('window.ERRORS || []')
            if errs:
                faults.append('script errors: ' + '; '.join(dict.fromkeys(errs))[:400])
        finally:
            browser.close(); srv.shutdown()
    return faults, picture


def poster(picture, title, out):
    """thumb.jpg: the title over the picture inspect() took, enlarged with hard pixels like the video."""
    from PIL import Image
    import thumbnail
    art = Image.open(io.BytesIO(picture)).convert('RGB')
    art = art.resize((art.width * 3, art.height * 3), Image.NEAREST)
    return thumbnail.folk_poster(art, title, out, band=(thumbnail.SAFE_TOP, 0.40), by='fact')


# ----------------------------------------------------------------------------- render

def render_frames(web, a, b, fps, seg, crf=CRF):
    """Frames a..b-1 of the reel to one piece of video (no sound). The page hands each frame over at 360 x 640; ffmpeg
    makes it 1080 x 1920 with hard pixels."""
    from playwright.sync_api import sync_playwright
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(fps), '-c:v', 'png', '-i', '-', '-vf', 'scale=1080:1920:flags=neighbor:out_color_matrix=bt709',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-maxrate', '2600k', '-bufsize', '5200k', '-pix_fmt', 'yuv420p',
                           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-r', str(fps), str(seg)], stdin=subprocess.PIPE)
    t0 = time.time()
    try:
        with sync_playwright() as pw:
            browser, page, srv = open_stage(pw, web)
            t1 = time.time()
            try:
                for f in range(a, b):
                    data = page.evaluate('t => window.frame(t)', f / fps)
                    ff.stdin.write(base64.b64decode(data.split(',', 1)[1]))
                errs = page.evaluate('window.ERRORS || []')
                if errs:
                    raise RuntimeError('script errors while drawing: ' + '; '.join(dict.fromkeys(errs))[:400])
            finally:
                browser.close(); srv.shutdown()
    finally:
        ff.stdin.close()
        code = ff.wait()
    if code:
        raise RuntimeError('ffmpeg frame encode failed')
    print(f'    frames {a} to {b}: stage up in {t1 - t0:.0f}s, drawn in {time.time() - t1:.0f}s', flush=True)


def render(web, total, voice, final, fps=FPS, workers=None):
    """Every frame of the reel, by `workers` browsers side by side, joined and put under the voice (None = no sound)."""
    web, final = Path(web), Path(final)
    frames = int(math.ceil(total * fps))
    # a browser that draws in software and its encoder keep about two cores busy: more browsers than that only wait for
    # each other (measured: 4 browsers on 12 threads were no faster than 1)
    workers = max(1, min(workers or (os.cpu_count() or 2) // 2, 4, frames // 90 or 1))
    cuts = [round(frames * k / workers) for k in range(workers + 1)]
    t0, parts = time.time(), []
    listing, silent = web.parent / 'segments.txt', web.parent / 'lowpoly-frames.mp4'
    try:
        for k in range(workers):
            seg = web.parent / f'seg{k:02d}.mp4'
            parts.append((seg, subprocess.Popen([sys.executable, '-B', str(Path(__file__).resolve()), '--frames', str(web), '--range', str(cuts[k]), str(cuts[k + 1]),
                                                 '--fps', str(fps), '--seg', str(seg)])))
        failed = []
        for seg, p in parts:
            try:
                if p.wait(timeout=max(1.0, t0 + RENDER_LIMIT - time.time())):
                    failed.append(seg.name)
            except subprocess.TimeoutExpired:
                failed.append(f'{seg.name} not done after {RENDER_LIMIT // 60} min')
        if failed:
            raise RuntimeError(f'frames were not drawn ({", ".join(failed)})')
        listing.write_text(''.join(f"file '{seg.resolve().as_posix()}'\n" for seg, _ in parts), encoding='utf-8')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(listing), '-c', 'copy', str(silent)], check=True)
        if voice:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(voice), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest',
                            '-movflags', '+faststart', str(final)], check=True)
        else:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-c', 'copy', '-movflags', '+faststart', str(final)], check=True)
    finally:
        for _, p in parts:
            if p.poll() is None:
                p.kill()
        for p in [listing, silent] + [seg for seg, _ in parts]:
            p.unlink(missing_ok=True)
    print(f'  low-poly: {frames} frames by {workers} browser(s) in {time.time() - t0:.0f}s', flush=True)
    return final


def stage(plan_or_reel, script, timing, title, out, fps=FPS, voice=None, draw=True, workers=None):
    """A reel (or a plan still to be made into one) to out/final.mp4 and out/thumb.jpg. RuntimeError when the picture
    is not fit to go out; the caller then makes the video another way."""
    out = Path(out)
    reel = plan_or_reel if 'duration' in plan_or_reel else make_reel(plan_or_reel, script, timing)[0]
    (out / 'stage.json').write_text(json.dumps(reel, indent=1, ensure_ascii=False), encoding='utf-8')
    web = build_web(reel, out / 'web')
    try:
        faults, picture = inspect(web, reel)
        if faults:
            raise RuntimeError('the low-poly picture is not right: ' + '; '.join(faults))
        try:
            poster(picture, title, out / 'thumb.jpg')
        except Exception as e:   # a thumbnail never stops a video; the Thumbnail step of the workflow makes one from a frame
            print(f'::warning::low-poly poster failed ({type(e).__name__}: {e})', flush=True)
        if draw:
            render(web, reel['duration'], voice, out / 'final.mp4', fps, workers)
    finally:
        shutil.rmtree(web, ignore_errors=True)
    return reel


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--example', action='store_true', help="the kit's own example (plan, script and word times of a finished video)")
    ap.add_argument('--plan'); ap.add_argument('--script'); ap.add_argument('--timing'); ap.add_argument('--voice', default='')
    ap.add_argument('--out', default='lowpoly-out'); ap.add_argument('--fps', type=int, default=FPS); ap.add_argument('--workers', type=int, default=0)
    ap.add_argument('--no-render', action='store_true', help='plan, check and poster only')
    ap.add_argument('--frames', help=argparse.SUPPRESS); ap.add_argument('--range', nargs=2, type=int, help=argparse.SUPPRESS); ap.add_argument('--seg', help=argparse.SUPPRESS)
    ap.add_argument('--crf', type=int, default=CRF, help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.frames:
        return render_frames(Path(a.frames), a.range[0], a.range[1], a.fps, a.seg, crf=a.crf)
    src = {k: (EXAMPLE / f'{k}.json' if a.example else Path(getattr(a, k) or '')) for k in ('plan', 'script', 'timing')}
    missing = [k for k, p in src.items() if not p.is_file()]
    if missing:
        ap.error('need --example, or --plan, --script and --timing (missing: ' + ', '.join(missing) + ')')
    plan, script, timing = (json.loads(src[k].read_text(encoding='utf-8')) for k in ('plan', 'script', 'timing'))
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    reel, notes = make_reel(plan, script, timing)
    for level, text in notes:
        print(f'  plan {level}: {text}')
    err = lowpoly_plan.problems(plan, script, notes)
    if err:
        print(f'  a writer would be asked again: {err}')
    stage(reel, script, timing, script.get('title', 'Low-poly'), out, a.fps, a.voice or None, not a.no_render, a.workers or None)
    print(f'{out / "final.mp4" if not a.no_render else out / "stage.json"}')


if __name__ == '__main__':
    main()
