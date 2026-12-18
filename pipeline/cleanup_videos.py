#!/usr/bin/env python3
"""Remove videos older than --keep-days from a checkout of the videos branch and rebuild its overview.

Folk-art stories (videos.json, written by publish.py): drops entries whose date is older than the cutoff, deletes their
videos/<slug>-<run>/ folders (plus orphan folders not listed in videos.json, dated by git), then regenerates index.html
and README.md with the same templates publish.py uses. Narration scripts under scripts/ (any depth, written by the
publish jobs) are removed on the same cutoff, dated by their last commit.

Every other media folder (nlm/, mythology/, explainer/, facts/, stickman/, bhajan/; one <folder>.json index each, same `dir` +
`date` shape): deletes the folders older than the cutoff but KEEPS their index entries, marked "pruned": true, because
the topic pickers read those indexes to avoid repeats and the audience-notes job matches YouTube titles against them.

Deleting alone never shrinks the repository (git history keeps every blob), so the workflow that runs this rewrites the
branch as one commit afterwards. Because that resets every git date, the date a path was first seen is recorded in
.first-seen.json on the branch and used for anything without an index date. Does not touch main or any story code.
"""
import argparse, datetime, html, json, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from publish import CARD, PAGE, _links, fmt_dur  # noqa: E402  templates only; publish.py is not modified

# folders whose index entries survive the prune (marked pruned); videos/ is handled by the folk-art logic below
MEDIA_DIRS = ('nlm', 'mythology', 'explainer', 'facts', 'stickman', 'compilations', 'bhajan')
# path -> date first seen, written on the branch so dating survives the weekly history rewrite (see Dates)
MANIFEST = '.first-seen.json'


def git_date(root, rel):
    """Last commit date of a path on the videos branch."""
    try:
        out = subprocess.run(['git', '-C', str(root), 'log', '-1', '--format=%cI', '--', rel], capture_output=True, text=True, check=True).stdout.strip()
        return datetime.datetime.fromisoformat(out).date() if out else None
    except (subprocess.CalledProcessError, ValueError):
        return None


class Dates:
    """When was a path published? Index date first, then the date it was first seen by this script (kept in
    .first-seen.json on the branch), then git. Git alone stops working after the workflow's first branch rewrite:
    every surviving path is then dated the rewrite day, so scripts and orphan folders would never age out."""

    def __init__(self, root, today):
        self.root, self.today, self.seen = root, today, {}
        p = root / MANIFEST
        try:
            self.known = json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
        except json.JSONDecodeError:
            self.known = {}

    def of(self, rel, index_date=None):
        d = index_date
        if d is None and rel in self.known:
            try:
                d = datetime.date.fromisoformat(self.known[rel])
            except (TypeError, ValueError):
                d = None
        if d is None:
            d = git_date(self.root, rel) or self.today
        self.seen[rel] = d
        return d

    def save(self, removed):
        keep = {rel: str(d) for rel, d in sorted(self.seen.items()) if rel not in removed}
        (self.root / MANIFEST).write_text(json.dumps(keep, indent=0), encoding='utf-8')


def index_date(e):
    try:
        return datetime.date.fromisoformat(e.get('date', ''))
    except (TypeError, ValueError):
        return None


def write_overview(root, entries, raw):
    """Same output as publish.py's overview (keep in sync with publish.main)."""
    cards = []
    for e in entries:
        btns, raw_links, _ = _links(e, raw)
        cards.append(CARD.format(dir=e['dir'], title=html.escape(e['title']), topic=html.escape(e['topic']), dur=fmt_dur(e['duration'] or 0), voice=html.escape(e['voice']),
                                 date=e['date'], run=e['run'], run_url=e['run_url'] or '#', btns=btns, raw_links=raw_links))
    cards = cards or ['<p class="empty">No videos yet.</p>']
    (root / 'index.html').write_text(PAGE.replace('%CARDS%', '\n'.join(cards)), encoding='utf-8')
    md = ['# Generated videos', '', 'Newest first. Landscape = YouTube 16:9, Shorts = 9:16. Open `index.html` (or enable GitHub Pages on this branch) for the overview page.', '',
          '| Date | Title | Topic | Length | Landscape | Shorts | Run |', '|---|---|---|---|---|---|---|']
    for e in entries:
        t, tp = e['title'].replace('|', '\\|'), e['topic'].replace('|', '\\|')
        _, _, (land, short) = _links(e, raw)
        md.append(f"| {e['date']} | **{t}** | {tp} | {fmt_dur(e['duration'] or 0)} | {land} | {short} | [#{e['run']}]({e['run_url']}) |")
    (root / 'README.md').write_text('\n'.join(md) + '\n', encoding='utf-8')


