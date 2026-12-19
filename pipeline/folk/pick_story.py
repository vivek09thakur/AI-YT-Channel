#!/usr/bin/env python3
"""Pick the next folk-art story and write its 35-45 second narration, looking at what is already on the channel.

usage: pick_story.py --out work [--used site/videos.json --used site/mythology.json] [--told site/told.txt]
                     [--provider auto --model X] [--theme "Ramayana"] [--notes "..."] [--feedback notes/story.md]

What is on the channel: the videos-branch indexes (title / topic / date of what the pipelines published lately; --used is
repeatable, the mythology videos go to the same channel) plus --told, the title of every upload on the channel
(notes/told-<group>.txt, pipeline/told.py: the indexes forget after two weeks and never held the manual uploads). In
Dec 2026 fourteen stories went out two or three times within a month, some the morning after the other pipeline told
them, some in other words ("Why Garuda Stole the Amrita" / "... the Nectar of Immortality"). So a pick is refused when it
repeats a line by word overlap (pipeline/dedupe.py) and again when an LLM confirms it is one of those lines told in
other words; the LLM is then asked for another subject.

The story: always a self-contained episode a first-time viewer can follow (never a saga continuation or a numbered
part), from a tradition not covered lately, told in 70-85 words (35-45 seconds with the spoken subscribe line and the
end card). The first sentence is the hook, at most 8 words: on this channel half the viewers of a Short were gone
between second 5 and 10, before a slow opening had made its point. --feedback is the audience-notes file the Maintain
workflow writes from YouTube analytics (what worked lately); it goes into the prompt as is. Writes <out>/script.txt
and <out>/pick.json and puts topic / notes into $GITHUB_OUTPUT. Exit 1 when no LLM could produce a usable script.
"""
import argparse, json, os, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'notebooklm'))
from generate_story import DEFAULT_MODEL, call_with_fallback  # noqa: E402
from make_meta import parse_answer  # noqa: E402
import feedback  # noqa: E402
from dedupe import confirmed_match, earlier_lines, find_duplicate, load_index, same_episode_prompt, told_entries  # noqa: E402

# 35-45 s: this voice takes 0.41 s a word with its pauses, and the spoken subscribe line (7 words) plus the lead-in and
# the 3 s end card add about 6.5 s. Every Short of 45-60 s lost half its viewers by second 16 at the latest.
WORDS = (70, 85)
HOOK_WORDS = 8   # the first sentence, shown as one caption from the first frame and spoken by second 3
HISTORY = 200    # lines of earlier stories shown to the LLM
SLOW_START = re.compile(r'^(once\b|long ago|a long time|in (the|a|an|ancient)\b|on (mount|the)\b|deep (in|within)\b|high (on|in|above)\b|'
                        r'before\b|there (was|is|lived|once)\b|many (years|ages)\b|it (is|was) (said|told)\b)', re.I)
TRADITIONS = ['Ramayana', 'Mahabharata', 'Shiva Purana', 'Devi Bhagavata / Durga', 'Vishnu avatars (Dashavatara)',
              'Krishna and the Bhagavata', 'Ganesha and Kartikeya tales', 'Panchatantra and Jataka fables',
              'Regional folk tales (Bengal, Rajasthan, Kerala, Tamil, Himalayan)', 'Hanuman tales',
              'Rivers, mountains and sacred places (Ganga, Kailash, Varanasi)', 'Festivals and their origin stories']
SYSTEM = ('You are the head writer of a faceless YouTube Shorts channel that tells Indian mythology and folk tales as '
          '35-45 second animated folk-art films. Reply with ONE JSON object only, no markdown fences.')
