#!/usr/bin/env python3
"""Pick the next fact for the stickman reel and write its narration, looking at what was published before.

usage: pick_fact.py --out work [--used site/stickman.json] [--provider auto --model X] [--theme "space"] [--notes "..."]
                    [--feedback notes/stickman.md]

Reads the videos-branch index stickman.json (title / topic / date of every published reel, newest first), asks the LLM for a
fresh surprising fact (rotating through categories) and a 33-48 s narration in the fixed shape
  two intro questions -> the answer -> 2-4 explanation lines -> subscribe / follow line.
The intro speaks to the viewer the way these reels do, "Have you ever wondered ...?" and then "Do you know ...?":
about 7 seconds in which the stickman walks in and asks, before the answer cuts in (with the single "Did you know
...?" the answer came after 3.5 seconds, the stickman barely in frame).
--feedback is the audience-notes file the Maintain workflow writes for this channel (pipeline/feedback.py); it goes into
the prompt so the pick leans to what got views.
Writes <out>/script.txt and <out>/pick.json and puts topic / fact / notes into $GITHUB_OUTPUT.
Exit 1 when no LLM could produce a usable script (nothing to render then).
"""
import argparse, json, os, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'notebooklm'))
import feedback  # noqa: E402
from dedupe import earlier_lines, find_duplicate  # noqa: E402
from generate_story import DEFAULT_MODEL, call_with_fallback  # noqa: E402
from make_meta import parse_answer  # noqa: E402

WORDS = (78, 128)  # ~33-48 s at a brisk pace
INTRO = (5, 18)    # words of each of the two intro questions
# how an intro question may open; the two questions of a reel open differently, and so do the reels of a day
OPENERS = ['Have you ever wondered', 'Ever wondered', 'Do you know', 'Did you know', 'Have you ever noticed', 'Can you guess',
           'What do you think', 'Would you believe']
CATEGORIES = ['space and planets', 'human body', 'animals', 'oceans and weather', 'world geography', 'history',
              'inventions and technology', 'food and everyday things', 'maths and numbers', 'language and words',
              'sports records', 'art, music and movies', 'India (places, records, culture)']
SYSTEM = ('You write 33-48 second "did you know" fact reels for a faceless channel with stick-figure animation. '
          'Reply with ONE JSON object only, no markdown fences.')
PROMPT = '''Already published (newest first):
{history}

Categories to rotate through: {categories}
{theme}{notes}{feedback}
Pick the NEXT fact. Rules:
- Never repeat a published fact or topic, not even asked in different words (the list above is only the newest 30; the whole index is checked). Prefer a category that has not appeared in the last 5 entries.
- ONE surprising, verifiable, true fact with a concrete core (a number, a name, a place, a comparison).
- Write the narration as plain paragraphs separated by blank lines, in exactly this order:
  1. the first intro question, one sentence of {ilo} to {ihi} words ending with "?". It speaks to the viewer and
     opens the subject with something they can picture, named in plain words (e.g. "Have you ever wondered whether
     every planet spins the same way?"), never an abstraction ("the mysteries of history", "the wonders of nature")
  2. the second intro question, one sentence of {ilo} to {ihi} words ending with "?". It narrows to exactly what the
     fact answers (e.g. "Do you know which one spins backwards?")
     The two open differently, each with one of: {openers}. {lately}Both are plain spoken English, the way one
     friend asks another: say each aloud and rewrite it if it does not sound natural. Neither question gives the
     answer, names it or hints at it.
  3. the answer, one short sentence ending with "!" (e.g. "It's Venus!")
  4. two to four explanation lines (one sentence each, present tense, concrete numbers or everyday comparisons)
  5. the closing line: "If you like knowing facts like this, subscribe and follow for more."
- {lo}-{hi} words in total. No hashtags, no emojis, no brackets, no stage directions, no title, no "[pause]".
- Title: under 60 characters, phrased as the question or "Did you know ..." so it is searchable.

Return JSON: {{"topic": "<title>", "category": "<one of the categories>", "question": "<the second intro question, the one the fact answers>",
"fact": "<the answer in 3-8 words>", "script": "<narration>",
"notes": "<one line for the illustrator: the objects, places, numbers and comparisons to draw>"}}
'''


def load_rows(path):
    p = Path(path) if path else None
    if not p or not p.exists():
        return []
    try:
        rows = json.loads(p.read_text(encoding='utf-8'))
    except json.JSONDecodeError:
        return []
    return [e for e in rows if isinstance(e, dict)] if isinstance(rows, list) else []


def load_history(path, limit=30):
    return [f"- {e.get('date', '')} [{e.get('category', '')}] {e.get('title') or e.get('topic') or e.get('slug', '')} -> {e.get('fact') or e.get('answer', '')}"
            for e in load_rows(path)[:limit]]


def opener(sentence):
    """The opener an intro question starts with, '' when it starts with none of them."""
    low = ' '.join(sentence.lower().split())
    return next((o for o in sorted(OPENERS, key=len, reverse=True) if low.startswith(o.lower())), '')


def recent_openers(rows, n=3):
    """How the newest reels opened, newest first, each opener once. A row keeps its first question as 'intro'; rows
    written before that have the hook in 'question'."""
    seen = []
    for e in rows[:n]:
        o = opener(str(e.get('intro') or e.get('question') or ''))
        if o and o not in seen:
            seen.append(o)
    return seen


