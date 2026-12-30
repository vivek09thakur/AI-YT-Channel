#!/usr/bin/env python3
"""Pick the next topic for the NotebookLM short, looking at what was published before.

usage: pick_topic.py --topics pipeline/notebooklm/topics.json [--genre fandom|auto|science|...|pokemon|ben10|mcu] [--used nlm.json]
                     [--told told-nlm.txt] [--provider auto --model X] [--topic "override"] [--feedback notes/nlm.md]

Like pick_story.py / pick_fact.py: the published index (nlm.json from the videos branch, newest first) is shown to an
LLM, which returns one fresh, specific explainer topic. Two kinds of short: a pop-culture one (POP: pokemon, ben10, mcu)
and a science one (physics and everyday mechanics most of the time, technology / ai at most one in five and never right
after one went out: RARE, WEIGHT). --genre says which come up:
  fandom  every short a pop-culture one, a franchise of FANDOM_WEIGHT and never the one that went out last
          (next_fandom). What the workflow uses since 30 Dec 2026, when the channel became a fandom channel.
  auto    the rule until then: science, and a pop-culture short at most one in four, only when none of the three newest
          published entries is pop (next_genre).
  a genre name forces that genre (also past the lane and rare-genre rules).
Neither lane picks the MCU by itself (see FANDOM_WEIGHT): NotebookLM fails to make a video of most MCU topics. --genre
mcu still asks for one.
--feedback is the audience-notes file the Maintain workflow writes from YouTube analytics; it goes
into the prompt as is. --told is the title of every upload on the channel (notes/told-nlm.txt, pipeline/told.py): the
index only knows this workflow's own shorts, and on 20 and 21 Dec 2026 the channel asked "Why Does a Curveball Curve
Sideways?" twice because the first one came from the fact-video workflow. The reply is checked (not a repeat or
near-repeat of anything on the channel, by word overlap and then by an LLM asked whether it is the same question in
other words; sensible length, known genre, lane and rare-genre rules) and retried with the problems listed, up to
--attempts times.

Fallback: when no LLM key is set, or every provider fails, a weighted-random unpublished topic from topics.json is used
(when a genre is exhausted the least recently published topic of that genre is reused), so the workflow never stops on
the topic step. --topic skips all of this.

Writes genre / topic / slug / picked to $GITHUB_OUTPUT (when set) and prints them.
"""
import argparse, json, os, random, re, sys, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from social import title_case  # noqa: E402
from dedupe import confirmed_match, earlier_lines, same_episode_prompt, told_entries  # noqa: E402

