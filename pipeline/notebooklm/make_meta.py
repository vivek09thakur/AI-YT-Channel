#!/usr/bin/env python3
"""Build meta.json for a NotebookLM short from the CLI's --json outputs.

usage: make_meta.py --topic T --genre G --slug S --format short [--ask ask.json] [--sources sources.json] [--notebook ID] [--cta "..."] --out meta.json

ask.json is the output of `notebooklm ask --json "<prompt asking for a JSON object with title/description/hashtags/comment>"`.
Everything is best effort: missing or unparsable inputs fall back to the topic text.
Also writes caption_youtube.txt / caption_instagram.txt next to --out (description + CTA + hashtags, platform limits applied).
The hashtags are NotebookLM's own tags for the topic followed by the genre's trending tags (pipeline/social.py): 15 on
YouTube (more and YouTube ignores all of them), 30 on Instagram. `comment` (NotebookLM's question to the viewers + the
CTA, or a stock question) is what upload_youtube.py posts as the channel's first comment under the video.
"""
import argparse, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import social  # noqa: E402

ANSWER_KEYS = ('answer', 'text', 'response', 'content', 'message')


def load(path):
    if not path or not Path(path).exists():
        return None
    try:
        return json.loads(Path(path).read_text(encoding='utf-8'))
    except json.JSONDecodeError:
        return None


def find_text(obj):
    if isinstance(obj, str):
        return obj
    if isinstance(obj, dict):
        for k in ANSWER_KEYS:
            if isinstance(obj.get(k), str):
                return obj[k]
        for v in obj.values():
            t = find_text(v)
            if t:
                return t
    if isinstance(obj, list):
        for v in obj:
            t = find_text(v)
            if t:
                return t
    return ''


def parse_answer(text):
    if not isinstance(text, str):
        return {}
    m = re.search(r'\{.*\}', text, re.S)
    if not m:
        return {}
    try:
        # strict=False: models often put real newlines inside the "script" string (paragraph breaks), which strict JSON rejects
        d = json.loads(m.group(0), strict=False)
    except json.JSONDecodeError:
        return {}
    return d if isinstance(d, dict) else {}


def answer_tags(ans, topic):
    """The answer's hashtags, cleaned; the topic's own words when it gave none that can be used. Only a string or a
    list counts: "hashtags": 12 or true is valid JSON too, and social.tags() cannot iterate it."""
    tags = next((t for t in (ans.get('hashtags'), ans.get('tags')) if t and isinstance(t, (str, list))), [])
    if isinstance(tags, str):
        tags = re.findall(r'#?\w+', tags)
    return social.tags(tags) or social.topic_tags(topic)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topic', required=True)
    ap.add_argument('--genre', required=True)
    ap.add_argument('--slug', required=True)
    ap.add_argument('--format', default='short')
    ap.add_argument('--ask', default='')
    ap.add_argument('--sources', default='')
    ap.add_argument('--notebook', default='')
    ap.add_argument('--cta', default='', help='closing call-to-action line appended to captions')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    ans = parse_answer(find_text(load(a.ask) or {}))
    title = str(ans.get('title') or a.topic).strip()[:100]
    description = str(ans.get('description') or a.topic).strip()
    tags = answer_tags(ans, a.topic)
    yt_tags, ig_tags = social.tag_lists(tags, social.niche_of(a.genre), kind='short' if a.format == 'short' else 'video')

    sources = []
    src = load(a.sources)
    rows = src.get('sources', src) if isinstance(src, dict) else (src or [])
    for s in rows if isinstance(rows, list) else []:
        if isinstance(s, dict):
            sources.append({'title': s.get('title', ''), 'url': s.get('url', '')})

    cta = a.cta.strip()
    caption_youtube = build_caption(description, cta, yt_tags, limit=4900)
    caption_instagram = build_caption(description, cta, ig_tags, limit=2100)

    meta = {'title': title, 'topic': a.topic, 'genre': a.genre, 'slug': a.slug, 'format': a.format,
            'description': description, 'hashtags': ig_tags, 'cta': cta,
            'caption_youtube': caption_youtube, 'caption_instagram': caption_instagram,
            'comment': owner_comment(ans.get('comment'), cta, 'What should we explain next? Tell us below.'),
            'notebook_id': a.notebook, 'sources': sources, 'generator': 'notebooklm video overview'}
    out = Path(a.out)
    out.write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding='utf-8')
    (out.parent / 'caption_youtube.txt').write_text(caption_youtube + '\n', encoding='utf-8')
    (out.parent / 'caption_instagram.txt').write_text(caption_instagram + '\n', encoding='utf-8')
    print(json.dumps({k: meta[k] for k in ('title', 'hashtags')}, ensure_ascii=False))


def dedupe(items):
    seen, out = set(), []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def build_caption(description, cta, tags, limit):
    """description, blank line, CTA, blank line, hashtags - trimmed to the platform's caption limit."""
    all_tags = dedupe(tags)
    parts = [description]
    if cta and 'subscrib' not in description.lower():
        parts.append(cta)
    if all_tags:
        parts.append(' '.join(all_tags))
    text = '\n\n'.join(p for p in parts if p)
    while len(text) > limit and all_tags:
        all_tags.pop()
        parts[-1] = ' '.join(all_tags)
        text = '\n\n'.join(p for p in parts if p)
    return text[:limit]


def owner_comment(question, cta, fallback):
    """The channel's first comment under its own video: the LLM's question to the viewers (or `fallback`) plus the CTA.
    A question gets replies, the engagement YouTube ranks on; the CTA asks for the subscribe outside the narration."""
    q = ' '.join(str(question or '').split()).strip()
    if not q or len(q) > 220 or '#' in q:
        q = fallback
    q = q.rstrip() if q.rstrip().endswith(('?', '.', '!')) else q.rstrip() + '?'
    cta = ' '.join(str(cta or '').split())
    return f'{q} {cta}'.strip() if cta and 'subscrib' not in q.lower() else q


if __name__ == '__main__':
    main()
