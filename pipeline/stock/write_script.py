#!/usr/bin/env python3
"""Write the narration, the stock-footage search terms and the upload metadata for one fact reel (LLM).

usage: write_script.py --topic "Why ice floats on water" --genre science --cta "..." --out work
                       [--provider auto --model X] [--words 130] [--attempts 3]

Same LLM chain as the story workflow (pipeline/generate_story.py: provider=auto tries gemini, mistral, cerebras ...
and falls back across keys). The model returns one JSON object; the reply is checked (length, hook question first,
CTA last, usable search terms) and retried with the problems listed. Writes into --out:
  script.txt   the narration MoneyPrinterTurbo turns into voice + word-by-word subtitles (--video-script)
  terms.txt    one stock-video search phrase per line (--video-terms)
  ask.json     {"answer": "<json>"} with title / description / hashtags, in the shape make_meta.py --ask reads
  script.json  everything above plus provider, model and token usage
Exit 1 when no usable script came back after --attempts tries (the next 30-minute slot retries).
"""
import argparse, json, os, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'notebooklm'))

HOOK_WORDS = ('have you', 'what if', 'why', 'how', 'did you know', 'ever wonder', 'what', 'can', 'is', 'do', 'does', 'imagine')
SYSTEM = ('You write narration for a faceless YouTube Shorts / Instagram Reels channel that explains science and '
          'technology over stock footage. Reply with ONE JSON object only, no markdown fences, no commentary.')
PROMPT = '''Topic: {topic}
Genre: {genre}

Write the reel. Return JSON with exactly these keys:

"script": the spoken narration, about {words} words ({lo} to {hi}), plain spoken English for a curious beginner.
  - Sentence 1 is a short hook QUESTION about the topic (for example "Have you ever wondered ..." or "Why does ...").
    Never start with a statement or the title.
  - Then answer it step by step, one idea per sentence, with one concrete example, number or comparison.
  - Then a one-line takeaway.
  - The LAST sentence must be exactly this call to action, word for word: "{cta}"
  - Short sentences (the subtitles show one word at a time). No headings, bullet points, stage directions, emojis,
    quotes, brackets or hashtags. Plain ASCII punctuation. No politics, medical advice or named living people.
"terms": 8 to 10 English search phrases for a stock-video library, in the order the script needs them. Each is 1 to 3
  words naming something a camera can film (for example "ocean waves", "city traffic night", "scientist microscope").
  No abstract nouns, no brand or person names, no duplicates.
"title": a YouTube Shorts title phrased as a question, at most 60 characters, no emojis or hashtags.
"description": two sentences on what the viewer learns, followed by this exact sentence: "Subscribe and follow us for more."
"hashtags": array of 12 lowercase single-word tags without #, most relevant first.
'''


def word_count(text):
    return len(re.findall(r"[A-Za-z0-9']+", text))


def clean_term(t):
    t = re.sub(r'[^A-Za-z0-9 ]+', ' ', str(t)).strip().lower()
    return ' '.join(t.split())


def check(ans, lo, hi, cta):
    problems = []
    script = ' '.join(str(ans.get('script') or '').split())
    n = word_count(script)
    if not script:
        problems.append('missing script')
    elif n < lo or n > hi:
        problems.append(f'script has {n} words, keep it between {lo} and {hi}')
    if script:
        first = re.split(r'(?<=[.!?])\s+', script, 1)[0]
        if not first.rstrip().endswith('?') or not first.lower().startswith(HOOK_WORDS):
            problems.append('the first sentence must be a short hook question ending with ?')
        if re.search(r'[#*_\[\]{}<>]|[\U0001F300-\U0001FAFF]', script):
            problems.append('plain spoken text only in the script: no markdown, brackets, hashtags or emojis')
        if 'subscrib' not in script[-240:].lower():
            problems.append(f'end the script with this exact sentence: "{cta}"')
    terms = [clean_term(t) for t in (ans.get('terms') or []) if clean_term(t)]
    terms = [t for i, t in enumerate(terms) if t not in terms[:i]]
    if len(terms) < 6:
        problems.append('give 8 to 10 distinct search terms')
    if any(len(t.split()) > 4 for t in terms):
        problems.append('each search term is 1 to 3 words')
    title = ' '.join(str(ans.get('title') or '').split())
    if not title:
        problems.append('missing title')
    elif len(title) > 72:
        problems.append('title at most 60 characters')
    if not str(ans.get('description') or '').strip():
        problems.append('missing description')
    tags = ans.get('hashtags') or []
    if not isinstance(tags, list) or len(tags) < 6:
        problems.append('hashtags must be an array of 12 single words')
    return problems, {'script': script, 'terms': terms[:10], 'title': title.rstrip('.'),
                      'description': str(ans.get('description') or '').strip(), 'hashtags': tags}