def intro_problems(first, second):
    """What is wrong with the two intro paragraphs: each is one question of the right length that speaks to the viewer,
    and the second does not open the way the first did."""
    problems = []
    for name, q in (('first', first), ('second', second)):
        n = len(q.split())
        if not q.rstrip().endswith('?') or q.count('?') != 1:
            problems.append(f'the {name} paragraph must be one intro question ending with "?"')
        elif not INTRO[0] <= n <= INTRO[1]:
            problems.append(f'the {name} intro question has {n} words, need {INTRO[0]}-{INTRO[1]}')
        elif not opener(q):
            problems.append(f'the {name} intro question must open with one of: {", ".join(OPENERS)}')
    if not problems and opener(first) == opener(second):
        problems.append(f'both intro questions open with "{opener(first)}"; open the second one differently')
    return problems


def check(ans, rows=()):
    problems = []
    script = str(ans.get('script') or '').strip()
    paras = [p.strip() for p in re.split(r'\n\s*\n', script) if p.strip()]
    n = len(script.split())
    if not (WORDS[0] <= n <= WORDS[1]):
        problems.append(f'script has {n} words, need {WORDS[0]}-{WORDS[1]}')
    if len(paras) < 6:
        problems.append('need 6-8 paragraphs: two intro questions, answer, 2-4 explanation lines, subscribe/follow line')
    else:
        problems += intro_problems(paras[0], paras[1])
        if not paras[2].rstrip().endswith('!'):
            problems.append('the third paragraph must be the answer, one short sentence ending with "!"')
        if not re.search(r'subscribe|follow', paras[-1], re.I):
            problems.append('the last paragraph must ask to subscribe and follow')
    if '#' in script or re.search(r'\[.*?\]|\(.*?\)', script):
        problems.append('no hashtags, brackets or stage directions inside the narration')
    if not str(ans.get('topic') or '').strip():
        problems.append('missing topic')
    elif len(ans['topic']) > 80:
        problems.append('title too long')
    else:
        # the whole index, not just the 30 entries the prompt shows: a near repeat of a title, topic or hook question
        # (60 % of the meaningful words shared, or a short one inside a longer one) is sent back
        dup = find_duplicate(rows, '', ans['topic'], str(ans.get('question') or ''))
        if dup:
            problems.append(f'already published: {dup}; pick a different fact')
    if not str(ans.get('fact') or '').strip():
        problems.append('missing fact')
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--used', default='')
    ap.add_argument('--provider', default='auto')
    ap.add_argument('--model', default='')
    ap.add_argument('--theme', default='', help='force a category / subject, e.g. "space" or "Indian history"')
    ap.add_argument('--notes', default='')
    ap.add_argument('--feedback', default='', help='audience-notes file from the Maintain workflow (notes/stickman.md)')
    ap.add_argument('--attempts', type=int, default=3)
    a = ap.parse_args()

    rows = load_rows(a.used)
    history = load_history(a.used)
    used = recent_openers(rows)
    lately = ('The newest reels opened with ' + ', '.join(f'"{o}"' for o in used) + ': open the first question with another one. ') if used else ''
    provider = 'gemini' if a.provider in ('', 'auto') else a.provider
    model = a.model or DEFAULT_MODEL.get(provider, '')
    prompt = PROMPT.format(history='\n'.join(history) or '- (nothing yet - this is the first fact)',
                           categories=', '.join(CATEGORIES),
                           theme=f'Requested theme for this one: {a.theme}\n' if a.theme else '',
                           notes=f'Extra notes: {a.notes}\n' if a.notes else '',
                           feedback=feedback.block(a.feedback, 'choosing the fact and writing it', told=earlier_lines(rows)), lo=WORDS[0], hi=WORDS[1],
                           ilo=INTRO[0], ihi=INTRO[1], openers=', '.join(f'"{o}"' for o in OPENERS), lately=lately)
    messages = [{'role': 'user', 'content': prompt}]
    ans = {}
    for i in range(1, a.attempts + 1):
        text, _usage, p, m = call_with_fallback(provider, model, SYSTEM, messages, 1500)
        ans = parse_answer(text)
        problems = check(ans, rows) if ans else ['reply was not a JSON object']
        if not problems:
            print(f'fact picked by {p} {m} (attempt {i})')
            break
        print(f'attempt {i}: ' + '; '.join(problems), file=sys.stderr)
        messages += [{'role': 'assistant', 'content': text},
                     {'role': 'user', 'content': 'Fix these and return the full JSON again: ' + '; '.join(problems)}]
    else:
        sys.exit('::error::could not get a usable fact script from the LLM')

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    script = str(ans['script']).strip() + '\n'
    (out / 'script.txt').write_text(script, encoding='utf-8')
    topic = ' '.join(str(ans['topic']).split())
    fact = ' '.join(str(ans['fact']).split())
    notes = ' '.join(str(ans.get('notes') or '').split())
    notes = f"Fact: {fact}. {notes}".strip()
    pick = {'topic': topic, 'category': ans.get('category', ''), 'question': ans.get('question', ''), 'fact': fact,
            'notes': notes, 'words': len(script.split()), 'provider': p, 'model': m, 'previous': len(history)}
    (out / 'pick.json').write_text(json.dumps(pick, indent=1, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(pick, ensure_ascii=False))
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as f:
            f.write(f'topic={topic}\nfact={fact}\nnotes={notes}\n')


if __name__ == '__main__':
    main()
