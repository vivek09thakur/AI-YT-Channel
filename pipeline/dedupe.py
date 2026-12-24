#!/usr/bin/env python3
"""Is this video already on the channel? Used by the story picker (so the LLM is asked for another subject) and by the
story workflow (so a run stops before rendering, and again before publishing, instead of posting a repeat). The
mythology, fact and stickman pickers use the same `similar` through `closest`, and the pickers add a semantic second
opinion (`same_episode_prompt` / `confirmed_match`) for repeats told in other words.

usage: dedupe.py --index site/videos.json [--index site/mythology.json] [--lines site/told.txt] --slug <slug>
                 [--title "<title>"] [--title "<other title>"]

--lines is a plain list of titles, one per line: notes/told-<group>.txt, every upload on the channel (pipeline/told.py).
The indexes forget (videos.json drops a story after two weeks) and never held the manual uploads; that file does not.

Exit 0 when nothing matches. Exit 1 with a ::error:: line when the slug was published before, or when a
given title / topic names a published story: 60 % of the meaningful words shared, or a short title contained in a longer
published one (the part before a ":" subtitle is compared too, so "Birth of Ganesha" matches "The Birth of Ganesha: ...").
A missing or unreadable index or list passes (first video).
"""
import argparse, json, re, sys, unicodedata
from pathlib import Path

STOP = {'a', 'an', 'and', 'the', 'of', 'to', 'in', 'on', 'for', 'with', 'how', 'why', 'what', 'who', 'is', 'was', 'his',
        'her', 'its', 'from', 'by', 'at', 'as', 'that', 'this', 'into', 'story', 'tale', 'legend', 'true', 'real',
        'hidden', 'secret', 'untold', 'shorts', 'short', 'ep', 'part', 'chapter', 'episode'}
THRESHOLD = 0.6
# An idea for a next video (the 'Try next' lines of the audience notes) is held to a stricter rule than a pick: three
# meaningful words in common with a title on the channel and it is dropped ("Why Shiva drank poison and kept it in his
# throat" / "Why Shiva Drank Poison to Save the Cosmos"). Dropping a fresh idea costs nothing, the picker is free to
# choose anything; keeping a told one asks for a repeat.
IDEA_WORDS = 3


def slugify(text, limit=40):
    text = unicodedata.normalize('NFKD', str(text)).encode('ascii', 'ignore').decode()
    text = re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')
    return text[:limit].rstrip('-')


def words(text):
    out = set()
    for w in re.findall(r'[a-z0-9]+', str(text).lower()):
        if w in STOP or w.isdigit():
            continue
        # crude stem so "curses" / "cursed" / "cursing" meet "curse"
        for suffix in ('ing', 'ed', 'es', 's'):
            if w.endswith(suffix) and len(w) - len(suffix) >= 3:
                w = w[:-len(suffix)]
                break
        out.add(w)
    return out


def load_index(path):
    p = Path(path) if path else None
    if not p or not p.exists():
        return []
    try:
        rows = json.loads(p.read_text(encoding='utf-8'))
    except (json.JSONDecodeError, OSError):
        return []
    return [e for e in rows if isinstance(e, dict)] if isinstance(rows, list) else []


def _variants(text):
    """the whole title and its head before a ':' / ' - ' subtitle, as word sets (subtitles dilute the overlap)"""
    text = str(text or '')
    heads = {text} | {p for p in re.split(r'\s*[:|]\s*|\s+-\s+', text, maxsplit=1)[:1]}
    return [w for w in (words(h) for h in heads) if len(w) >= 2]


def similar(a, b, shared=0):
    """True when two titles name the same story: 60 % of the words shared, or one short title inside the other; with
    `shared`, that many words in common are enough as well"""
    for x in _variants(a):
        for y in _variants(b):
            common = len(x & y)
            if common / len(x | y) >= THRESHOLD or common / min(len(x), len(y)) >= 0.75 or (shared and common >= shared):
                return True
    return False


def find_duplicate(used, slug='', *titles):
    """'' when the slug / titles are new, otherwise one line naming what they repeat."""
    slug = slugify(slug) if slug else ''
    for e in used:
        if slug and slugify(e.get('slug') or '') == slug:
            return f'slug "{slug}" was published on {e.get("date", "?")} as "{e.get("title") or e.get("topic") or slug}"'
    for t in titles:
        if len(words(t)) < 2:
            continue
        for e in used:
            for key in ('title', 'topic'):
                if e.get(key) and similar(t, e[key]):
                    when = f' published on {e["date"]}' if e.get('date') else ''
                    return f'"{t}" is too close to "{e[key]}"{when}'
    return ''


def told_entries(paths):
    """Index-shaped entries for the title lists (--lines): every upload on the channel, with no date."""
    return [{'title': line} for p in paths for line in read_lines(p)]


def earlier_lines(used):
    """Every title and topic of the entries, in their order, each wording once: what a pick is compared with."""
    seen, out = set(), []
    for e in used:
        for key in ('topic', 'title'):
            v = ' '.join(str(e.get(key) or '').split())
            if v and v.lower() not in seen:
                seen.add(v.lower()); out.append(v)
    return out


def closest(topic, earlier, shared=0):
    """The earlier title / topic line `topic` nearly repeats (word overlap; `shared` as in similar), or '' when it is new."""
    if len(words(topic)) < 2:
        return ''
    return next((e for e in earlier if e and similar(topic, e, shared)), '')


def same_episode_prompt(topic, earlier, what='story'):
    """Question for the LLM: is `topic` one of the earlier lines told in other words? Word overlap misses synonyms
    ("set Lanka on fire" / "burned Lanka"), so the pickers ask this after `closest` found nothing."""
    lines = '\n'.join(f'- {e}' for e in earlier if e)
    return (f'Already published on this channel (one {what} per line, some listed twice as topic and title):\n{lines}\n\n'
            f'Is the proposed {what} "{topic}" the same {what} as one of those lines, i.e. the same event, question or '
            'answer told in different words? A different episode about the same character, or a different question '
            'about the same subject, is NOT the same. Return a JSON object {"same_as": "<copy that line exactly>"} or '
            '{"same_as": ""} when it is new.')


def confirmed_match(answer, earlier):
    """The earlier line an LLM's same_episode answer points at, verified against the list (an invented or mangled line
    counts as no match), or ''."""
    said = ' '.join(str((answer or {}).get('same_as') or '').split()).strip(' -"').lower()
    if len(said) < 8:
        return ''
    for e in earlier:
        low = ' '.join(str(e).split()).lower()
        if low and (said == low or said in low or low in said):
            return e
    return ''


def read_lines(path):
    """The avoid-list file (one earlier title / topic per line, newest first), [] when missing."""
    p = Path(path) if path else None
    if not p or not p.is_file():
        return []
    return [l.strip() for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--index', action='append', required=True,
                    help='index on the videos branch (repeatable: videos.json and mythology.json go to the same channel)')
    ap.add_argument('--lines', action='append', default=[], metavar='FILE',
                    help='list of titles already on the channel, one per line (repeatable): notes/told-<group>.txt')
    ap.add_argument('--slug', default='')
    ap.add_argument('--title', action='append', default=[], help='title / topic to compare (repeatable)')
    a = ap.parse_args()
    used = [e for p in a.index for e in load_index(p)] + told_entries(a.lines)
    dup = find_duplicate(used, a.slug, *[t for t in a.title if t.strip()])
    if dup:
        sys.exit(f'::error::already on the channel: {dup}. Pick another subject (or a clearly different title) and run again.')
    print(f'not published before ({len(used)} videos in the indexes and lists)')


if __name__ == '__main__':
    main()
