#!/usr/bin/env python3
"""Render one 9:16 fact reel from a finished script with MoneyPrinterTurbo (pip package `mpt`): free Edge TTS voice,
stock b-roll from Pixabay (or Pexels) matched to the search terms, word-by-word subtitles, background music.

usage: render.py --script work/script.txt --terms work/terms.txt --out final/reel.mp4
                 [--home DIR] [--voice en-US-ChristopherNeural] [--source pixabay|pexels] [--clip-duration 4]
                 [--font BeVietnamPro-Bold.ttf] [--font-size 64] [--bgm-volume 0.2] [--timeout 2400]
       render.py --probe            # only checks the stock-footage key (precheck job)

env: PIXABAY_API_KEY (source pixabay), PEXELS_API_KEY (source pexels). The key goes into a config.toml under --home
(default $RUNNER_TEMP/mpt, else a temp dir), which is deleted again when this script ends. MPT_HOME is set for the
`mpt cli` subprocess so nothing is written under the user's home. The final video is copied to --out together with
subtitle.srt (same folder); exit 1 when mpt produced no video.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, uuid
from pathlib import Path

SEARCH = {
    'pixabay': ('https://pixabay.com/api/videos/', 'PIXABAY_API_KEY'),
    'pexels': ('https://api.pexels.com/videos/search', 'PEXELS_API_KEY'),
}


def probe(source):
    import requests
    url, var = SEARCH[source]
    key = os.environ.get(var, '').strip()
    if not key:
        sys.exit(f'::error::secret {var} is not set - the reel needs it for stock footage (see dashboard/content/docs/stock.md)')
    if source == 'pixabay':
        r = requests.get(url, params={'key': key, 'q': 'ocean waves', 'per_page': 3}, timeout=30)
    else:
        r = requests.get(url, params={'query': 'ocean waves', 'per_page': 3}, headers={'Authorization': key}, timeout=30)
    if r.status_code != 200:
        sys.exit(f'::error::{source} rejected the key: HTTP {r.status_code} {r.text[:200]}')
    hits = r.json().get('totalHits' if source == 'pixabay' else 'total_results', 0)
    print(f'{source}: key works, {hits} videos for a test search')


def write_config(home, source, keys):
    """config.toml = the package's config.example.toml with the [app] footage settings patched in."""
    from app import paths   # mpt's own path helper; importing it loads no config
    text = Path(paths.config_template()).read_text(encoding='utf-8')
    values = {'video_source': json.dumps(source), 'pixabay_api_keys': json.dumps(keys.get('pixabay', [])),
              'pexels_api_keys': json.dumps(keys.get('pexels', [])), 'subtitle_provider': '"edge"'}
    for k, v in values.items():
        text, n = re.subn(rf'^{k}\s*=.*$', f'{k} = {v}', text, count=1, flags=re.M)
        if not n:
            text = text.replace('[app]', f'[app]\n{k} = {v}', 1)
    import tomllib
    cfg = tomllib.loads(text)
    assert cfg['app']['video_source'] == source, 'config patch failed'
    home.mkdir(parents=True, exist_ok=True)
    (home / 'config.toml').write_text(text, encoding='utf-8')


def mpt_command():
    exe = shutil.which('mpt')
    return [exe] if exe else [sys.executable, '-c', 'import sys; from app.launcher import main; sys.exit(main())']


