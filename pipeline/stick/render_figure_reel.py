#!/usr/bin/env python3
"""Render a stick-figure fact (written by generate_figure_reel.py) to a 1080x1920 mp4 with its sound.

usage: render_figure_reel.py --fact <kit>/facts/<slug> --voice work/voice.mp3 --reel work/reel --kit .github/skills/stick-figure \
           --out out/reel.mp4 [--workers N] [--chrome PATH]

  1. <reel>/web   the engine's page with this fact's shots, objects and caption words
  2. mix.wav      voice + underscore + sound effects (engine/tools/audio.py, from the fact's cues.json)
  3. seg/         the shots, rendered by N headless Chrome workers side by side (engine/tools/render.js segments)
  4. --out        the shots joined, with the sound

finalize_reel.py makes the upload file from it (smaller h264, loudness, the size and length checks).
"""
import argparse, json, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import generate_figure_reel as F  # noqa: E402


def sh(cmd, **kw):
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fact', required=True)
    ap.add_argument('--voice', required=True)
    ap.add_argument('--reel', required=True)
    ap.add_argument('--kit', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--workers', type=int, default=os.cpu_count() or 2)
    ap.add_argument('--chrome', default=os.environ.get('CHROME', ''))
    a = ap.parse_args()
    kit, reel, fact, out = Path(a.kit).resolve(), Path(a.reel).resolve(), Path(a.fact).resolve(), Path(a.out).resolve()
    reel.mkdir(parents=True, exist_ok=True); out.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    shots_src, objects_text, objects_src, narr = F.load_fact(fact)
    objs, _ = F.check_objects(objects_text)
    F.build_web(kit, reel, shots_src, objects_src or F.placeholder_objects(objs), narr)
    env = {**os.environ, **F.node_env(kit, a.chrome)}
    tool = kit / 'engine' / 'tools'

    cues_file = fact / 'cues.json'
    if not cues_file.is_file():      # a fact written by hand: read its shots and sound cues from the page
        rep, err = F.run_check(kit, reel, a.chrome)
        if err:
            sys.exit(err)
        sfx, _ = F.clean_sfx(rep.get('sfx'), float(narr['duration']))
        cues_file = reel / 'cues.json'
        cues_file.write_text(json.dumps({'total': float(narr['duration']), 'shots': rep['shots'], 'sfx': sfx, 'answer': None}), encoding='utf-8')
    cues = json.loads(cues_file.read_text(encoding='utf-8'))
    n = len(cues['shots'])
    sh([sys.executable, tool / 'audio.py', '--voice', Path(a.voice).resolve(), '--cues', cues_file, '--out', reel / 'mix.wav'])
    t1 = time.time()

    seg = reel / 'seg'
    for f in seg.glob('*') if seg.is_dir() else []:
        f.unlink()
    seg.mkdir(exist_ok=True)
    workers = max(1, min(a.workers, n))
    procs = []
    for w in range(workers):
        ids = ','.join(str(i) for i in range(w, n, workers))
        log = open(seg / f'log{w}.txt', 'w', encoding='utf-8')
        procs.append((subprocess.Popen(['node', str(tool / 'render.js'), 'segments', ids], cwd=reel, env=env, stdout=log, stderr=subprocess.STDOUT), log))
    for p, log in procs:
        p.wait(); log.close()
    logs = '\n'.join((seg / f'log{w}.txt').read_text(encoding='utf-8', errors='replace') for w in range(workers))
    done = sorted(seg.glob('shot_??.mp4'))
    if len(done) != n:
        sys.exit(f'{n - len(done)} of {n} shots were not rendered:\n' + logs[-3000:])
    if 'draw errors' in logs:
        print('::warning title=Stickman render::a shot threw while it was rendered; those frames show what it had drawn until then\n' + logs[-600:])
    (seg / 'list.txt').write_text(''.join(f"file '{f.as_posix()}'\n" for f in done), encoding='utf-8')
    sh(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', seg / 'list.txt', '-c', 'copy', reel / 'silent.mp4'])
    sh(['ffmpeg', '-v', 'error', '-y', '-i', reel / 'silent.mp4', '-i', reel / 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
        '-ar', '48000', '-shortest', '-movflags', '+faststart', out])
    print(f'{out}: {n} shots, {workers} workers; sound {t1 - t0:.0f} s, picture {time.time() - t1:.0f} s')


if __name__ == '__main__':
    main()
