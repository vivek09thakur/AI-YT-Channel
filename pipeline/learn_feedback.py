#!/usr/bin/env python3
"""Turn the YouTube analytics report into short audience notes per upload group, for the generation prompts.

usage: learn_feedback.py --analytics analytics --out notes [--indexes DIR | --repo OWNER/REPO] [--previous notes-before]
                         [--no-meta] [--min-age 2] [--env .env]

Reads the per-account JSON that pipeline/yt_analytics.py wrote (channel, groups, videos with public counts and, when the
Analytics API is enabled, watch time / retention / traffic sources), tags every video with the pipeline that made it by
matching its title against the indexes on the videos branch (videos.json = folk-art story, mythology.json = Meta-AI
mythology, nlm.json = NotebookLM fact with its genre, explainer.json / facts.json = Meta-AI explainer, stickman.json =
stickman fact), and for every upload group builds a plain digest: per-video rows (videos at least --min-age days old, so
the counts had time to settle) and medians by format, length, pipeline, genre and uploads-per-day, plus the top and
bottom titles.

The groups come from the channels themselves (--groups auto, the default): every value a channel's YT_USERn_FOR / "for"
names is a group, and a channel without one takes every workflow's uploads, so it joins every group a generation
workflow uploads with (read from the upload-video.yml calls in .github/workflows). A channel added with FOR=story
joins the story notes; a channel added with a new group gets its own notes/<group>.md, which is the file the workflow
that uploads with --group <group> downloads. Nothing here has to change for a new channel. The opt-in groups
(upload_accounts.OPT_IN: mythology, fact) only count for a channel that names them, as for the uploads themselves.

Meta AI (pipeline/metaai/server.py, the logged-in meta.ai browser session: no API tokens) reads the digest and the
previous notes and answers with JSON {works, avoid, titles, length, next_topics, summary}; the answer is checked and
retried, and when Meta AI is unavailable (--no-meta, no cookies, logged out) the notes come from the deterministic
rules instead, so a note file is always written. Outputs per group: <out>/<group>.md (the compact text that goes into
the prompts through pipeline/feedback.py), <out>/<group>.json (notes + digest) and <out>/history/<group>-<date>.json.
Also appends a readable summary to $GITHUB_STEP_SUMMARY when set.
"""
import argparse, json, os, re, statistics, sys, time, urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'metaai'))
sys.path.insert(0, str(HERE / 'notebooklm'))
from upload_accounts import OPT_IN  # noqa: E402  groups only a channel that names them takes (mythology, fact)

# index file on the videos branch -> pipeline name shown in the digest (every group is matched against all of them: a
# title can only come from one pipeline, and a new channel may receive any mix of workflows)
INDEXES = {'videos.json': 'folk-art story', 'mythology.json': 'Meta-AI mythology', 'nlm.json': 'NotebookLM fact',
           'explainer.json': 'Meta-AI explainer', 'facts.json': 'Meta-AI explainer', 'stickman.json': 'stickman fact'}
# what the channel of a group is about, for the Meta AI prompt; a group not listed here is described from its own
# genres and pipelines (channel_kind)
CHANNEL_KIND = {'story': 'Indian mythology and folk-tale Shorts',
                # every short a fandom one since 30 Dec 2026 (generate-notebooklm-short.yml, genre fandom); the science
                # shorts in the numbers are from before, so the analyst is told not to propose more of them
                'nlm': 'fandom explainer Shorts: "why / how" questions about Pokemon and Ben 10 (it made science explainers and a few '
                       'Marvel ones until 29 Dec 2026 and makes none of those any more, so every new subject is a Pokemon or Ben 10 one)',
                'stickman': 'stick-figure "did you know" fact Shorts',
                'mythology': 'Hindu mythology Shorts told with painted, animated scenes'}
# the --group the generation workflows upload with; read from .github/workflows when the checkout is there (workflow_groups)
DEFAULT_WORKFLOW_GROUPS = ('story', 'nlm', 'stickman')
LENGTH_BUCKETS = [(0, 45, 'under 45 s'), (45, 60, '45-59 s'), (60, 70, '60-69 s'), (70, 80, '70-79 s'), (80, 10 ** 6, '80 s and longer')]
NOTE_KEYS = ('works', 'avoid', 'titles', 'next_topics')
TOLD_SHOWN = 150  # titles of the channel shown to the analyst, so its ideas are new ones
MIN_N = 3  # videos a side before the rules call a difference real
MAX_CHARS = 1500  # of the .md body; pipeline/feedback.py cuts at 1800