def ffprobe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration',
                          '-of', 'json', str(path)], capture_output=True, text=True).stdout
    d = json.loads(out or '{}')
    s = (d.get('streams') or [{}])[0]
    return float(d.get('format', {}).get('duration', 0) or 0), s.get('width'), s.get('height')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--probe', action='store_true', help='only check the stock-footage key, render nothing')
    ap.add_argument('--script')
    ap.add_argument('--terms')
    ap.add_argument('--out')
    ap.add_argument('--home', default=os.environ.get('MPT_HOME') or (os.environ.get('RUNNER_TEMP') and os.path.join(os.environ['RUNNER_TEMP'], 'mpt')) or '')
    ap.add_argument('--source', default='pixabay', choices=sorted(SEARCH))
    ap.add_argument('--voice', default='en-US-ChristopherNeural')
    ap.add_argument('--voice-rate', default='1.0')
    ap.add_argument('--clip-duration', default='4')
    ap.add_argument('--font', default='BeVietnamPro-Bold.ttf')
    ap.add_argument('--font-size', default='64')
    ap.add_argument('--bgm-volume', default='0.2')
    ap.add_argument('--timeout', type=int, default=2400, help='seconds for the whole mpt run')
    a = ap.parse_args()

    if a.probe:
        probe(a.source)
        return
    if not (a.script and a.terms and a.out):
        ap.error('--script, --terms and --out are required (or --probe)')

    keys = {s: [os.environ[v]] for s, (_u, v) in SEARCH.items() if os.environ.get(v, '').strip()}
    if a.source not in keys:
        sys.exit(f'::error::secret {SEARCH[a.source][1]} is not set')
    script = ' '.join(Path(a.script).read_text(encoding='utf-8-sig').split())
    terms = [t.strip() for t in Path(a.terms).read_text(encoding='utf-8-sig').splitlines() if t.strip()]
    if not script or not terms:
        sys.exit('::error::empty script or search terms')

    home = Path(a.home) if a.home else Path(tempfile.mkdtemp(prefix='mpt-'))
    env = dict(os.environ, MPT_HOME=str(home), PYTHONUTF8='1')
    task_id = str(uuid.uuid4())
    # Edge voices are listed by mpt as <locale>-<Name>Neural-<Gender>; the gender suffix is stripped before use, so
    # passing the bare voice name works too.
    cmd = mpt_command() + ['cli', '--video-script', script, '--video-terms', ','.join(terms), '--video-language', 'en-US',
                           '--video-source', a.source, '--video-aspect', '9:16', '--video-concat-mode', 'sequential',
                           '--video-clip-duration', a.clip_duration, '--voice-name', a.voice, '--voice-rate', a.voice_rate,
                           '--bgm-type', 'random', '--bgm-volume', a.bgm_volume, '--font-name', a.font, '--font-size', a.font_size,
                           '--subtitle-position', 'two_thirds_bottom', '--subtitle-display-mode', 'word_by_word',
                           '--subtitle-animation', 'pop_spring', '--text-fore-color', '#FFFFFF', '--stroke-color', '#000000',
                           '--stroke-width', '2', '--video-count', '1', '--task-id', task_id]
    task_dir = home / 'storage' / 'tasks' / task_id
    try:
        write_config(home, a.source, keys)
        print(f'mpt home {home}; task {task_id}; {len(script.split())} words; terms: {", ".join(terms)}', flush=True)
        try:
            r = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, text=True, encoding='utf-8', errors='replace', timeout=a.timeout)
        except subprocess.TimeoutExpired:
            sys.exit(f'::error::mpt did not finish within {a.timeout} s')
        result = {}
        for line in reversed((r.stdout or '').splitlines()):
            if line.startswith('{'):
                try:
                    result = json.loads(line).get('result') or {}
                except json.JSONDecodeError:
                    pass
                break
        videos = [Path(v) for v in result.get('videos') or []] or sorted(task_dir.glob('final-*.mp4'))
        videos = [v for v in videos if v.is_file() and v.stat().st_size > 0]
        if r.returncode != 0 or not videos:
            sys.exit(f'::error::mpt exit {r.returncode}, stage {result.get("failed_stage", "?")}: {result.get("error") or "no video produced"}')
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(videos[0], out)
        if (task_dir / 'subtitle.srt').is_file():
            shutil.copy2(task_dir / 'subtitle.srt', out.parent / 'subtitle.srt')
        dur, w, h = ffprobe(out)
        print(f'reel: {out} {w}x{h} {dur:.1f} s {out.stat().st_size / 1e6:.1f} MB; materials: {len(result.get("materials") or [])}')
        if os.environ.get('GITHUB_OUTPUT'):
            with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as f:
                f.write(f'duration={dur:.2f}\nmaterials={len(result.get("materials") or [])}\n')
    finally:
        (home / 'config.toml').unlink(missing_ok=True)


if __name__ == '__main__':
    main()
