#!/usr/bin/env python3
"""Pick the next folk-art story and write its 55-60 second narration, looking at what is already on the channel.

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
part), from a tradition not covered lately, told in 135-155 words (55-60 seconds with the spoken subscribe line and
the end card). What it tells and how it opens follow a comparison made on 21 Dec 2026 with 25 channels that tell the
same stories in the same flat animation. Thirteen of them typically pass 10,000 views a Short, some within weeks of
their first upload, while this channel stayed near 1,000 on every one. Their title wording made no difference (1,314
Shorts: no pattern moved views by more than 1.2x). What they share, and this channel did not have:
  - room for a story: 134-488 words in 49-177 seconds, where ours had 70-85 words in 35-45 seconds;
  - an opening that states one complete, impossible-sounding claim in its first 12-26 words (a fact and the twist on
    it), where ours asked "Why ...?" in 8 words;
  - a fact the viewer has not heard about a figure the viewer loves, where ours retold the famous episode as known.
So the picker asks for that, keeps three titles in a row from starting with the same word (all 31 titles of December
began with "Why") and writes the headline of the first frame ("card"). A lesser-known fact is where a model invents:
the first script written this way opened on "a demon demanded to fuse his body with Shiva, and the god agreed", which
no Purana tells. So the script names its source, and a script that passes every other check is read once more by the
LLM as a reader of that source; what it finds unfounded goes back to the writer. That reader is a model too: it
catches a bent story, it does not replace someone who knows the texts. When the attempts run out on its objections
alone, the script with the fewest goes out with a `Story source` warning on the run, so the check cannot cost the
day's video. --feedback is the audience-notes file the Maintain workflow writes from YouTube
analytics (what worked lately); it goes into the prompt as is. Writes <out>/script.txt and <out>/pick.json and puts
topic / notes / card into $GITHUB_OUTPUT. Exit 1 when no LLM could produce a usable script.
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

# 55-60 s: at the workflow's --rate +10% this voice speaks about three words a second and rests 0.4 s after a sentence;
# the spoken subscribe line (7 words) comes on top (145 words in 8 long sentences made 54 s).
WORDS = (135, 155)
SENTENCE = 13        # words a sentence may have on average: the script is spoken, a breath after every thought
OPENING = (12, 26)   # words of the opening claim: the first sentence, or the first two when the first is shorter
CARD = (2, 6)        # words of the headline the renderer shows on the first frame (folk2d/overlay.py)
CARD_CHARS = 36
RUN = 2              # this many titles in a row may start with the same word
HISTORY = 200    # lines of earlier stories shown to the LLM
SLOW_START = re.compile(r'^(once\b|long ago|a long time|in (the|a|an|ancient)\b|on (mount|the)\b|deep (in|within)\b|high (on|in|above)\b|'
                        r'before\b|there (was|is|lived|once)\b|many (years|ages)\b|it (is|was) (said|told)\b)', re.I)
TRADITIONS = ['Ramayana', 'Mahabharata', 'Shiva Purana', 'Devi Bhagavata / Durga', 'Vishnu avatars (Dashavatara)',
              'Krishna and the Bhagavata', 'Ganesha and Kartikeya tales', 'Panchatantra and Jataka fables',
              'Regional folk tales (Bengal, Rajasthan, Kerala, Tamil, Himalayan)', 'Hanuman tales',
              'Rivers, mountains and sacred places (Ganga, Kailash, Varanasi)', 'Festivals and their origin stories']
SYSTEM = ('You are the head writer of a faceless YouTube Shorts channel that tells Indian mythology and folk tales as '
          '55-60 second animated folk-art films. Reply with ONE JSON object only, no markdown fences.')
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
  is on the list is fine. Do not use the tradition of the last two stories. Stories of Krishna, of Vishnu and his
  avatars, of Rama, Hanuman and Shiva may return about twice as often as the other traditions: on channels like this
  one they are watched 1.2 to 1.7 times as much as the rest.
- The viewer grew up with these stories and swipes away from one that is told the way everybody knows it (Bhishma on
  the bed of arrows, Vamana's three steps, Draupadi's laughter). Tell what most people have NOT heard about a figure
  they love: a lesser-known episode, a detail the television serials leave out, what an old text tells differently
  from the popular version, the story behind a custom, a temple or a festival people keep today. 2-3 characters,
  visually strong.
- Tell only what a source really tells and name it in "source" (Valmiki Ramayana, Mahabharata Vana Parva, Shiva
  Purana, a Bengali folk telling ...). When the telling is regional or later than the epic, say so in the narration in
  a few words ("a Tamil telling says", "in the Krittivasi Ramayana"). Never invent a fact, a verse or a number; when
  you are not sure a detail is in the source, leave it out.
- Write the narration: {lo}-{hi} words, present tense, spoken the way a good storyteller talks to a friend: plain
  sentences of 6 to 12 words, two or three to a paragraph, never one long sentence that carries a whole scene. Concrete
  things, names and numbers, no ornate adjectives ("terrifying strength", "divine grace"), no stage directions, no
  hashtags, no title inside it. Separate paragraphs (scenes) with a blank line; 6-8 paragraphs. Use "..." for a pause
  at most twice, never in the first paragraph.
- The opening decides whether a stranger stays. It is ONE claim that sounds impossible, said completely in the first
  {olo}-{ohi} words (one sentence, or two short ones): a fact about the main character and the twist that contradicts
  what the viewer expects, for example "Hanuman never married, yet one day his own son stood at a gate and would not
  let him pass." or "Lakshmana does not sleep for fourteen years. Someone else sleeps every one of those nights for
  him.". The claim is literally true in the source: something that happens in the story exactly as it is told.
  Choose a story whose real facts are surprising; never bend a story or add a wish, a deal or an ending to make it
  sound surprising. It is a statement, not a question, and it does not hide the fact behind a teaser. No scene-setting ("Once",
  "Long ago", "In the kingdom of", "On Mount Kailash"), no introduction of who someone is. The sentence after it is
  already the story in motion: who does what.
- Every paragraph moves the story and leaves something the viewer wants answered; nothing is described that does not
  happen. The last paragraph answers the opening claim, as the twist or the meaning, in one or two short sentences.
- Title: under 60 characters, naming the character and the strange fact. Change its form from video to video: a
  statement ("Hanuman Had a Son He Never Knew"), a contradiction ("The Demon Shiva Could Not Refuse"), a number ("The
  14 Years Lakshmana Never Slept"), a question ("Who Fed Four Million Soldiers at Kurukshetra?"). Never start it with
  the first word of the {run} newest titles on the list above when those start alike. No "Part", "EP", "Chapter",
  hashtags, emojis or ALL CAPS.
- Card: the claim as a headline of {clo}-{chi} words for the first frame of the video, at most {cchars} characters, for
  example "Hanuman had a son" or "The god who is in debt".

Return JSON: {{"topic": "<title>", "card": "<headline>", "tradition": "<one of the traditions>",
"source": "<the text or tradition this telling comes from>",
"script": "<narration>", "notes": "<one line for the illustrator: characters with their look and colours, key moments>"}}
'''
VERIFY_SYSTEM = ('You are a careful reader of the Hindu epics, the Puranas and the folk traditions of India. '
                 'Reply with ONE JSON object only, no markdown fences.')
VERIFY = '''A script for a short video says it retells this source: {source}

Title: {topic}
Headline shown on the first frame: {card}
Narration:
{script}

Check it against what that source, or the tradition it names, really tells. A retelling may shorten and may use simple
words. It may not change who did what, invent an event, a wish, a deal, a boon, a number or an ending, or state as fact
what no telling says. Look hardest at the title, the first sentence and the headline: they were written to sound
surprising, and each must be true as it stands (a title that has the dog refuse heaven is wrong when the king did).

Return JSON: {{"faithful": true or false, "wrong": ["<one line for each statement the source does not tell: the words of
the script or the headline, then what the source tells instead>"]}}
When you do not know the source well enough to judge, return {{"faithful": true, "wrong": []}}.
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


def opening(script):
    """The opening claim: the first sentence, or the first two when the first alone is too short to carry a fact and
    its twist ("Lakshmana does not sleep for fourteen years. Someone else sleeps every one of those nights for him.")."""
    parts = re.split(r'(?<=[.!?\u2026])\s+', ' '.join(str(script).split()), maxsplit=2)
    return ' '.join(parts[:2]) if len(parts[0].split()) < OPENING[0] and len(parts) > 1 else parts[0]


def opener(title):
    """The word a title starts with, lower case without punctuation."""
    return re.sub(r'[^a-z0-9]', '', (str(title).split() or [''])[0].lower())


def worn_opener(topic, used, run=RUN):
    """The word `topic` starts with when the `run` newest titles on the channel start with it too, else ''."""
    recent = [str(e.get('title') or e.get('topic') or '') for e in used if e.get('date')][:run]
    word = opener(topic)
    return word if word and len(recent) == run and all(opener(t) == word for t in recent) else ''


def card_for(ans, topic):
    """The headline of the first frame: the model's card when it is a short one, else the title without its end mark."""
    card = ' '.join(str(ans.get('card') or '').split()).strip(' .!"')
    return card if CARD[0] <= len(card.split()) <= CARD[1] and len(card) <= CARD_CHARS else topic.rstrip(' .!')


