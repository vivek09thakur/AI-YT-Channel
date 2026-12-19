#!/usr/bin/env python3
"""Every title already on a group's YouTube channels, one per line, for the topic pickers.

The indexes on the videos branch only remember what a pipeline published lately: videos.json drops a story after two
weeks, and manual uploads were never in one. A picker that reads the indexes alone therefore retells old stories; on the
story channel 14 stories went out two or three times within a month. This list is the channel itself: every upload,
newest first, hashtags and the series tag removed. The Maintain workflow writes it on each notes / slots run from the
titles pipeline/yt_analytics.py read (`titles` in analytics/<account>.json) and publishes it as
notes/told-<group>.txt on the videos branch; the story picker (pipeline/folk/pick_story.py --told) and the dedupe steps
(pipeline/dedupe.py --lines) read it next to the indexes.

usage: told.py --analytics analytics --out notes
"""
import argparse, json, re, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from learn_feedback import accounts_for, discover_groups  # noqa: E402  (same channel -> group rule as the audience notes)

SERIES_MIN = 3  # a "| tag" that ends this many titles of a channel is its series tag, not part of a title


def bare(title):
    """The title without hashtags and stray separators."""
    t = re.sub(r'#\w+', ' ', str(title or ''))
    return ' '.join(t.split()).strip(' |-:')


def story_titles(titles):
    """The upload titles as story titles: hashtags gone, the channel's series tag ('| Indian Folk Tales') gone, empty
    and repeated ones dropped, order kept."""
    cleaned = [bare(t) for t in titles]
    tails = Counter(t.rsplit('|', 1)[1].strip().lower() for t in cleaned if '|' in t)
    seen, out = set(), []
    for t in cleaned:
        if '|' in t and tails[t.rsplit('|', 1)[1].strip().lower()] >= SERIES_MIN:
            t = t.rsplit('|', 1)[0].strip(' |-:')
        if len(t) >= 4 and t.lower() not in seen:
            seen.add(t.lower()); out.append(t)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--analytics', required=True, help='folder with the <account>.json files from yt_analytics.py')
    ap.add_argument('--out', default='notes')
    a = ap.parse_args()
    infos = []
    for p in sorted(Path(a.analytics).glob('*.json')):
        try:
            j = json.loads(p.read_text(encoding='utf-8'))
        except json.JSONDecodeError:
            continue
        if isinstance(j, dict) and isinstance(j.get('titles'), list):
            infos.append(j)
    if not infos:
        print(f'::warning::no channel titles in {a.analytics}; the pickers keep to the indexes')
        return
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for group in discover_groups(infos):
        lines = [t for info in accounts_for(group, infos) for t in story_titles(info['titles'])]
        if lines:
            (out / f'told-{group}.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
            print(f'told-{group}.txt: {len(lines)} titles')


if __name__ == '__main__':
    main()