def bucket_rank(name):
    return next(i for i, b in enumerate(LENGTH_BUCKETS) if b[2] == name)


def norm(title):
    t = re.sub(r'#\s*shorts?\b', ' ', str(title or ''), flags=re.I)
    t = re.sub(r'\[\s*\d+\s*\]|\(\s*(part|ep)\s*\d+\s*\)', ' ', t, flags=re.I)
    return re.sub(r'[^a-z0-9]+', ' ', t.lower()).strip()


def median(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 1) if xs else None


def fetch_index(repo, name, cache_dir=None):
    if cache_dir and (Path(cache_dir) / name).is_file():
        return json.loads((Path(cache_dir) / name).read_text(encoding='utf-8'))
    if not repo:
        return []
    url = f'https://raw.githubusercontent.com/{repo}/videos/{name}'
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'learn-feedback'}), timeout=60) as r:
            return json.loads(r.read().decode('utf-8'))
    except Exception as e:  # a group whose pipeline never ran has no index yet
        print(f'  {name}: not on the videos branch ({type(e).__name__})', file=sys.stderr)
        return []


def load_tags(repo, cache_dir):
    """normalised title -> {pipeline, genre, format, duration} for every video any pipeline published."""
    tags = {}
    for name, pipeline in INDEXES.items():
        rows = fetch_index(repo, name, cache_dir)
        for e in rows if isinstance(rows, list) else []:
            if not isinstance(e, dict):
                continue
            tag = {'pipeline': pipeline, 'genre': str(e.get('genre') or e.get('category') or ''), 'format': str(e.get('format') or ''),
                   'duration': e.get('duration')}
            for key in ('title', 'topic'):
                if e.get(key):
                    tags.setdefault(norm(e[key]), tag)
    return tags


def workflow_groups(root=HERE.parent):
    """The --group each generation workflow uploads with (the `group:` input of its upload-video.yml call)."""
    found = set()
    for p in sorted((Path(root) / '.github' / 'workflows').glob('*.yml')):
        text = p.read_text(encoding='utf-8', errors='replace')
        for m in re.finditer(r'uses:\s*\./\.github/workflows/upload-video\.yml[^\n]*\n(?:[ \t]+\S[^\n]*\n)*?[ \t]+group:[ \t]*([A-Za-z0-9_-]+)', text):
            found.add(m.group(1).lower())
    return sorted(found) or list(DEFAULT_WORKFLOW_GROUPS)


def discover_groups(infos, root=HERE.parent):
    """Every group a configured channel names (YT_USERn_FOR); a channel without one receives every workflow's uploads,
    so it needs notes under every workflow group."""
    groups = {g.lower() for info in infos for g in (info.get('groups') or [])}
    if any(not info.get('groups') for info in infos):
        groups |= set(workflow_groups(root)) - OPT_IN
    return sorted(groups)


def channel_kind(d):
    if d['group'] in CHANNEL_KIND:
        return CHANNEL_KIND[d['group']]
    genres = sorted(d['genre'], key=lambda g: -d['genre'][g]['n'])[:3]
    pipes = [p for p in d['pipeline'] if p != 'earlier / manual upload']
    what = ', '.join(genres or pipes)
    return f'faceless Shorts ({what})' if what else 'faceless Shorts'


def bucket(seconds):
    for lo, hi, name in LENGTH_BUCKETS:
        if lo <= seconds < hi:
            return name
    return LENGTH_BUCKETS[-1][2]


def accounts_for(group, infos):
    """The analytics files (channels) whose uploads this group receives: a channel with no group takes them all."""
    return [info for info in infos if group in {g.lower() for g in info.get('groups') or []}
            or (not info.get('groups') and group not in OPT_IN)]