PROMPT = '''Already on the channel (newest first). None of these may be told again:
{history}

Traditions to rotate through: {traditions}
{theme}{notes}{feedback}
Choose the NEXT story. Rules:
- Every video stands alone. Shorts are shown to people who have never seen the channel, so pick ONE self-contained
  episode with a beginning, a turning point and an ending. Never continue a saga, never write a part / chapter / episode
  number, never assume the viewer saw an earlier video, never end with a teaser for the next one.
- Never repeat a story from the list above, in any wording: the same event, the same question or the same answer is a
  repeat even under a new title ("Why Garuda Stole the Nectar of Immortality" after "Why Garuda Stole the Amrita from the
  Gods" is the same story, and so is the same event seen from another character). Another episode of a character who
  is on the list is fine. Do not use the tradition of the last two stories. Ramayana, Mahabharata and Krishna episodes
  may return about twice as often as the other traditions.
- Prefer the moments people wonder and argue about: a mistake, a curse, a boon, a promise, a hidden reason, a little-known
  detail of a famous event. 2-3 characters, visually strong.
- Write the narration: {lo}-{hi} words, present tense, cinematic, short sentences, no stage directions, no hashtags, no
  title inside it. Separate paragraphs (scenes) with a blank line; 4-5 paragraphs. Use "..." for a pause at most twice,
  never in the first paragraph.
- The first sentence is the hook and decides whether a stranger stays: at most {hook} words, complete in itself, naming
  the main character and the strangest fact of the story as a contradiction or a question, for example "Ravana lifts
  mountains but cannot lift this bow." or "Why would Shiva run from his own devotee?". No scene-setting ("Once", "Long
  ago", "In the kingdom of", "On Mount Kailash"), no introduction of who someone is. The second sentence is already the
  story in motion: who does what.
- Every paragraph moves the story; nothing is described that does not happen. Close with one short line: the answer to
  the hook, as the twist or the moral.
- Title: under 60 characters, a curiosity hook that still names the character and the event, for example
  "Why Rama's arrow could not kill Ravana" or "The one mistake Ravana made on day one". No "Part", "EP", "Chapter",
  hashtags, emojis or ALL CAPS.

Return JSON: {{"topic": "<title>", "tradition": "<one of the traditions>",
"script": "<narration>", "notes": "<one line for the illustrator: characters with their look and colours, key moments>"}}
'''
SERIAL = re.compile(r'\b(ep|episode|part|chapter|pt)\b\.?\s*[0-9ivx]+|\b[0-9]+\s*(st|nd|rd|th)\s+part\b|:\s*part\b', re.I)
TEASER = re.compile(r'\b(next (part|episode|time|video|chapter)|to be continued|stay tuned|in part [0-9ivx]+)\b', re.I)


def history_lines(used, limit=HISTORY):
    """One line per story on the channel, newest first: the dated index entries, then the channel titles the indexes
    no longer hold."""
    seen, out = set(), []
    for e in used:
        title = ' '.join(str(e.get('title') or e.get('topic') or e.get('slug') or '').split())
        if title and title.lower() not in seen:
            seen.add(title.lower())
            out.append(f"- {e['date']} {title}" if e.get('date') else f'- {title}')
    return out[:limit]


def load_used(paths, told=()):
    """Every entry of the given indexes, newest first (the folk-art and the mythology index share one channel), then
    the channel's own upload titles (--told), which carry no date."""
    rows = [e for p in paths for e in load_index(p)]
    return sorted(rows, key=lambda e: str(e.get('date') or ''), reverse=True) + told_entries(told)


def first_sentence(script):
    return re.split(r'(?<=[.!?\u2026])\s+', ' '.join(str(script).split()), maxsplit=1)[0]


def check(ans, used=()):
    problems = []
    script = str(ans.get('script') or '').strip()
    n = len(script.split())
    if not (WORDS[0] <= n <= WORDS[1]):
        problems.append(f'script has {n} words, need {WORDS[0]}-{WORDS[1]}')
    if script.count('\n\n') < 3:
        problems.append('split the narration into 4-5 paragraphs separated by blank lines')
    if '#' in script or re.search(r'\[.*?\]|\(.*?\)', script):
        problems.append('no hashtags, brackets or stage directions inside the narration')
    if TEASER.search(script):
        problems.append('the video stands alone: end with the moral or the twist, not a teaser for a next part')
    hook = first_sentence(script)
    n_hook = len(hook.split())
    if script and (not 4 <= n_hook <= HOOK_WORDS or '...' in hook or '\u2026' in hook):
        problems.append(f'the first sentence is the hook: 4-{HOOK_WORDS} words, one complete sentence without "...", '
                        f'stating the strangest fact of the story (it has {n_hook} words: "{hook[:80]}")')
    elif SLOW_START.match(hook):
        problems.append(f'the first sentence sets a scene ("{hook[:60]}"); open with the contradiction or the question itself, naming the main character')
    topic = ' '.join(str(ans.get('topic') or '').split())
    if not topic:
        problems.append('missing topic')
    else:
        if len(topic) > 70:
            problems.append('title too long, keep it under 60 characters')
        if '#' in topic or SERIAL.search(topic):
            problems.append('title must not carry a part / episode / chapter number or hashtags; every video stands alone')
        dup = find_duplicate(used, topic, topic)
        if dup:
            problems.append(f'already on the channel: {dup}; choose a different subject')
    return problems