def check(ans, used=()):
    problems = []
    script = str(ans.get('script') or '').strip()
    n = len(script.split())
    if not (WORDS[0] <= n <= WORDS[1]):
        problems.append(f'script has {n} words, need {WORDS[0]}-{WORDS[1]}')
    if script.count('\n\n') < 5:
        problems.append('split the narration into 6-8 paragraphs separated by blank lines')
    sentences = [s for s in re.split(r'(?<=[.!?\u2026])\s+', ' '.join(script.split())) if s]
    if sentences and n / len(sentences) > SENTENCE:
        problems.append(f'the sentences average {n / len(sentences):.0f} words; this is spoken: say it in plain sentences of 6 to 12 words, '
                        'two or three to a paragraph, never one long sentence for a whole scene')
    if '#' in script or re.search(r'\[.*?\]|\(.*?\)', script):
        problems.append('no hashtags, brackets or stage directions inside the narration')
    if TEASER.search(script):
        problems.append('the video stands alone: end with the moral or the twist, not a teaser for a next part')
    claim = opening(script)
    n_claim = len(claim.split())
    if script and (not OPENING[0] <= n_claim <= OPENING[1] or '...' in claim or '\u2026' in claim):
        problems.append(f'the opening claim takes the first {OPENING[0]}-{OPENING[1]} words, one sentence or two short ones without "...": '
                        f'a fact about the main character and the twist on it (it has {n_claim} words: "{claim[:120]}")')
    elif SLOW_START.match(claim):
        problems.append(f'the opening sets a scene ("{claim[:60]}"); open with the impossible-sounding fact itself, naming the main character')
    elif first_sentence(script).endswith('?'):
        problems.append(f'the opening asks a question ("{first_sentence(script)[:80]}"); state the fact and its twist instead, the viewer stays for a claim')
    if not str(ans.get('source') or '').strip():
        problems.append('name the "source": the text or tradition this telling really comes from')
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
        worn = worn_opener(topic, used)
        if worn:
            problems.append(f'the {RUN} newest titles on the channel also start with "{worn.capitalize()}"; give this title another form '
                            '(a statement, a contradiction, a number), keeping the character and the strange fact in it')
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