def rows_for(group, infos, tags, min_age, today):
    rows = []
    for info in accounts_for(group, infos):
        for v in info.get('videos') or []:
            try:
                age = (today - date.fromisoformat(v['published'])).days
            except (KeyError, ValueError):
                continue
            if age < min_age:
                continue
            tag = tags.get(norm(v.get('title')), {})
            views = int(v.get('public_views') or 0)
            likes = int(v.get('public_likes') or 0)
            row = {'title': re.sub(r'\s*#\s*shorts?\b', '', str(v.get('title') or ''), flags=re.I).strip(), 'published': v['published'],
                   'age': age, 'seconds': int(v.get('seconds') or 0), 'views': views, 'per_day': round(views / max(age, 1), 1),
                   'like_rate': round(100 * likes / views, 1) if views else 0.0, 'likes': likes, 'comments': int(v.get('public_comments') or 0),
                   'short': bool(re.search(r'#\s*shorts?\b', str(v.get('title') or ''), re.I)) or tag.get('format') in ('short', 'shorts'),
                   'pipeline': tag.get('pipeline') or 'earlier / manual upload', 'genre': tag.get('genre') or '', 'channel': info.get('channel', '')}
            if not info.get('analytics_error') and v.get('views'):
                row.update({'pct_viewed': v.get('pct_viewed'), 'avg_view': v.get('avg_view'), 'period_views': v.get('views')})
                if v.get('chose_to_view') is not None:
                    row['chose_to_view'] = v['chose_to_view']
                r = v.get('retention') or {}
                if isinstance(r, dict):
                    for k in ('still_at_3s', 'half_gone_by', 'steepest_drop'):
                        if r.get(k) is not None:
                            row[k] = r[k]
            rows.append(row)
    rows.sort(key=lambda r: r['published'], reverse=True)
    return rows


def group_by(rows, key):
    out = {}
    for r in rows:
        out.setdefault(key(r), []).append(r)
    return out


def table(groups, extra=()):
    return {k: {'n': len(v), 'median_views': median([r['views'] for r in v]),
                **({'best': max(r['views'] for r in v)} if 'best' in extra else {}),
                **({'median_like_rate': median([r['like_rate'] for r in v])} if 'likes' in extra else {})}
            for k, v in groups}


def digest(group, rows, infos, today):
    """Deterministic numbers Meta AI (or the rules) reason from."""
    by_day = group_by(rows, lambda r: r['published'])
    for r in rows:
        r['uploads_that_day'] = len(by_day[r['published']])
    # 16:9 uploads have been a known loser on these channels; once there are enough Shorts the other tables use Shorts only,
    # so the length / pipeline / genre comparison is not just "had a landscape version"
    core = [r for r in rows if r['short']] if sum(r['short'] for r in rows) >= 5 else rows
    by_len = group_by(core, lambda r: bucket(r['seconds']))
    d = {
        'group': group, 'channels': sorted({r['channel'] for r in rows}), 'date': today.isoformat(), 'videos': len(rows),
        'period': f'{min(r["published"] for r in rows)} to {max(r["published"] for r in rows)}' if rows else '',
        'has_retention': any('pct_viewed' in r for r in rows), 'shorts_only_tables': core is not rows,
        'format': table(sorted(((('Short 9:16' if k else '16:9 landscape'), v) for k, v in group_by(rows, lambda r: r['short']).items()), key=lambda kv: kv[0]), ('likes',)),
        'length': table([(name, by_len[name]) for _, _, name in LENGTH_BUCKETS if name in by_len], ('best', 'likes')),
        'pipeline': table(sorted(group_by(core, lambda r: r['pipeline']).items()), ('best',)),
        'genre': table(sorted((k, v) for k, v in group_by(core, lambda r: r['genre']).items() if k), ('best',)),
        'uploads_per_day': table(sorted(group_by(core, lambda r: '1-2 uploads that day' if r['uploads_that_day'] <= 2 else '3+ uploads that day').items())),
        'top': sorted(rows, key=lambda r: -r['views'])[:7],
        'bottom': sorted(rows, key=lambda r: r['views'])[:7],
        'sources': [s for info in infos if not info.get('analytics_error') for s in (info.get('sources') or [])][:6],
        'told': channel_titles(group, infos),
    }
    if d['has_retention']:
        d['retention'] = {'median_pct_viewed': median([r.get('pct_viewed') for r in rows if 'pct_viewed' in r]),
                          'median_still_at_3s': median([r.get('still_at_3s') for r in rows if 'still_at_3s' in r])}
    return d


