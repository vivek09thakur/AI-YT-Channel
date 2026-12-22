#!/usr/bin/env python3
"""Add upload captions to a folk-art story's meta.json (same fields the NotebookLM shorts have).

usage: captions.py --meta final/meta.json [--script work/script.txt] [--topic T] [--cta "..."] [--provider auto --model ...]

Asks the LLM (same fallback chain as the story writer) for a YouTube description + hashtags + a comment question from
the narration; falls back to the meta.json description / topic words when no LLM answers in time. The story's own tags come
first, then the --niche trending list (pipeline/social.py): 15 hashtags on YouTube, 30 on Instagram. Writes into meta.json:
  description, hashtags, cta, caption_youtube, caption_instagram, comment, slug, format
and caption_youtube.txt / caption_instagram.txt next to it. `comment` (the question + the CTA) is what upload_youtube.py
posts as the channel's first comment under the video. Never fails the run.
"""
import argparse, json, sys, threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'notebooklm'))
import social  # noqa: E402
from make_meta import answer_tags, build_caption, owner_comment, parse_answer  # noqa: E402

# seconds for the whole fallback chain. The publish job has 15 minutes and stalled models can hold call_with_fallback
# far longer (4 requests of LLM_TIMEOUT each, per model), so a video that is already rendered would never be published.
LLM_DEADLINE = 150

SYSTEM = 'You write YouTube metadata. Reply with ONE JSON object only, no markdown.'
PROMPT = '''Title: {title}
Narration:
{script}

Return JSON: {{"description": "<2-3 sentence hook for the video description, no hashtags, no emojis>",
"hashtags": ["<8-12 lowercase hashtags about this video, its subject and its characters, each starting with #>"],
"comment": "<one question to the viewers about this story that invites an opinion or a guess (who was right, what they would have done, which detail surprised them), under 140 characters, plain words, no hashtags, no emojis>"}}'''


def ask_llm(provider, model, title, script):
    try:
        from generate_story import DEFAULT_MODEL, call_with_fallback
    except ImportError as e:
        print(f'LLM unavailable ({e}); using fallback captions', file=sys.stderr)
        return {}
    if provider in ('', 'auto'):
        provider = 'gemini'
    model = model or DEFAULT_MODEL.get(provider, '')
    got = {}

    def ask():
        try:
            got['reply'] = call_with_fallback(provider, model, SYSTEM,
                                              [{'role': 'user', 'content': PROMPT.format(title=title, script=script[:6000])}], 800)
        except (Exception, SystemExit) as e:   # SystemExit: no model answered
            got['error'] = str(e) if isinstance(e, SystemExit) else f'{type(e).__name__}: {e}'

    # a daemon thread: a request that still hangs after the deadline must not keep the script alive either
    t = threading.Thread(target=ask, daemon=True)
    t.start(); t.join(LLM_DEADLINE)
    if 'reply' not in got:
        why = got.get('error', f'no answer within {LLM_DEADLINE} s')[:200]
        print(f'::warning::no LLM for captions ({why}); using fallback', file=sys.stderr)
        return {}
    text, _usage, p, m = got['reply']
    print(f'captions by {p} {m}')
    return parse_answer(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--meta', required=True)
    ap.add_argument('--script', default='')
    ap.add_argument('--topic', default='')
    ap.add_argument('--slug', default='')
    ap.add_argument('--cta', default='')
    ap.add_argument('--provider', default='auto')
    ap.add_argument('--model', default='')
    ap.add_argument('--niche', default='folk', choices=sorted(social.TRENDING), help='trending tag list that fills the captions after the story tags')
    ap.add_argument('--base-tags', default='', help='comma list of hashtags always placed right after the story tags')
    a = ap.parse_args()
    base_tags = [t.strip() for t in a.base_tags.split(',') if t.strip()]

    out = Path(a.meta)
    meta = json.loads(out.read_text(encoding='utf-8')) if out.exists() else {}
    title = str(meta.get('title') or a.topic or a.slug or 'Story').strip()[:100]
    script = Path(a.script).read_text(encoding='utf-8') if a.script and Path(a.script).exists() else ''

    ans = ask_llm(a.provider, a.model, title, script or meta.get('description', ''))
    description = str(ans.get('description') or meta.get('description') or a.topic or title).strip()
    tags = answer_tags(ans, title)
    yt_tags, ig_tags = social.tag_lists(tags, a.niche, extra=base_tags)

    cta = a.cta.strip()
    meta.update({
        'title': title, 'topic': meta.get('topic') or a.topic or title, 'slug': a.slug or meta.get('slug', ''),
        'format': meta.get('format', 'story'), 'description': description, 'hashtags': ig_tags, 'cta': cta,
        'caption_youtube': build_caption(description, cta, yt_tags, limit=4900),
        'caption_instagram': build_caption(description, cta, ig_tags, limit=2100),
        'comment': owner_comment(ans.get('comment'), cta, 'Which story should we tell next? Tell us below.'),
    })
    out.write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding='utf-8')
    (out.parent / 'caption_youtube.txt').write_text(meta['caption_youtube'] + '\n', encoding='utf-8')
    (out.parent / 'caption_instagram.txt').write_text(meta['caption_instagram'] + '\n', encoding='utf-8')
    print(json.dumps({'title': title, 'hashtags': ig_tags}, ensure_ascii=False))


if __name__ == '__main__':
    main()