def unfounded(ans, provider, model):
    """What the script states that its source does not tell: one line each, [] when the reader finds nothing. No
    answer (every LLM down) and an answer without a list are no objection: the script has passed every other check."""
    prompt = VERIFY.format(source=' '.join(str(ans.get('source') or '').split()), topic=' '.join(str(ans.get('topic') or '').split()),
                           card=card_for(ans, ' '.join(str(ans.get('topic') or '').split())), script=str(ans.get('script') or '').strip())
    try:
        text, *_ = call_with_fallback(provider, model, VERIFY_SYSTEM, [{'role': 'user', 'content': prompt}], 1500)
    except SystemExit:
        return []
    res = parse_answer(text)
    wrong = res.get('wrong') if isinstance(res, dict) else None
    if not isinstance(wrong, list) or res.get('faithful') is True:
        return []
    return [' '.join(str(w).split())[:300] for w in wrong if str(w).strip()][:5]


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
    ap.add_argument('--attempts', type=int, default=8)   # the first two often go on length and sentences, the next on the reader's objections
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
                           lo=WORDS[0], hi=WORDS[1], olo=OPENING[0], ohi=OPENING[1], run=RUN, clo=CARD[0], chi=CARD[1], cchars=CARD_CHARS)
    messages = [{'role': 'user', 'content': prompt}]
    ans = {}
    kept = None   # (objections, answer, provider, model): the script the reader of the source objected to least
    for i in range(1, a.attempts + 1):
        text, _usage, p, m = call_with_fallback(provider, model, SYSTEM, messages, 2500)
        ans = parse_answer(text)
        problems = check(ans, used) if ans else ['reply was not a JSON object']
        if not problems:
            same = retold(' '.join(str(ans['topic']).split()), used, provider, model)
            if same:
                problems = [f'already on the channel: this is the story of "{same}" told in other words; choose a different story, not another title for it']
        if not problems:
            wrong = unfounded(ans, provider, model)
            if wrong:
                if kept is None or len(wrong) < len(kept[0]):
                    kept = (wrong, ans, p, m)
                problems = ['a reader of the source finds statements in the script that the source does not tell: ' + ' | '.join(wrong) +
                            '. Rewrite the opening, the headline and those lines so that every statement is one the source really tells; '
                            'when the real story is not surprising enough, choose another story']
        if not problems:
            print(f'story picked by {p} {m} (attempt {i})')
            break
        print(f'attempt {i}: ' + '; '.join(problems), file=sys.stderr)
        messages += [{'role': 'assistant', 'content': text},
                     {'role': 'user', 'content': 'Fix these and return the full JSON again: ' + '; '.join(problems)}]
    else:
        if not kept:
            sys.exit('::error::could not get a usable story script from the LLM')
        wrong, ans, p, m = kept
        print('::warning title=Story source::the reader of the source still objects to this script (it goes out, the other attempts were no better): '
              + ' | '.join(wrong)[:900], flush=True)

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    script = str(ans['script']).strip() + '\n'
    (out / 'script.txt').write_text(script, encoding='utf-8')
    topic = ' '.join(str(ans['topic']).split())
    notes = ' '.join(str(ans.get('notes') or '').split())
    card = card_for(ans, topic)
    pick = {'topic': topic, 'card': card, 'tradition': ans.get('tradition', ''), 'source': ' '.join(str(ans.get('source') or '').split()), 'notes': notes,
            'words': len(script.split()), 'provider': p, 'model': m, 'previous': len(history)}
    (out / 'pick.json').write_text(json.dumps(pick, indent=1, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(pick, ensure_ascii=False))
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as f:
            f.write(f'topic={topic}\nnotes={notes}\ncard={card}\n')


if __name__ == '__main__':
    main()