def channel_titles(group, infos):
    """Every upload on the group's channels as a story title, newest first (what pipeline/told.py publishes as
    notes/told-<group>.txt)."""
    import told   # here: told imports this module
    return [t for info in accounts_for(group, infos) for t in told.story_titles(info.get('titles') or [])]


def fresh_topics(topics, told_titles):
    """The 'Try next' ideas that are not on the channel yet. The analyst sees the numbers of the newest videos, and even
    with the whole list in front of it, it proposes what the channel has already told (24 Dec 2026, story channel:
    three ideas out of four); those are dropped here by word overlap (pipeline/dedupe.py)."""
    from dedupe import IDEA_WORDS, closest
    keep = []
    for t in topics:
        same = closest(t, told_titles, IDEA_WORDS)
        if same:
            print(f'  idea "{t}" is on the channel already ("{same}"); dropped', flush=True)
        else:
            keep.append(t)
    return keep


def fmt_row(r):
    s = f"{r['views']} views ({r['per_day']}/day), {r['seconds']} s, {'Short' if r['short'] else '16:9'}, {r['pipeline']}"
    if r['genre']:
        s += f", {r['genre']}"
    if r['like_rate']:
        s += f", likes {r['like_rate']} %"
    if r.get('pct_viewed') is not None:
        s += f", {r['pct_viewed']} % watched"
    if r.get('chose_to_view') is not None:
        s += f", {r['chose_to_view']} % chose to view instead of swiping away"
    return f"- \"{r['title']}\" ({r['published']}): {s}"


def digest_text(d):
    out = [f"Channel: {', '.join(d['channels'])} ({channel_kind(d)}). {d['videos']} videos from {d['period']}, "
           f"counts as of {d['date']} (lifetime public views; " + ('with retention from the Analytics API).' if d['has_retention'] else 'the Analytics API is not enabled, so no retention or traffic sources).')
           + (' Length / pipeline / genre tables cover the Shorts only.' if d.get('shorts_only_tables') else '')]
    for name, table in (('By format', d['format']), ('By length', d['length']), ('By pipeline', d['pipeline']), ('By genre', d['genre']),
                        ('By how many went out the same day', d['uploads_per_day'])):
        if table:
            out.append(name + ': ' + '; '.join(f"{k}: {v['n']} videos, median {v['median_views']} views"
                                               + (f", best {v['best']}" if v.get('best') is not None else '')
                                               + (f", like rate {v['median_like_rate']} %" if v.get('median_like_rate') is not None else '') for k, v in table.items()))
    if d.get('retention'):
        out.append(f"Retention: median {d['retention']['median_pct_viewed']} % of each video watched, {d['retention']['median_still_at_3s']} % still there at 3 s.")
    if d['sources']:
        out.append('Traffic: ' + '; '.join(f"{s['source']} {s['share']} %" for s in d['sources']))
    out.append('Best:\n' + '\n'.join(fmt_row(r) for r in d['top']))
    out.append('Worst:\n' + '\n'.join(fmt_row(r) for r in d['bottom']))
    return '\n'.join(out)


# ----------------------------------------------------------------------------- notes: rules, then Meta AI on top