def ensure_cta(script, cta):
    """The spoken CTA must be the literal line (the captions repeat it); replace a paraphrased last sentence."""
    if not cta:
        return script
    sentences = re.split(r'(?<=[.!?])\s+', script)
    if sentences and 'subscrib' in sentences[-1].lower() and sentences[-1].strip() != cta:
        sentences[-1] = cta
        return ' '.join(sentences)
    if 'subscrib' not in script.lower():
        return script.rstrip() + ' ' + cta
    return script


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topic', required=True)
    ap.add_argument('--genre', default='')
    ap.add_argument('--cta', default='')
    ap.add_argument('--out', required=True)
    ap.add_argument('--provider', default='auto')
    ap.add_argument('--model', default='')
    ap.add_argument('--words', type=int, default=130, help='target narration length (about 55 s at reel pace)')
    ap.add_argument('--attempts', type=int, default=3)
    a = ap.parse_args()

    from generate_story import DEFAULT_MODEL, KEY_ENV, call_with_fallback
    from make_meta import parse_answer
    if not any(os.environ.get(v) for v in KEY_ENV.values()):
        sys.exit('::error::no LLM key secret is set (GEMINI_API_KEY, MISTRAL_API_KEY, ...) - the reel needs one to write the script')
    provider = 'gemini' if a.provider in ('', 'auto') else a.provider
    model = a.model or DEFAULT_MODEL.get(provider, '')
    lo, hi = int(a.words * 0.75), int(a.words * 1.35)
    cta = ' '.join(a.cta.split())
    prompt = PROMPT.format(topic=a.topic, genre=a.genre or 'general', words=a.words, lo=lo, hi=hi, cta=cta)
    messages = [{'role': 'user', 'content': prompt}]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    for i in range(1, a.attempts + 1):
        text, usage, p, m = call_with_fallback(provider, model, SYSTEM, messages, 1500)
        ans = parse_answer(text)
        problems, got = check(ans, lo, hi, cta) if ans else (['reply was not a JSON object'], {})
        if not problems:
            got['script'] = ensure_cta(got['script'], cta)
            (out / 'script.txt').write_text(got['script'] + '\n', encoding='utf-8')
            (out / 'terms.txt').write_text('\n'.join(got['terms']) + '\n', encoding='utf-8')
            meta = {k: got[k] for k in ('title', 'description', 'hashtags')}
            (out / 'ask.json').write_text(json.dumps({'answer': json.dumps(meta, ensure_ascii=False)}, ensure_ascii=False), encoding='utf-8')
            (out / 'script.json').write_text(json.dumps({**got, 'topic': a.topic, 'genre': a.genre, 'cta': cta, 'provider': p,
                                                         'model': m, 'usage': usage, 'attempt': i}, indent=1, ensure_ascii=False), encoding='utf-8')
            print(f'script by {p} {m} (attempt {i}): {word_count(got["script"])} words, {len(got["terms"])} terms')
            print(f'title: {got["title"]}')
            print('terms: ' + ', '.join(got['terms']))
            print('--- script ---'); print(got['script'])
            return
        print(f'attempt {i}: ' + '; '.join(problems), file=sys.stderr)
        messages += [{'role': 'assistant', 'content': text},
                     {'role': 'user', 'content': 'Fix these and return the full JSON again: ' + '; '.join(problems)}]
    sys.exit(f'::error::no usable script after {a.attempts} attempts')


if __name__ == '__main__':
    main()