SCIENCE = ('science', 'technology', 'ai', 'space', 'physics')
POP = ('pokemon', 'ben10', 'mcu')   # the pop-culture genres (the lanes pick among FANDOM_WEIGHT; the MCU only by hand)
POP_EVERY = 4                       # auto lane: pop culture only when the newest POP_EVERY - 1 published shorts were all science
# The franchises a lane picks by itself, and how often each comes up when there is a choice. From the channel's own
# shorts up to 28 Dec 2026. YouTube views: Pokemon 1014 / 980 / 341, Ben 10 36 / 15 / 3 (the science shorts: a median of
# about 40). Instagram likes up to 18 Dec, the last count there is: Ben 10 80 and 56, Pokemon 14.
# The MCU is not among them, although its shorts were watched (262 / 134 / 55 views): NotebookLM fails to make the
# video. Of the seven runs with an MCU topic up to 30 Dec 2026 five ended in GENERATION_FAILED, each after a second try
# in the same notebook (Thor's hammer three times, Iron Man's suit, Doctor Strange; only Captain America's shield and
# the Hulk went through), and no run with any other topic ever did, Pokemon and Ben 10 included. On 30 Dec, the first
# day of the fandom lane, the first two runs both drew the MCU and both failed. `--genre mcu` by hand still asks for one.
FANDOM_WEIGHT = {'pokemon': 3, 'ben10': 2}
GENRES = [*SCIENCE, *POP]
# how often each science genre should come up when the pick is automatic. From the channel's own numbers: physics / space /
# everyday-body science Shorts (re-entry 1150 views, lightning 916, bike gears 405, soap bubbles 405) against ai /
# technology ones (AI voice clone 3, AI typing 1, wireless charging 14, GPS 22, e-ink 26)
WEIGHT = {'physics': 3, 'space': 3, 'science': 3, 'technology': 1, 'ai': 1}
RARE = ('technology', 'ai')  # at most one of these in five, and never when one just went out
# what a pop-culture topic has to be, per franchise (goes into the prompt when that genre is requested)
POP_RULES = {
    'pokemon': 'Pokemon: a specific, verifiable fact from the games, the anime or the Pokedex lore (a mechanic, an origin, '
               'a design inspiration, a record or a number) that fans wonder about, e.g. "Why Ash\'s Pikachu never evolved"',
    'ben10': 'Ben 10 (the original series, Alien Force, Ultimate Alien, Omniverse or the 2016 reboot): how the Omnitrix or one of '
             'the aliens works, a species and its home world, an origin, a rule of that world, e.g. "How the Omnitrix picks an alien"',
    'mcu': 'the Marvel Cinematic Universe (the films and Disney+ series): how a power, object or rule of that universe works, an '
           'origin, a timeline or production fact, e.g. "Why Thanos needed all six Infinity Stones"',
}
POP_COMMON = ('Only what the official games, films, series or guides actually show or say: no leaks, rumours or fan theories, '
              'nothing released in the last six months, nothing that only matters as a spoiler.')
STOP = {'the', 'a', 'an', 'of', 'in', 'on', 'to', 'and', 'or', 'is', 'are', 'how', 'why', 'what', 'does', 'do', 'did', 'it',
        'its', 'we', 'you', 'your', 'our', 'with', 'for', 'from', 'that', 'this', 'can', 'be', 'have', 'has', 'their', 'them'}
EARLIER = 200   # titles / topics already on the channel that the same-question check is shown
SYSTEM = ('You plan topics for a faceless YouTube Shorts channel of 60-75-second explainers (question hook, clear answer, '
          'one takeaway). Reply with ONE JSON object only, no markdown fences.')
PROMPT = '''Already published (newest first):
{history}

Genres to rotate through: {genres}
{genre}{feedback}Pick the NEXT topic. Rules:
- Never repeat a published topic, and nothing that is only a rephrasing of one.
- Genre mix: physics and the mechanics of everyday things get most of the slots (this channel's best shorts are all
  of that kind: why a spacecraft glows on re-entry, how lightning picks its path, how bike gears trade speed for force);
  space and body science next; technology and ai at most one in five, and only with a visible physical mechanism (no
  software, apps or gadget-feature topics){rare_rule}{genre_rule}.
- One specific, verifiable thing that a curious beginner can fully understand in 60-75 seconds, with a concrete core
  (a mechanism, a number, a comparison) and something to see: a thing moving, breaking, glowing, falling. Evergreen,
  not news; no politics, medical advice or named living people.
- Phrase it as a "Why ..." question most of the time ("How ..." when a why does not fit), in Title Case, such as
  "Why Ice Floats on Water" or "How a GPS Receiver Knows Where You Are": under 70 characters, no quotes, no hashtags,
  no emojis, no trailing punctuation.

Return JSON: {{"genre": "<one of the genres>", "topic": "<the title>",
"why": "<one line on what makes it surprising or useful>"}}
'''
# a pop-culture short: the same frame without the science rules. Its only example titles are the channel's three most
# watched: a title that is not on the channel yet is taken as it stands (a test pick came back as the example).
POP_PROMPT = '''Already published (newest first):
{history}

{feedback}Pick the NEXT topic. This one is a {genre} short: it must be about {rule}. {common}
Rules:
- Never repeat a published topic, and nothing that is only a rephrasing of one. Take a character, creature, power or
  object that has no short yet rather than a second question about one that has.
- A question fans actually ask about ONE well-known character, creature, power or object, named in the topic. The
  official material gives a clear answer to it, and that answer has a concrete core (a mechanism, a rule of that world,
  an origin, a number or a comparison) and something to see (a power in action, a transformation, a device), so that a
  casual fan fully understands it in 60-75 seconds.
- Phrase it as a "Why ..." question most of the time ("How ..." when a why does not fit), in Title Case, under 70
  characters, no quotes, no hashtags, no emojis, no trailing punctuation. This channel's most watched shorts show the
  form (all three are published, so none of them can be the answer): Why Ditto Always Keeps Its Face When Transforming,
  Why Eevee Can Evolve Into So Many Forms, Why Ash's Pikachu Refuses to Evolve Into Raichu.

Return JSON: {{"genre": "{genre}", "topic": "<the title>",
"why": "<one line on what makes fans curious about it>"}}
'''