def rule_notes(d):
    """Notes without any model: only differences backed by at least MIN_N videos a side."""
    works, avoid, titles = [], [], []
    fm = d['format']
    if len(fm) == 2 and all(v['n'] >= MIN_N for v in fm.values()):
        s, l = fm['Short 9:16']['median_views'], fm['16:9 landscape']['median_views']
        (works if s >= l else avoid).append(f'9:16 Shorts (median {s:g} views) against 16:9 landscape (median {l:g}): ' + ('keep everything vertical' if s >= l else 'landscape did better here'))
    ln = {k: v for k, v in d['length'].items() if v['n'] >= MIN_N}
    thin = [k for k, v in d['length'].items() if v['n'] < MIN_N]
    if len(ln) >= 2:
        best = max(ln, key=lambda k: ln[k]['median_views'])
        worst = min(ln, key=lambda k: ln[k]['median_views'])
        if best != worst:
            works.append(f'{best} videos lead (median {ln[best]["median_views"]:g} views over {ln[best]["n"]})')
            avoid.append(f'{worst} videos trail (median {ln[worst]["median_views"]:g} views over {ln[worst]["n"]})')
    pl = {k: v for k, v in d['pipeline'].items() if v['n'] >= MIN_N}
    if len(pl) >= 2:
        best = max(pl, key=lambda k: pl[k]['median_views'])
        works.append(f'{best} videos get the most views (median {pl[best]["median_views"]:g} over {pl[best]["n"]})')
    gn = {k: v for k, v in d['genre'].items() if v['n'] >= MIN_N}
    if len(gn) >= 2:
        ranked = sorted(gn, key=lambda k: -gn[k]['median_views'])
        works.append('genres by median views: ' + ', '.join(f'{g} {gn[g]["median_views"]:g} ({gn[g]["n"]})' for g in ranked))
        if gn[ranked[-1]]['median_views'] * 3 <= gn[ranked[0]]['median_views']:
            avoid.append(f'{ranked[-1]} topics (median {gn[ranked[-1]]["median_views"]:g} views, a fraction of {ranked[0]})')
    up = d['uploads_per_day']
    if len(up) == 2 and all(v['n'] >= MIN_N for v in up.values()):
        a, b = up['1-2 uploads that day']['median_views'], up['3+ uploads that day']['median_views']
        if b < a:
            avoid.append(f'more than 2 uploads a day (median {b:g} views against {a:g} on calmer days)')
    for r in d['top']:
        if not r['title'].lstrip().startswith('#') and len(titles) < 4:  # a hashtag-only title teaches nothing about titles
            titles.append(f'"{r["title"]}" ({r["views"]} views, {r["seconds"]} s)')
    for r in d['bottom'][:3]:
        avoid.append(f'subjects like "{r["title"]}" ({r["views"]} views)')
    if ln:
        best = max(ln, key=lambda k: ln[k]['median_views'])
        length = f'{best} did best (median {ln[best]["median_views"]:g} views)'
        shorter = [k for k in thin if bucket_rank(k) < bucket_rank(best)]
        if shorter:
            length += f'; too few {" / ".join(shorter)} videos to judge yet, so stay at the short end of the budget'
    else:
        length = 'too few videos per length to judge; keep to the word budget'
    return {'works': works or ['too few videos to rank anything yet'], 'avoid': avoid or ['nothing stands out yet'], 'titles': titles,
            'length': length, 'next_topics': [],
            'summary': f"Rule-based notes from {d['videos']} videos: " + (works[0] if works else 'too few videos to rank yet') + '.'}


def meta_notes(d, previous, debug_dir=None):
    """Ask Meta AI for the notes; None when it is unavailable (caller falls back to the rules)."""
    try:
        import server as metaai
    except ImportError as e:
        print(f'Meta AI client not importable ({e}); rule-based notes', file=sys.stderr)
        return None
    try:
        metaai.cookies()
    except Exception as e:
        print(f'Meta AI cookies missing ({e}); rule-based notes', file=sys.stderr)
        return None
    prompt = f"""You are the audience analyst of a faceless YouTube channel of {channel_kind(d)}. Below are the real
numbers of its recent videos. Write the notes the writers will read before making the next videos: concrete, specific to
these numbers, no generic YouTube advice, no praise. Where two things differ by less than about 30 % or rest on fewer than
3 videos, say the data is thin instead of inventing a pattern. Views are the main signal; like rate and retention second.

{digest_text(d)}
""" + ('\nEverything already on the channel (newest first). A subject under "next_topics" must be none of these, not even '
       'told in other words or from another character\'s side:\n' + '\n'.join(f'- {t}' for t in d['told'][:TOLD_SHOWN]) + '\n' if d.get('told') else '') + (f"\nThe previous notes (written {previous.get('date')}): {json.dumps({k: previous.get(k) for k in (*NOTE_KEYS, 'length')}, ensure_ascii=False)}\n"
       "Keep what the new numbers still support, drop what they no longer support, and add what is new.\n" if previous else '') + """
Return one JSON object exactly like this:
{"works": ["3 to 6 short lines: subjects, angles, hooks, lengths and formats that got views, each with its number"],
 "avoid": ["2 to 5 short lines: what got no views or lost viewers, each with its number"],
 "titles": ["2 to 4 lines on the title style that worked, quoting real titles"],
 "length": "one line: the length to aim for in seconds and why",
 "next_topics": ["4 to 6 fresh, specific video subjects in the style of the winners and not yet made"],
 "summary": "one sentence a writer reads first"}
Every line under 160 characters, plain text, no markdown."""
    chat = metaai.MetaChat()
    err = None
    try:
        for k in range(3):
            p = prompt if not err else prompt + f'\n\nYour previous answer was rejected: {err}. Return the corrected JSON object only.'
            t = time.time()
            try:
                text = chat.ask(p + '\n\n' + metaai.JSON_ONLY)
                if debug_dir:
                    Path(debug_dir).mkdir(parents=True, exist_ok=True)
                    (Path(debug_dir) / f"{d['group']}-{k + 1}.txt").write_text(text, encoding='utf-8')
                a, b = text.find('{'), text.rfind('}')
                obj = json.loads(text[a:b + 1], strict=False) if a >= 0 and b > a else None
                print(f'  meta-ai {time.time() - t:.0f}s', flush=True)
                err = check_notes(obj)
                if not err:
                    return clean_notes(obj)
            except metaai.LoggedOut as e:
                print(f'::warning::Meta AI logged out ({e}); rule-based notes. Refresh META_AI_DATR / META_AI_ECTO_1_SESS (python pipeline/renew_secrets.py --only meta)', file=sys.stderr)
                return None
            except Exception as e:
                err = f'{type(e).__name__}: {e}'
            print(f'  retry ({err})', file=sys.stderr, flush=True)
    finally:
        chat.stop()
    print(f'::warning::Meta AI gave no usable notes ({err}); rule-based notes', file=sys.stderr)
    return None


