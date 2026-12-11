#!/usr/bin/env python3
"""Publish a mythology short to the videos branch under mythology/<slug>-<run>/ and rebuild mythology.json + mythology/README.md.

Separate from publish.py / publish_nlm.py / publish_explainer.py (their folders and indexes are never touched). mythology.json
is also the history make_video.py reads (--avoid, together with videos.json) so Meta AI does not pick the same story twice.

usage: publish_mythology.py --root site --src final --slug my-story --run 12 --repo owner/name [--run-url URL] [--branch videos]
"""
import argparse, datetime, json, shutil
from pathlib import Path

FILES = ('final.mp4', 'thumb.jpg', 'meta.json', 'plan.json')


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
    dst = root / 'mythology' / name
    dst.mkdir(parents=True, exist_ok=True)
    for f in FILES:
        if (src / f).exists():
            shutil.copy2(src / f, dst / f)
    meta = json.loads((src / 'meta.json').read_text(encoding='utf-8')) if (src / 'meta.json').exists() else {}
    entry = {'dir': f'mythology/{name}', 'slug': a.slug, 'run': a.run, 'run_url': a.run_url, 'title': meta.get('title', a.slug),
             'topic': meta.get('topic', ''), 'duration': meta.get('duration', 0), 'voice': meta.get('voice', ''),
             'cast': list((meta.get('cast') or {}).keys()),
             'date': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d'),
             'bytes': (dst / 'final.mp4').stat().st_size if (dst / 'final.mp4').exists() else 0}
    idx = root / 'mythology.json'
    entries = json.loads(idx.read_text(encoding='utf-8')) if idx.exists() else []
    entries = [e for e in entries if e['dir'] != entry['dir']]
    entries.insert(0, entry)
    idx.write_text(json.dumps(entries, indent=1, ensure_ascii=False), encoding='utf-8')

    raw = f'https://github.com/{a.repo}/raw/{a.branch}'
    md = ['# Mythology shorts', '', 'Newest first. 2D animated cutout retellings (Meta AI plan + paintings, ffmpeg rig), 1080x1920.', '',
          '| Date | Title | Story | Length | Video | Run |', '|---|---|---|---|---|---|']
    for e in entries:
        t = e['title'].replace('|', '\\|')
        md.append(f"| {e['date']} | **{t}** | {e.get('topic', '').replace('|', ' ')} | {fmt_dur(e['duration'] or 0)} | "
                  f"[download]({raw}/{e['dir']}/final.mp4) ({e['bytes'] / 1e6:.0f} MB) | [#{e['run']}]({e['run_url']}) |")
    (root / 'mythology' / 'README.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    (root / '.nojekyll').write_text('', encoding='utf-8')
    print(f'published {entry["dir"]}; {len(entries)} mythology shorts listed')


if __name__ == '__main__':
    main()