def slugify(text, limit=40):
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode()
    text = re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')
    return text[:limit].rstrip('-') or 'topic'


def words(text):
    out = set()
    for w in re.findall(r'[a-z0-9]+', text.lower()):
        if w in STOP:
            continue
        # crude stem so "floats" / "floating" / "floated" meet "float"
        for suffix in ('ing', 'ed', 'es', 's'):
            if w.endswith(suffix) and len(w) - len(suffix) >= 3:
                w = w[:-len(suffix)]
                break
        if len(w) > 3 and w.endswith('e'):   # "curve" / "bridge" meet "curves" / "bridges"
            w = w[:-1]
        out.add(w)
    return out


def load_used(path):
    p = Path(path) if path else None
    if not p or not p.exists():
        return []
    try:
        rows = json.loads(p.read_text(encoding='utf-8'))
    except json.JSONDecodeError:
        return []
    return [e for e in rows if isinstance(e, dict)]


def history_lines(used, told=(), limit=40, told_limit=120):
    """This workflow's own shorts (dated, with their genre), then the other titles on the channel (--told)."""
    lines = [f"- {e.get('date', '')} [{e.get('genre', '')}] {e.get('topic') or e.get('title') or e.get('slug', '')}"
             for e in used[:limit]]
    seen = {str(e.get(k) or '').lower() for e in used for k in ('topic', 'title')}
    return lines + [f"- {e['title']}" for e in told if e['title'].lower() not in seen][:told_limit]


def near_repeat(topic, used):
    """The title / topic among `used` that `topic` nearly repeats, or '': 60 % of the meaningful words shared, or the
    shorter of the two (two words or more) contained in the other ("Why Do Bridges Have Gaps in Them?" inside "Why
    bridges have gaps between their road sections")."""
    mine = words(topic)
    if not mine:
        return ''
    for e in used:
        for key in ('topic', 'title'):
            other = words(str(e.get(key) or ''))
            if not other:
                continue
            common, small = len(mine & other), min(len(mine), len(other))
            if common / len(mine | other) >= 0.6 or (small >= 2 and common / small >= 0.75):
                return str(e.get(key))
    return ''


def rare_blocked(used, n=4):
    """True when technology / ai came up in the last n published -> not again now (unless asked for by hand)."""
    return any(str(e.get('genre', '')).lower() in RARE for e in used[:n])


def next_genre(used, rnd=random):
    """The lane rule for an automatic pick: '' = a science short (the LLM / list chooses among SCIENCE), or the pop genre
    to make now. Pop culture only when none of the newest POP_EVERY - 1 published shorts is pop (so at most one in
    POP_EVERY), rotating the franchise so the one that went out last is not repeated. First short ever: science."""
    genres = [str(e.get('genre', '')).lower() for e in used]
    if not genres or any(g in POP for g in genres[:POP_EVERY - 1]):
        return ''
    last_pop = next((g for g in genres if g in POP), None)
    return rnd.choice([g for g in FANDOM_WEIGHT if g != last_pop])