def check_notes(o):
    if not isinstance(o, dict):
        return 'not a JSON object'
    for k in NOTE_KEYS:
        v = o.get(k)
        if not isinstance(v, list) or not all(isinstance(x, str) and x.strip() for x in v):
            return f'{k} must be a list of non-empty strings'
    if not o['works'] or not o['avoid']:
        return 'works and avoid must not be empty'
    if any(len(x) > 220 for k in NOTE_KEYS for x in o[k]):
        return 'every line under 160 characters'
    if not str(o.get('length') or '').strip() or not str(o.get('summary') or '').strip():
        return 'length and summary must be one line each'
    return None


def clean_notes(o):
    out = {k: [' '.join(x.split()) for x in o[k]][:6] for k in NOTE_KEYS}
    out['length'] = ' '.join(str(o['length']).split())
    out['summary'] = ' '.join(str(o['summary']).split())
    return out


def notes_md(d, notes, source):
    notes = {**notes, **{k: list(notes[k]) for k in NOTE_KEYS}}
    while True:
        lines = [f"Audience notes for {', '.join(d['channels']) or d['group']}, written {d['date']} from {d['videos']} videos "
                 f"({'views + retention' if d['has_retention'] else 'public view counts'}; {source}).", notes['summary'], '']
        for key, title in (('works', 'Works'), ('avoid', 'Avoid'), ('titles', 'Title style'), ('next_topics', 'Try next')):
            if notes.get(key):
                lines.append(title + ':')
                lines += [f'- {x}' for x in notes[key]]
        lines.append('Length: ' + notes['length'])
        text = '\n'.join(lines)
        if len(text) <= MAX_CHARS or not any(len(notes[k]) > 2 for k in NOTE_KEYS):
            return text + '\n'
        longest = max(NOTE_KEYS, key=lambda k: len(notes[k]))  # drop the last line of the longest list until it fits
        notes[longest] = notes[longest][:-1]