def retold(topic, used, provider, model):
    """The line on the channel that `topic` retells in other words, or ''. Word overlap misses synonyms and a change of
    viewpoint, so an LLM is asked; its answer only counts when it names a line that is really on the list. No answer
    (every LLM down) is no objection: the word check has passed by then."""
    earlier = earlier_lines(used)[:HISTORY]
    if not earlier:
        return ''
    try:
        text, *_ = call_with_fallback(provider, model, 'You compare story subjects. Reply with ONE JSON object only, no markdown fences.',
                                      [{'role': 'user', 'content': same_episode_prompt(topic, earlier)}], 1000)
    except SystemExit:
        return ''
    return confirmed_match(parse_answer(text), earlier)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--used', action='append', default=[], metavar='INDEX',
                    help='published-video index to avoid (repeatable: videos.json and mythology.json share the channel)')
    ap.add_argument('--told', action='append', default=[], metavar='FILE',
                    help='titles of every upload on the channel, one per line (repeatable): notes/told-<group>.txt')
    ap.add_argument('--provider', default='auto')
    ap.add_argument('--model', default='')
    ap.add_argument('--theme', default='', help='steer the pick toward a tradition or a subject, e.g. "Ramayana" or "Hanuman"')
    ap.add_argument('--notes', default='')
    ap.add_argument('--feedback', default='', help='audience-notes file from the Maintain workflow (notes/story.md)')
    ap.add_argument('--attempts', type=int, default=6)
    a = ap.parse_args()

    used = load_used(a.used, a.told)
    history = history_lines(used)
    print(f'{len(history)} stories already on the channel ({len(told_entries(a.told))} titles from the channel itself)')
    provider = 'gemini' if a.provider in ('', 'auto') else a.provider
    model = a.model or DEFAULT_MODEL.get(provider, '')
    prompt = PROMPT.format(history='\n'.join(history) or '- (nothing yet - this is the first story)',
                           traditions=', '.join(TRADITIONS),
                           theme=f'Requested theme for this one: {a.theme}\n' if a.theme else '',
                           notes=f'Extra notes: {a.notes}\n' if a.notes else '',
                           feedback=feedback.block(a.feedback, 'choosing the story and writing it'),
                           lo=WORDS[0], hi=WORDS[1], hook=HOOK_WORDS)
    messages = [{'role': 'user', 'content': prompt}]
    ans = {}
    for i in range(1, a.attempts + 1):
        text, _usage, p, m = call_with_fallback(provider, model, SYSTEM, messages, 2500)
        ans = parse_answer(text)
        problems = check(ans, used) if ans else ['reply was not a JSON object']
        if not problems:
            same = retold(' '.join(str(ans['topic']).split()), used, provider, model)
            if same:
                problems = [f'already on the channel: this is the story of "{same}" told in other words; choose a different story, not another title for it']
        if not problems:
            print(f'story picked by {p} {m} (attempt {i})')
            break
        print(f'attempt {i}: ' + '; '.join(problems), file=sys.stderr)
        messages += [{'role': 'assistant', 'content': text},
                     {'role': 'user', 'content': 'Fix these and return the full JSON again: ' + '; '.join(problems)}]
    else:
        sys.exit('::error::could not get a usable story script from the LLM')

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    script = str(ans['script']).strip() + '\n'
    (out / 'script.txt').write_text(script, encoding='utf-8')
    topic = ' '.join(str(ans['topic']).split())
    notes = ' '.join(str(ans.get('notes') or '').split())
    pick = {'topic': topic, 'tradition': ans.get('tradition', ''), 'notes': notes,
            'words': len(script.split()), 'provider': p, 'model': m, 'previous': len(history)}
    (out / 'pick.json').write_text(json.dumps(pick, indent=1, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(pick, ensure_ascii=False))
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as f:
            f.write(f'topic={topic}\nnotes={notes}\n')


if __name__ == '__main__':
    main()