def next_fandom(used, rnd=random):
    """The franchise of the next short in the fandom lane: one of FANDOM_WEIGHT, any but the one that went out last (by
    weight when that leaves more than one). With two franchises they take turns: a Pokemon and a Ben 10 short a day."""
    last_pop = next((g for g in (str(e.get('genre', '')).lower() for e in used) if g in POP), None)
    pool = [g for g in FANDOM_WEIGHT if g != last_pop]
    return rnd.choices(pool, weights=[FANDOM_WEIGHT[g] for g in pool])[0]


def check(ans, used, want_genre, told=()):
    problems = []
    topic = ' '.join(str(ans.get('topic') or '').split())
    if not topic:
        problems.append('missing topic')
    elif len(topic) > 80:
        problems.append('keep the topic under 70 characters')
    elif re.search(r'[#"`$\\{}\[\]]|[\U0001F300-\U0001FAFF]', topic):
        problems.append('plain words only in the topic: no quotes, hashtags, brackets, braces, $, backslashes or emojis')
    elif not title_case(topic):
        problems.append('write the topic in Title Case (capitalise every word except short joining words like a, of, on, the)')
    if topic and slugify(topic) in {e.get('slug', '') for e in used}:
        problems.append(f'"{topic}" was published already')
    elif topic:
        dup = near_repeat(topic, [*used, *told])
        if dup:
            problems.append(f'"{topic}" is too close to "{dup}", which is already on the channel')
    genre = str(ans.get('genre') or '').strip().lower()
    if genre not in GENRES:
        problems.append(f'genre must be one of {", ".join(GENRES)}')
    elif want_genre and genre != want_genre:
        problems.append(f'genre must be {want_genre}')
    elif not want_genre and genre in POP:
        problems.append(f'this one is a science short: genre must be one of {", ".join(SCIENCE)}')
    elif not want_genre and genre in RARE and rare_blocked(used):
        problems.append('technology / ai went out recently and gets few views here: pick physics, space or science')
    return problems


def pick_with_llm(used, want_genre, provider, model, attempts, feedback_file='', told=()):
    try:
        from generate_story import DEFAULT_MODEL, KEY_ENV, call_with_fallback
        from make_meta import parse_answer
        import feedback
    except ImportError as e:
        print(f'LLM picker unavailable ({e}); using topics.json', file=sys.stderr)
        return None
    if not any(os.environ.get(v) for v in KEY_ENV.values()):
        print('no LLM key secret is set; using topics.json', file=sys.stderr)
        return None
    provider = 'gemini' if provider in ('', 'auto') else provider
    model = model or DEFAULT_MODEL.get(provider, '')
    blocked = not want_genre and rare_blocked(used)
    earlier = earlier_lines([*used, *told])[:EARLIER]
    history = '\n'.join(history_lines(used, told)) or '- (nothing yet - this is the first short)'
    notes = feedback.block(feedback_file, 'picking the topic', told=earlier)
    if want_genre in POP:
        prompt = POP_PROMPT.format(history=history, feedback=notes, genre=want_genre, rule=POP_RULES[want_genre], common=POP_COMMON)
    else:
        prompt = PROMPT.format(history=history, genres=', '.join(GENRES if want_genre else SCIENCE),
                               genre=f'Requested genre for this one: {want_genre}\n' if want_genre else '',
                               feedback=notes,
                               rare_rule='; one of them went out recently, so NOT technology or ai this time' if blocked else '',
                               genre_rule=f' (overridden: use {want_genre})' if want_genre else '')
    messages = [{'role': 'user', 'content': prompt}]
    for i in range(1, attempts + 1):
        try:
            text, _usage, p, m = call_with_fallback(provider, model, SYSTEM, messages, 600)
        except SystemExit as e:
            print(f'LLM topic pick failed: {e}', file=sys.stderr)
            return None
        ans = parse_answer(text)
        problems = check(ans, used, want_genre, told) if ans else ['reply was not a JSON object']
        topic = ' '.join(str((ans or {}).get('topic') or '').split()).rstrip('.!?')
        if not problems and earlier:
            # word overlap misses a question asked in other words, so an LLM is asked; its answer only counts when it
            # names a line that is really on the list, and no answer (every LLM down) is no objection
            try:
                reply, *_ = call_with_fallback(provider, model, 'You compare explainer topics. Reply with ONE JSON object only, no markdown fences.',
                                               [{'role': 'user', 'content': same_episode_prompt(topic, earlier, 'question')}], 1000)
                same = confirmed_match(parse_answer(reply), earlier)
            except SystemExit:
                same = ''
            if same:
                problems = [f'"{topic}" asks the same thing as "{same}", which is already on the channel; pick a different subject, not another wording']
        if not problems:
            print(f'topic picked by {p} {m} (attempt {i}); why: {ans.get("why", "")}')
            return {'genre': str(ans['genre']).strip().lower(), 'topic': topic, 'picked': f'llm {p} {m}'}
        print(f'attempt {i}: ' + '; '.join(problems), file=sys.stderr)
        messages += [{'role': 'assistant', 'content': text},
                     {'role': 'user', 'content': 'Fix these and return the full JSON again: ' + '; '.join(problems)}]
    print('LLM gave no usable topic; using topics.json', file=sys.stderr)
    return None


