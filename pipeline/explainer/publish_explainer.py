#!/usr/bin/env python3
"""Publish an explainer video to the videos branch under explainer/<slug>-<run>/ and rebuild explainer.json + explainer/README.md.

Separate from publish.py / publish_nlm.py / publish_reel.py (their folders and indexes are never touched). explainer.json is
also the history make_video.py reads (--avoid) so the topic picker does not repeat itself.

usage: publish_explainer.py --root site --src final --slug my-topic --run 12 --repo owner/name [--run-url URL] [--branch videos]
"""
import argparse, datetime, json, shutil
from pathlib import Path

FILES = ('final.mp4', 'thumb.jpg', 'meta.json', 'script.md')


def fmt_dur(s):
    return f'{int(s // 60)}:{int(s % 60):02d}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True)
    ap.add_argument('--src', required=True)
    ap.add_argument('--slug', required=True)
    ap.add_argument('--run', required=True)
    ap.add_argument('--repo', required=True)
    ap.add_argument('--run-url', default='')
    ap.add_argument('--branch', default='videos')
    a = ap.parse_args()
    root, src = Path(a.root), Path(a.src)
    name = f'{a.slug}-{a.run}'
    dst = root / 'explainer' / name
    dst.mkdir(parents=True, exist_ok=True)
    for f in FILES:
        if (src / f).exists():
            shutil.copy2(src / f, dst / f)
    meta = json.loads((src / 'meta.json').read_text(encoding='utf-8')) if (src / 'meta.json').exists() else {}
    entry = {'dir': f'explainer/{name}', 'slug': a.slug, 'run': a.run, 'run_url': a.run_url, 'title': meta.get('title', a.slug),
             'topic': meta.get('topic', ''), 'genre': meta.get('genre', ''), 'format': meta.get('format', ''), 'duration': meta.get('duration', 0), 'voice': meta.get('voice', ''),
             'date': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d'),
             'bytes': (dst / 'final.mp4').stat().st_size if (dst / 'final.mp4').exists() else 0}
    idx = root / 'explainer.json'
    entries = json.loads(idx.read_text(encoding='utf-8')) if idx.exists() else []
    entries = [e for e in entries if e['dir'] != entry['dir']]
    entries.insert(0, entry)
    idx.write_text(json.dumps(entries, indent=1, ensure_ascii=False), encoding='utf-8')

    raw = f'https://github.com/{a.repo}/raw/{a.branch}'
    md = ['# Explainer videos', '', 'Newest first. Kurzgesagt-style animated explainers (video-skill + Meta AI), 1920x1080 or 1080x1920 for `short`.', '',
          '| Date | Title | Genre | Format | Length | Video | Run |', '|---|---|---|---|---|---|---|']
    for e in entries:
        t = e['title'].replace('|', '\\|')
        md.append(f"| {e['date']} | **{t}** | {e.get('genre') or '-'} | {e.get('format') or '-'} | {fmt_dur(e['duration'] or 0)} | "
                  f"[download]({raw}/{e['dir']}/final.mp4) ({e['bytes'] / 1e6:.0f} MB) | [#{e['run']}]({e['run_url']}) |")
    (root / 'explainer' / 'README.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    (root / '.nojekyll').write_text('', encoding='utf-8')
    print(f'published {entry["dir"]}; {len(entries)} explainers listed')


if __name__ == '__main__':
    main()