def load_previous(path, group):
    p = Path(path) / f'{group}.json' if path else None
    if p and p.is_file():
        try:
            return json.loads(p.read_text(encoding='utf-8'))
        except json.JSONDecodeError:
            pass
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--analytics', required=True, help='folder with the <account>.json files from yt_analytics.py')
    ap.add_argument('--out', default='notes')
    ap.add_argument('--indexes', default='', help='folder with videos.json / nlm.json ... (else fetched from --repo)')
    ap.add_argument('--repo', default=os.environ.get('GITHUB_REPOSITORY', ''))
    ap.add_argument('--previous', default='', help='folder with the notes of the last run (<group>.json)')
    ap.add_argument('--groups', default='auto', help='comma list of upload groups; auto = every group the channels name (plus every '
                                                     'workflow group when a channel has no YT_USERn_FOR)')
    ap.add_argument('--min-age', type=int, default=2, help='days a video must be old before it counts')
    ap.add_argument('--no-meta', action='store_true', help='rule-based notes only (no browser)')
    ap.add_argument('--env', default='', help='local runs: .env with META_AI_DATR / META_AI_ECTO_1_SESS')
    a = ap.parse_args()
    if a.env:
        for line in Path(a.env).read_text(encoding='utf-8').splitlines():
            if line.strip() and not line.startswith('#') and '=' in line:
                k, v = line.split('=', 1)
                if v.strip():
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

    infos = []
    for p in sorted(Path(a.analytics).glob('*.json')):
        try:
            j = json.loads(p.read_text(encoding='utf-8'))
        except json.JSONDecodeError:
            continue
        if isinstance(j, dict) and 'videos' in j:
            infos.append(j)
    if not infos:
        sys.exit(f'::error::no analytics JSON in {a.analytics}')
    today = date.today()
    out = Path(a.out)
    (out / 'history').mkdir(parents=True, exist_ok=True)
    summary = []
    groups = discover_groups(infos) if a.groups.strip().lower() in ('', 'auto') else [g.strip().lower() for g in a.groups.split(',') if g.strip()]
    known = workflow_groups()
    print('channels: ' + '; '.join(f"{info.get('channel') or info.get('account')} -> {', '.join(info.get('groups') or ['every workflow'])}" for info in infos))
    print(f"groups: {', '.join(groups)} (workflows upload with: {', '.join(known)})", flush=True)
    tags = load_tags(a.repo, a.indexes)
    same_channels = {}  # channels -> (notes, source): two groups fed by the same channels get the same notes, asked once
    for group in groups:
        if group not in known:
            print(f'::notice::no generation workflow uploads with group {group}; notes are written anyway (a workflow that uploads '
                  f'with --group {group} reads notes/{group}.md)', file=sys.stderr)
        print(f'== {group}', flush=True)
        rows = rows_for(group, infos, tags, a.min_age, today)
        if len(rows) < 3:
            print(f'  {len(rows)} videos at least {a.min_age} days old: too few for notes', flush=True)
            summary.append(f'## {group}\n\nToo few videos ({len(rows)}) for notes yet.\n')
            continue
        d = digest(group, rows, infos, today)
        previous = load_previous(a.previous, group)
        key = tuple(sorted(info.get('account') or info.get('channel') or '' for info in accounts_for(group, infos)))
        notes, source = same_channels.get(key) or (None, '')
        if notes:
            print('  same channels as an earlier group: reusing its notes', flush=True)
        elif not a.no_meta:
            notes = meta_notes(d, previous, out / 'debug')
            source = 'Meta AI'
        if not notes:
            notes, source = rule_notes(d), 'rule-based'
        notes = {**notes, 'next_topics': fresh_topics(notes.get('next_topics') or [], d['told'])}
        same_channels[key] = (notes, source)
        md = notes_md(d, dict(notes), source)
        record = {'group': group, 'date': d['date'], 'source': source, 'channels': d['channels'], 'videos': d['videos'], **notes,
                  'digest': {k: d[k] for k in ('period', 'has_retention', 'format', 'length', 'pipeline', 'genre', 'uploads_per_day')},
                  'top': [{'title': r['title'], 'views': r['views'], 'seconds': r['seconds']} for r in d['top']],
                  'bottom': [{'title': r['title'], 'views': r['views'], 'seconds': r['seconds']} for r in d['bottom']],
                  'generated': datetime.now(timezone.utc).isoformat(timespec='minutes')}
        (out / f'{group}.md').write_text(md, encoding='utf-8')
        (out / f'{group}.json').write_text(json.dumps(record, indent=1, ensure_ascii=False), encoding='utf-8')
        (out / 'history' / f"{group}-{d['date']}.json").write_text(json.dumps(record, indent=1, ensure_ascii=False), encoding='utf-8')
        print(f'  {len(rows)} videos -> {source} notes, {len(md)} chars', flush=True)
        print(md, flush=True)
        summary.append(f'## {group}: {", ".join(d["channels"])}\n\n```\n{md}```\n\n<details><summary>digest</summary>\n\n```\n{digest_text(d)}\n```\n</details>\n')
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
            f.write('# Audience notes\n\n' + '\n'.join(summary))


if __name__ == '__main__':
    main()