def pick_from_list(topics, used, want_genre, told=()):
    # newest first in the index -> position = recency rank
    used_rank = {}
    for i, e in enumerate(used):
        used_rank.setdefault(e.get('slug', ''), i)
    if want_genre:
        genre = want_genre
    else:
        names = sorted(g for g in topics if g in SCIENCE and not (g in RARE and rare_blocked(used)))
        genre = random.choices(names, weights=[WEIGHT.get(g, 1) for g in names])[0]
    pool = topics[genre]
    fresh = [t for t in pool if slugify(t) not in used_rank and not near_repeat(t, [*used, *told])]
    if fresh:
        topic = random.choice(fresh)
    else:
        topic = max(pool, key=lambda t: used_rank.get(slugify(t), -1))
        print(f'all {genre} topics published already; reusing oldest')
    return {'genre': genre, 'topic': topic, 'picked': 'list topics.json'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topics', required=True)
    ap.add_argument('--genre', default='auto', help='fandom = a franchise every time (what the workflow uses), auto = science with a '
                                                    'franchise at most one in four, or one genre of topics.json')
    ap.add_argument('--used', default='')
    ap.add_argument('--told', action='append', default=[], metavar='FILE',
                    help='titles of every upload on the channel, one per line (repeatable): notes/told-nlm.txt')
    ap.add_argument('--provider', default='auto')
    ap.add_argument('--model', default='')
    ap.add_argument('--topic', default='')
    ap.add_argument('--feedback', default='', help='audience-notes file from the Maintain workflow (notes/nlm.md)')
    ap.add_argument('--attempts', type=int, default=3)
    a = ap.parse_args()

    topics = json.loads(Path(a.topics).read_text(encoding='utf-8'))
    want_genre = a.genre if a.genre in topics else ''
    used = load_used(a.used)
    told = told_entries(a.told)
    print(f'{len(used)} shorts in the index, {len(told)} titles from the channel itself')

    if a.topic.strip():
        out = {'genre': want_genre or 'custom', 'topic': a.topic.strip(), 'picked': 'override'}
    else:
        if not want_genre:
            lane = 'fandom' if a.genre.strip().lower() == 'fandom' else 'auto'
            want_genre = next_fandom(used) if lane == 'fandom' else next_genre(used)
            print(f"lane: {want_genre or 'science'} ({lane}; newest published: {used[0].get('genre', '?') if used else 'nothing yet'})")
        out = (pick_with_llm(used, want_genre, a.provider, a.model, a.attempts, a.feedback, told)
               or pick_from_list(topics, used, want_genre, told))

    out['slug'] = slugify(out['topic'])
    for k in ('genre', 'topic', 'slug', 'picked'):
        print(f'{k}: {out[k]}')
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as f:
            for k in ('genre', 'topic', 'slug', 'picked'):
                f.write(f'{k}={out[k]}\n')


if __name__ == '__main__':
    main()
