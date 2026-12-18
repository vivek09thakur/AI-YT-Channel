#!/usr/bin/env python3
"""Publish a bhajan short to the videos branch under bhajan/<slug>-<run>/ and rebuild bhajan.json + bhajan/README.md.

bhajan.json is also the history make_short.py reads (--history): which stotra ran when and which verses it covered, so
the next short continues with the following verses and the same stotra is not picked again for a while.

usage: publish_bhajan.py --root site --src final --slug hanuman-chalisa-chaupai-1-4 --run 12 --repo owner/name [--run-url URL] [--branch videos]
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
    dst = root / 'bhajan' / name
    dst.mkdir(parents=True, exist_ok=True)
    for f in FILES:
        if (src / f).exists():
            shutil.copy2(src / f, dst / f)
    meta = json.loads((src / 'meta.json').read_text(encoding='utf-8')) if (src / 'meta.json').exists() else {}
    entry = {'dir': f'bhajan/{name}', 'slug': a.slug, 'run': a.run, 'run_url': a.run_url, 'title': meta.get('title', a.slug),
             'topic': meta.get('topic', ''), 'stotra': meta.get('stotra', ''), 'deity': meta.get('deity', ''),
             'verses': meta.get('verses') or [], 'labels': meta.get('labels') or [],
             'duration': meta.get('duration', 0), 'voice': meta.get('voice', ''),
             'date': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d'),
             'bytes': (dst / 'final.mp4').stat().st_size if (dst / 'final.mp4').exists() else 0}
    idx = root / 'bhajan.json'
    entries = json.loads(idx.read_text(encoding='utf-8')) if idx.exists() else []
    entries = [e for e in entries if e['dir'] != entry['dir']]
    entries.insert(0, entry)
    idx.write_text(json.dumps(entries, indent=1, ensure_ascii=False), encoding='utf-8')

    raw = f'https://github.com/{a.repo}/raw/{a.branch}'
    md = ['# Bhajan shorts', '', 'Newest first. Public-domain verses recited by a Hindi voice over a synthesised tanpura, '
          'Meta AI devotional art animated by ffmpeg, 1080x1920.', '',
          '| Date | Title | Verses | Length | Video | Run |', '|---|---|---|---|---|---|']
    for e in entries:
        t = e['title'].replace('|', '\\|')
        labels = ', '.join(e.get('labels') or []) or e.get('topic', '')
        md.append(f"| {e['date']} | **{t}** | {labels.replace('|', ' ')} | {fmt_dur(e['duration'] or 0)} | "
                  f"[download]({raw}/{e['dir']}/final.mp4) ({e['bytes'] / 1e6:.0f} MB) | [#{e['run']}]({e['run_url']}) |")
    (root / 'bhajan' / 'README.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    (root / '.nojekyll').write_text('', encoding='utf-8')
    print(f'published {entry["dir"]}; {len(entries)} bhajan shorts listed')


if __name__ == '__main__':
    main()