def prune_media(root, cutoff, dates, dry_run):
    """Delete old folders under MEDIA_DIRS; mark their index entries pruned. Returns ([relative paths], bytes)."""
    removed, freed = [], 0
    for folder in MEDIA_DIRS:
        fdir, idx = root / folder, root / f'{folder}.json'
        if not fdir.is_dir():
            continue
        try:
            entries = json.loads(idx.read_text(encoding='utf-8')) if idx.exists() else []
        except json.JSONDecodeError:
            entries = []
        by_dir = {e.get('dir'): e for e in entries if isinstance(e, dict)}
        changed = False
        for p in sorted(fdir.iterdir()):
            if not p.is_dir():
                continue
            rel = f'{folder}/{p.name}'
            e = by_dir.get(rel)
            d = dates.of(rel, index_date(e) if e else None)
            if d >= cutoff:
                continue
            freed += sum(f.stat().st_size for f in p.rglob('*') if f.is_file())
            removed.append(rel)
            if not dry_run:
                shutil.rmtree(p)
                if e is not None and not e.get('pruned'):
                    e['pruned'] = True
                    changed = True
        if changed:
            idx.write_text(json.dumps(entries, indent=1, ensure_ascii=False), encoding='utf-8')
    return removed, freed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True, help='checkout of the videos branch')
    ap.add_argument('--repo', required=True, help='owner/name, for raw download links')
    ap.add_argument('--keep-days', type=int, default=14)
    ap.add_argument('--branch', default='videos')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--summary', default='', help='optional path to write a JSON result for the workflow summary')
    a = ap.parse_args()
    root = Path(a.root)
    today = datetime.datetime.now(datetime.timezone.utc).date()
    cutoff = today - datetime.timedelta(days=a.keep_days)
    dates = Dates(root, today)

    idx = root / 'videos.json'
    entries = json.loads(idx.read_text(encoding='utf-8')) if idx.exists() else []
    keep, drop = [], []
    for e in entries:
        (keep if dates.of(e['dir'], index_date(e)) >= cutoff else drop).append(e)

    listed = {e['dir'] for e in entries}
    vdir = root / 'videos'
    orphans = []
    if vdir.is_dir():
        for p in sorted(vdir.iterdir()):
            rel = f'videos/{p.name}'
            if p.is_dir() and rel not in listed and dates.of(rel) < cutoff:
                orphans.append(rel)

    to_delete = [e['dir'] for e in drop] + orphans
    sdir = root / 'scripts'
    old_scripts = []
    if sdir.is_dir():
        for p in sorted(sdir.rglob('*.txt')):
            rel = p.relative_to(root).as_posix()
            if dates.of(rel) < cutoff:
                old_scripts.append(rel)
    to_delete += old_scripts
    freed = 0
    for rel in to_delete:
        p = root / rel
        if p.exists():
            freed += sum(f.stat().st_size for f in p.rglob('*') if f.is_file()) if p.is_dir() else p.stat().st_size
            if not a.dry_run:
                shutil.rmtree(p) if p.is_dir() else p.unlink()
    if not a.dry_run and (drop or orphans):
        idx.write_text(json.dumps(keep, indent=1, ensure_ascii=False), encoding='utf-8')
        write_overview(root, keep, f'https://github.com/{a.repo}/raw/{a.branch}')

    media_removed, media_freed = prune_media(root, cutoff, dates, a.dry_run)
    to_delete += media_removed
    freed += media_freed
    if not a.dry_run:
        dates.save(set(to_delete))

    tag = 'DRY RUN: would remove' if a.dry_run else 'removed'
    print(f'cutoff {cutoff} (keep {a.keep_days} days); kept {len(keep)}, {tag} {len(to_delete)} ({freed / 1e6:.0f} MB)')
    for rel in to_delete:
        print('  -', rel)
    if a.summary:
        Path(a.summary).write_text(json.dumps({'cutoff': str(cutoff), 'kept': len(keep), 'removed': to_delete, 'freed_mb': round(freed / 1e6), 'dry_run': a.dry_run}), encoding='utf-8')


if __name__ == '__main__':
    main()
