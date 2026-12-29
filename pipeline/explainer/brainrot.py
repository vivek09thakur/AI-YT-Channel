#!/usr/bin/env python3
"""brainrot.py: the brainrot lane of the fact reel (make_video.py --genre brainrot).

A brainrot reel is not an explainer. It is a 30 to 40 second cartoon in which a made-up hero tells an absurd little
story in rhyme and chants a nonsense catchword over a beat, the way the meme songs do that the lane is modelled on. The
picture is the low-poly stage as it is; what is different is what is said, how it sounds and what the page posts:

    premise()       what to post: Meta AI invents the hero (a name, a catchword, a look, one silly power) and the story
                    in one sentence. What kind of hero he is, what he carries, what his catchword does and the shape of
                    the story are each the next of a list in turn, so two days are never alike, and a name or a catchword
                    that was used before, or that belongs to an existing meme, game or brand, is sent back.
    phase_script()  the narration: seven couplets in the first person, short lines with a bounce, the catchword shouted
                    three times in the middle and at the end, 80 to 110 words. Same shape as an explainer script (scenes with narration
                    and visual_intent), so the stage plan, the captions and meta.json are made from it as before.
    make_voice()    the sound: every line is spoken on its own and starts on a beat of the reel's own beat (beat.py), a
                    chant of the catchword falls on beat after beat, the scenes cut on those beats, the music gives way
                    under the voice and hits on every shouted catchword.
                    It writes audio/voice.wav with the music in it and timing.json in the shape make_video.make_voice
                    writes, so both renderers take it as they take a plain voice.
    stage_note()    what the stage director is told on top of the contract: who the hero is, and what the catchword does.

Everything in a reel is made up for it. Nothing is taken from an existing video, song or character.
"""
import json, math, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import speech  # noqa: E402

RATE = '+12%'        # a chant is quicker than an explanation
GAP = 0.08           # seconds of air after a line before the next one may start
TAIL = 1.25          # seconds the last hit rings out, and the hero waves
LINES = 2            # a scene is a couplet
SYSTEM = ('You write for a page of original "brainrot" cartoons: 30 to 40 second low-poly 3D animations (blocky toy-like '
          'figures, the look of a PlayStation 1 game) in which a made-up hero tells an absurd little story in rhyme and '
          'chants a nonsense catchword over a beat, the way meme songs do. Silly, fast and harmless: nothing violent beyond '
          'cartoon slapstick, nothing rude, sexual, political, religious or about real people. Everything is invented for '
          'this page: no existing character, brand, game, film, song or meme, and no line from one. You answer a tool, '
          'not a person: return one JSON object and nothing else.')
# the story of the day: one of these in turn (the number of brainrot reels so far decides), so two days are never alike
SHAPES = [
    ('outcast', 'nobody lets the hero join in (a game, a party, a team); alone, he shouts his catchword and his silly power does '
                'something nobody expected; in the end everybody copies him'),
    ('job', 'the hero gets an ordinary job (pizza delivery, school bus driver, lifeguard, zoo keeper, barber ...) and his catchword '
            'ruins it more with every try, until the mess is exactly what saves the day'),
    ('rival', 'a show-off rival laughs at the hero; they face each other and the catchword turns the rival\'s own trick against '
              'him; the twist: they end up as a team'),
    ('monster', 'something huge and silly comes to town and the serious heroes fail one after another; the catchword works in a way '
                'that makes no sense; the twist: the monster only wanted to shout it too'),
    ('origin', 'how the hero got his catchword: an everyday accident (a sneeze, a vending machine, a falling star), the first time '
               'it went wrong, the first time it went right, and why he cannot stop'),
    ('quest', 'the hero has lost one small thing (his hat, his sandwich, his left shoe) and shouts his catchword at everything in his '
              'way through three places; he finds it where it was all along'),
]
# The hero of the day is drawn from these three lists as well, each in a stride of its own (mix_for), so that who he is,
# what he carries and what his catchword does are all different from the day before. Left to itself Meta AI gave two
# heroes in a row a mushroom on the head and the power to make things bounce like jelly.
KINDS = ['a robot', 'a boy', 'a round ball of a creature with its face on its body', 'a bird', 'a girl', 'a blob', 'a four-legged animal',
         'a ghost', 'an upright two-legged creature', 'a fish that floats in the air', 'a bug', 'a snake']
ITEMS = ['clock', 'crown', 'egg', 'rocket', 'bowl', 'key', 'trophy', 'book', 'potion', 'flag', 'star', 'coin', 'shield', 'phone', 'crystal',
         'mirror', 'ring', 'heart', 'apple', 'hammer', 'bone', 'mushroom', 'cube', 'helmet']     # every one a prop the stage has
POWERS = ['everybody near him falls asleep on the spot', 'things grow as big as a house', 'things shrink to the size of a coin',
          'things float up into the air', 'things spin like tops', 'things melt flat into the ground', 'things fall from the sky',
          'things pop into stars', 'things turn into something else', 'everybody starts to dance', 'things vanish and pop up somewhere else',
          'things start to glow', 'everybody jumps as high as a house', 'things shake until they fall over']
STRIDE = {'kind': 5, 'item': 7, 'power': 5}   # no common factor with the length of its list: every entry comes up before one comes twice
# what belongs to somebody else and is not said in a rhyme at all: games, brands, characters, the memes the lane is modelled on
BRANDS = {'huss', 'skibidi', 'tralalero', 'tralala', 'bombardiro', 'crocodilo', 'sahur', 'lirili', 'larila', 'patapim', 'chimpanzini',
          'bananini', 'roblox', 'lego', 'minecraft', 'fortnite', 'pokemon', 'pikachu', 'mario', 'sonic', 'shrek', 'minion', 'minions',
          'grimace', 'amogus', 'disney', 'marvel', 'nintendo'}
# not a name or a catchword of ours: those, the slang words that are memes of their own, and the examples the prompt gives
# (a model handed an example that is a valid answer returns the example)
TAKEN = BRANDS | {'tung', 'cappuccino', 'assassino', 'sigma', 'rizz', 'gyatt', 'ohio', 'fanum', 'bonk', 'yeet', 'bruh', 'sus', 'uwu',
                  'pog', 'dab', 'swag', 'yolo', 'zoop', 'zoopy', 'glorp', 'glorpo', 'blam', 'wubba', 'splot'}
# not on a page that children watch (whole words, plurals included)
RUDE = {'fuck', 'fucking', 'shit', 'bitch', 'ass', 'asshole', 'dick', 'cock', 'pussy', 'cunt', 'slut', 'whore', 'bastard', 'piss',
        'porn', 'sex', 'sexy', 'nude', 'naked', 'kill', 'killed', 'murder', 'blood', 'gun', 'shoot', 'knife', 'stab', 'suicide',
        'drug', 'drunk', 'vodka', 'weed', 'cigarette', 'retard', 'retarded', 'jesus', 'allah', 'satan'}


def _words(text):
    return re.findall(r"[a-z']+", str(text).lower())


def rude(text):
    """The first word of `text` that does not belong on the page, or ''."""
    for w in _words(text):
        if w in RUDE or (w.endswith('s') and w[:-1] in RUDE):
            return w
    return ''


def made(entries):
    """How many brainrot reels the index holds."""
    return sum(1 for e in entries or [] if isinstance(e, dict) and str(e.get('genre', '')).lower() == 'brainrot')


def shape_for(entries):
    """The story shape of the next reel: SHAPES in turn."""
    return SHAPES[made(entries) % len(SHAPES)]


def mix_for(entries):
    """What the next hero is made of: {kind, item, power}, each list in its own stride."""
    n = made(entries)
    return {'kind': KINDS[n * STRIDE['kind'] % len(KINDS)], 'item': ITEMS[n * STRIDE['item'] % len(ITEMS)],
            'power': POWERS[n * STRIDE['power'] % len(POWERS)]}


# ----------------------------------------------------------------------------- what to post

def heroes_of(avoid):
    """The heroes of the brainrot videos made so far as [(name, CATCHWORD)], read from the lines of the avoid list that
    are theirs: a topic ("Name (CATCH): the story") or a title ("Name: Catch Catch Catch!"). The other lines are the
    questions of the fact videos and take no word away from a hero."""
    out = []
    for line in avoid or ():
        m = (re.match(r"\s*([A-Za-z' -]{2,24}?)\s*\(([A-Za-z]{3,7})\)\s*:", str(line))
             or re.match(r"\s*([A-Za-z' -]{2,24}?):\s*([A-Za-z]{3,7})(?: \2){2}!\s*$", str(line)))
        if m and (m.group(1).strip(), m.group(2).upper()) not in out:
            out.append((m.group(1).strip(), m.group(2).upper()))
    return out


def check_premise(o, avoid=(), item=''):
    """What is wrong with a hero, or None. `item`: the thing this hero was to wear or carry."""
    name, catch = ' '.join(str(o.get('name') or '').split()), str(o.get('catchword') or '').strip().strip('!.').lower()
    if not re.fullmatch(r'[a-z]{3,7}', catch):
        return 'catchword must be ONE made-up word of 3 to 7 letters, letters only'
    if not 2 <= len(name) <= 24 or len(name.split()) > 2 or not re.fullmatch(r"[A-Za-z' -]+", name):
        return 'name must be one or two made-up words, letters only, at most 24 characters'
    for w in [catch, *_words(name)]:
        if w in TAKEN:
            return f'"{w}" belongs to an existing meme, game or brand: invent a new word'
        if w in RUDE:
            return f'"{w}" does not belong on this page: invent a new word'
    made = heroes_of(avoid)
    names, catches = {w for n, _ in made for w in _words(n)}, {c.lower() for _, c in made}
    if any(catch.startswith(c) or c.startswith(catch) for c in catches):
        return f'the catchword "{catch}" was used in an earlier video, or sounds like one that was: invent a new word'
    for w in _words(name):
        if w in names or w in catches:
            return f'"{w}" was used in an earlier video: invent a new name'
    for k, lo, hi in (('look', 4, 40), ('power', 3, 24), ('premise', 10, 60)):
        n = len(str(o.get(k) or '').split())
        if not lo <= n <= hi:
            return f'"{k}" must be {lo} to {hi} words, it has {n}'
    bad = rude(' '.join(str(o.get(k) or '') for k in ('look', 'power', 'premise')))
    if bad:
        return f'the word "{bad}" does not belong on this page: tell it without'
    if item and item not in _words(str(o.get('look'))):
        return f'"look" must name the {item} he wears on his head or carries'
    return None


def premise(idea, avoid, entries, ask_json):
    """The hero and the story of the next reel: {name, catchword, look, power, premise, shape, topic}. `idea` is a story
    given by hand (make_video.py --topic); '' = the story shape and the mix of hero whose turn it is. ask_json(system,
    user, check, what) asks Meta AI until check() passes."""
    idea = ' '.join(idea.split())
    shape, mix = (('custom', idea), {}) if idea else (shape_for(entries), mix_for(entries))
    print(f'Phase 1: inventing the hero (brainrot, story shape: {shape[0]}' + (f"; {mix['kind']} with a {mix['item']}; {mix['power']}" if mix else '') + ')', flush=True)
    earlier = '; '.join(f'{n} ({c})' for n, c in heroes_of(avoid)[:60]) or 'none yet'
    if mix:
        given = ''
        who = (f'This time he is {mix["kind"]}, and the absurd thing he always wears on his head or carries is a {mix["item"]}: say so. Give him two '
               'plain colours and what else makes him himself')
        does = f'This time: {mix["power"]}. Say it for this hero in your own words'
        story = f'Its shape: {shape[1]}'
    else:
        given = (f'The idea of this video is given, and it decides who the hero is, what he looks like, what his catchword does and what '
                 f'happens: "{idea}"\n\n')
        who = 'He is who the idea says, with one absurd thing he always wears on his head or carries. Give him two plain colours and what else makes him himself'
        does = 'What the idea says, as something a stage can show: things grow, shrink, float, spin, melt, fall asleep, fall from the sky, pop into stars, turn into something else'
        story = 'It is the idea above'
    user = f"""Invent the hero of the next video and its story.

{given}- "catchword": ONE made-up word of 3 to 6 letters that is easy to shout and fun to say three times in a row, with a hard
  consonant in it, the kind of sound a cartoon makes (ZOOP, GLORP, BLAM, WUBBA and SPLOT show the kind; these five are
  taken, yours is a new one). Not a real English word, not a word of an existing meme, nothing that is rude in any
  language you know.
- "name": the hero's name, one or two made-up words built on the catchword (as "Zoopy" is on ZOOP, "Sir Glorpo" on GLORP).
- "look": what he looks like, in at most 25 words, from what the stage can build. {who}: for a person a hair style
  (short, long, spiky, bun, bald, cap, hat, hood, helmet) and one or two of cape, mask, glasses, horns, backpack, scarf,
  wings, tail, antenna, halo; for a creature its ears, tail, wings, eyes and mouth. He must be recognisable from across
  a room.
- "power": the one silly thing that happens when he shouts the catchword, in at most 12 words. {does}.
- "premise": the story of this video in one sentence of at most 40 words, with a beginning, a turn and a twist at the end.
  {story}.

The heroes of the earlier videos (their names and catchwords are taken, and yours may not sound like one of them): {earlier}

Return JSON: {{"catchword": "...", "name": "...", "look": "...", "power": "...", "premise": "..."}}"""
    o = ask_json(SYSTEM, user, lambda x: check_premise(x, avoid, mix.get('item', '')), 'hero')
    rot = {'name': ' '.join(str(o['name']).split()), 'catchword': str(o['catchword']).strip().strip('!.').upper(),
           'look': ' '.join(str(o['look']).split()), 'power': ' '.join(str(o['power']).split()),
           'premise': ' '.join(str(o['premise']).split()), 'shape': shape[0]}
    rot['topic'] = f"{rot['name']} ({rot['catchword']}): {rot['premise']}"
    print(f"  hero: {rot['name']}, catchword {rot['catchword']}; {rot['look']}; {rot['power']}", flush=True)
    print(f"  story: {rot['premise']}", flush=True)
    return rot


# ----------------------------------------------------------------------------- the narration

def title_of(rot):
    c = rot['catchword'].capitalize()
    return f"{rot['name']}: {c} {c} {c}!"


def lines_of(scene):
    """The lines of a scene as the writer gave them: a list, or one string with the lines apart by ' / ' or a line break."""
    v = scene.get('lines')
    if isinstance(v, str):
        v = re.split(r'\s*/\s*|\n+', v)
    out = []
    for x in v if isinstance(v, list) else []:
        x = ' '.join(str(x).split()).strip(' /')
        if x:
            out.append(x if x[-1] in '.!?' else x + '.')
    return out


def check_script(o, rot):
    """What is wrong with a rhyme, or None."""
    sc = [s for s in o.get('scenes') or [] if isinstance(s, dict)] if isinstance(o.get('scenes'), list) else []
    if not 6 <= len(sc) <= 8:
        return f'{len(sc)} scenes, need 7'
    catch, total, shouted = rot['catchword'].lower(), 0, 0
    for i, s in enumerate(sc):
        ls = lines_of(s)
        if len(ls) != LINES:
            return f'scene {i + 1} has {len(ls)} lines, every scene is exactly {LINES} lines in "lines"'
        for x in ls:
            n = len(x.split())
            if not 3 <= n <= 10:
                return f'the line "{x}" has {n} words, a line is 5 to 9 words'
            total += n
            shouted += _words(x).count(catch)
        if not str(s.get('visual_intent') or '').strip():
            return f'scene {i + 1} needs "visual_intent"'
    if not 65 <= total <= 130:
        return f'{total} words in all, need 80 to 110'
    if catch not in _words(' '.join(lines_of(sc[0]))):
        return f'the first scene must shout the catchword {rot["catchword"]}'
    triple = ' '.join([catch] * 3)
    if not any(triple in ' '.join(_words(x)) for s in sc[1:-1] for x in lines_of(s)):
        return f'one line in the middle must be the catchword three times in a row: "{rot["catchword"]}! {rot["catchword"]}! {rot["catchword"]}!"'
    last = ' '.join(_words(' '.join(lines_of(sc[-1]))))
    if 'follow' not in last or triple not in last:
        return f'the last line must be: "Follow for more. {rot["catchword"]}! {rot["catchword"]}! {rot["catchword"]}!"'
    if shouted < 7:
        return f'the catchword is shouted {shouted} times, need at least 8'
    text = ' '.join(x for s in sc for x in lines_of(s))
    bad = rude(text) or next((w for w in _words(text) if w in BRANDS), '')
    if bad:
        return f'the word "{bad}" does not belong in this rhyme: say it another way'
    return None


def phase_script(rot, out, ask_json):
    """The rhyme as a script (cached in phase1_script.json): title, one_liner, hashtags, comment, hero, scenes."""
    cache = Path(out) / 'phase1_script.json'
    if cache.exists():
        return json.loads(cache.read_text(encoding='utf-8'))
    print('Phase 1.5: the rhyme', flush=True)
    c = rot['catchword']
    user = f"""Write the rhyme of this video, word for word, as the hero says it himself ("I").

Hero: {rot['name']}. Catchword: {c}. He looks like this: {rot['look']}. His power: {rot['power']}.
Story: {rot['premise']}

Seven scenes. Every scene is exactly TWO lines that rhyme with each other at the end (a couplet).
- A line has 5 to 9 short words and four beats, like a playground chant: plain words that a ten-year-old says, the
  stress falling on the beat, no filler. Every line ends with a full stop, ! or ?.
- s1: he says who he is in the middle of something absurd and shouts {c}. The first line has to stop a stranger from
  scrolling on: no greeting, no "let me tell you".
- s2, s3: what goes wrong for him, and who laughs.
- s4: its first or second line is the catchword alone, three times: "{c}! {c}! {c}!". The power happens.
- s5, s6: it gets out of hand, bigger with every line; {c} is shouted again.
- s7: the twist of the story in the first line. The second line is exactly: "Follow for more. {c}! {c}! {c}!"
- {c} is shouted at least 8 times in all. Name things that can be seen: places, animals, objects, sizes, colours.
- 80 to 110 words in all.

Return JSON:
{{"one_liner": "the caption under the post: 5 to 6 words that tease the twist, no hashtags, no emoji",
  "hashtags": ["8 to 10 lowercase hashtags without spaces: the hero, the catchword, what happens in the story"],
  "comment": "one question to the viewers that makes them type the catchword or take a side, under 120 characters, no hashtags, no emoji",
  "scenes": [{{"id": "s1", "title": "2 to 4 words", "lines": ["the first line", "the line that rhymes with it"],
              "visual_intent": "where it is, who and what is on stage and what they do, in one or two sentences"}}]}}"""
    o = ask_json(SYSTEM, user, lambda x: check_script(x, rot), 'rhyme')
    scenes = []
    for i, s in enumerate(x for x in o['scenes'] if isinstance(x, dict)):
        ls = lines_of(s)
        scenes.append({'id': f's{i + 1}', 'part': 'hook' if i == 0 else 'content', 'title': ' '.join(str(s.get('title') or f'Scene {i + 1}').split())[:40],
                       'narration': ' '.join(ls), 'lines': ls, 'visual_intent': ' '.join(str(s['visual_intent']).split())})
    scenes[-1]['part'] = 'outro'
    script = {'title': title_of(rot), 'one_liner': o.get('one_liner'), 'hashtags': o.get('hashtags'), 'comment': o.get('comment'),
              'core_message': rot['premise'], 'narrative_strategy': f"A rhyme in the first person with a catchword ({rot['shape']}).",
              'hero': rot, 'scenes': scenes}
    cache.write_text(json.dumps(script, indent=1, ensure_ascii=False), encoding='utf-8')
    return script


def stage_note(script):
    """What the stage director is told on top of the contract, or '' for a script that is not a brainrot rhyme."""
    rot = script.get('hero')
    if not isinstance(rot, dict) or not rot.get('catchword'):
        return ''
    c = rot['catchword']
    return (f'This video is a comic rhyme that its hero tells himself, not an explanation: show the joke of every line, and overdo it.\n'
            f'The hero is {rot["name"]}. Build him exactly like this and give him the id "hero": {rot["look"]}. He is in every scene.\n'
            f'His power: {rot["power"]}. Whenever the narrator says "{c}" the hero does jump, spin, dance, cheer, flash or charge on that '
            f'word, and in the same scene the power shows on someone or something else (grow, shrink, float, spin, melt, explode, sleep, '
            f'swap, fall, shake). Where "{c}" is said three times in a row, add a label over the hero with the text "{c}!".\n'
            'Fill the stage: a crowd that reacts (scared, laugh, cheer, surprise), things in big and tiny sizes, something that falls '
            'from the sky. A new place or a new light in most scenes, and the camera close or low on the hero when he shouts.')


# ----------------------------------------------------------------------------- the sound

def on_beat(t, beat):
    """The first beat at or after t."""
    return math.ceil(t / beat - 1e-6) * beat


def pieces(line, catch):
    """A line as it is voiced: [('say', text) | ('chant', [word, ...])]. Two or more catchwords in a row are a chant: the
    word is spoken once and that one clip is put on beat after beat, which a voice reading "X! X! X!" never does (it
    stops for a breath after each). Everything else is spoken as it stands."""
    out, cur, toks, i = [], [], line.split(), 0
    while i < len(toks):
        j = i
        while j < len(toks) and catch and re.sub(r'[^a-z]', '', toks[j].lower()) == catch:
            j += 1
        if j - i >= 2:
            if cur:
                out.append(('say', ' '.join(cur))); cur = []
            out.append(('chant', toks[i:j]))
            i = j
        else:
            cur.append(toks[i]); i += 1
    if cur:
        out.append(('say', ' '.join(cur)))
    return out


def chant_step(dur, beat):
    """Seconds from one shout of a chant to the next: the first half beat the word fits into."""
    half = beat / 2
    return max(1, math.ceil((dur + 0.02) / half)) * half


def lay_out(clips, beat):
    """Where everything spoken goes: clips = [[(seconds, follow), ...] per scene] -> [[(start, end), ...] per scene], the
    last beat, the total. follow = None: the clip starts on the first beat that leaves GAP of air after the one before
    it (the very first on the second beat: the first is the opening hit). follow = seconds: it starts that long after
    the start of the clip before it (the shouts of a chant)."""
    out, free, prev = [], beat, None
    for scene in clips:
        row = []
        for dur, follow in scene:
            s = prev + follow if follow is not None and prev is not None else on_beat(free, beat)
            row.append((round(s, 4), round(s + dur, 4)))
            free, prev = max(free, s + dur + GAP), s
        out.append(row)
    end = on_beat(free + 0.04, beat)
    return out, round(end, 4), round(end + TAIL, 4)


def _decode(mp3, sr):
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(mp3), '-f', 's16le', '-ar', str(sr), '-ac', '1', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype='<i2').astype('float64') / 32768.0


def _trim(x, sr, thr=0.012, keep=0.06):
    """x without the silence around it, and the seconds cut from its front (the word times move with them)."""
    import numpy as np
    loud = np.flatnonzero(np.abs(x) > thr)
    if not len(loud):
        return x, 0.0
    i, j = max(0, int(loud[0]) - sr // 50), min(len(x), int(loud[-1]) + int(keep * sr))
    return x[i:j], i / sr


def _higher(x, semitones):
    """x a little higher (and that much shorter): the shouts of a chant climb."""
    import numpy as np
    r = 2 ** (semitones / 12)
    return np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x) if semitones else x


def _clip(text, voice, mp3, sr, catch='', keep=0.06):
    """(samples, word times from the first sample on) of `text` spoken, from the cached mp3 when there is one. The
    catchword is handed to the voice as an ordinary word ("Plonk": a word in capitals may be spelt out letter by letter)
    and comes back in capitals, as the captions show it."""
    words = speech.load_words(mp3) if mp3.exists() and mp3.stat().st_size > 1000 else None
    if words is None:
        mp3.unlink(missing_ok=True)
        print(f'  voice {mp3.stem}', flush=True)
        said = re.sub(rf'\b{re.escape(catch)}\b', catch.capitalize(), text, flags=re.I) if catch else text
        words = speech.tts(said, voice, mp3, rate=RATE)
    x, cut = _trim(_decode(mp3, sr), sr, keep=keep)
    dur = len(x) / sr
    shown = (lambda w: re.sub(re.escape(catch), catch.upper(), w, flags=re.I) if re.sub(r'[^a-z]', '', w.lower()) == catch else w) if catch else (lambda w: w)
    return x, [{'w': shown(w['w']), 's': min(dur, max(0.0, w['s'] - cut)), 'e': min(dur, max(0.0, w['e'] - cut))} for w in words]


def make_voice(script, voice, out):
    """The rhyme spoken (edge-tts) and laid on the reel's beat: every line starts on a beat, a chant of the catchword
    falls on beat after beat. audio/voice.wav = the voice with the music under it, timing.json = when every scene and
    every word is, as make_video.make_voice writes it."""
    import beat as music
    import numpy as np
    out = Path(out)
    adir = out / 'audio'; adir.mkdir(exist_ok=True)
    rot = script.get('hero') if isinstance(script.get('hero'), dict) else {}
    catch = str(rot.get('catchword', '')).lower()
    seed = f"{rot.get('name', script.get('title', ''))}/{catch}"
    sound = music.plan(seed)
    beat, sr = 60.0 / sound['bpm'], music.SR
    # the catchword on its own, spoken once for every chant. A voice that makes more than a second of it (it spelt the
    # word, or drew it out) gives no chant: the line is then spoken as it stands
    shout = _clip(rot['catchword'] + '!', voice, adir / 'catchword.mp3', sr, catch, keep=0.03)[0] if catch else None
    if shout is not None and len(shout) / sr > 1.0:
        print(f"  the catchword alone takes {len(shout) / sr:.1f}s: the chants are spoken, not laid on the beat", flush=True)
        shout = None
    clips, lines_end = [], set()                            # per scene: [[samples, words, follow]]; (scene, clip) that ends a line
    for s in script['scenes']:
        row = []
        for k, line in enumerate(s.get('lines') or [s['narration']]):
            parts = pieces(line, catch) if shout is not None else [('say', line)]
            for n, (kind, what) in enumerate(parts):
                if kind == 'say':
                    x, words = _clip(what, voice, adir / f"{s['id']}-{k + 1}{'abcdef'[n] if n < 6 else n}.mp3", sr, catch)
                    row.append([x, words, None])
                    continue
                step = chant_step(len(shout) / sr, beat)
                for i, w in enumerate(what):
                    x = _higher(shout, min(1.5 * i, 6.0))
                    row.append([x, [{'w': w, 's': 0.0, 'e': len(x) / sr}], step if i else None])
            lines_end.add((len(clips), len(row) - 1))
        clips.append(row)
    spots, end, total = lay_out([[(len(x) / sr, follow) for x, _, follow in row] for row in clips], beat)
    clips = [[(x, words, (i, n) in lines_end) for n, (x, words, _) in enumerate(row)] for i, row in enumerate(clips)]
    dry = np.zeros(int(round(total * sr)))
    hits, scenes = [], []
    for i, (s, row, spot) in enumerate(zip(script['scenes'], clips, spots)):
        timed = []
        for (x, words, last), (a, b) in zip(row, spot):
            at = int(round(a * sr))
            dry[at:at + len(x)] += x[:len(dry) - at]
            for w in words:
                ws = a + w['s']
                timed.append({'w': w['w'], 's': round(ws, 3), 'e': round(max(a + w['e'], ws + 0.05), 3)})
                if catch and re.sub(r'[^a-z]', '', w['w'].lower()) == catch:
                    hits.append(round(ws, 3))
            if last and timed:
                timed[-1]['br'] = True                      # the line ends here: no caption runs on into the next one
        scenes.append({'id': s['id'], 'start': 0.0 if i == 0 else round(spot[0][0], 3), 'voice_start': round(spot[0][0], 3),
                       'voice_dur': round(max(b for _, b in spot) - spot[0][0], 3), 'words': timed})
    for i, sc in enumerate(scenes):
        sc['end'] = round(scenes[i + 1]['start'] if i + 1 < len(scenes) else total, 3)
        sc['dur'] = round(sc['end'] - sc['start'], 3)
    music.write_wav(adir / 'voice.wav', music.mix(dry, music.track(total, seed, hits, end)))
    timing = {'total': round(total, 3), 'scenes': scenes, 'voice': voice, 'music': {**sound, 'beat': round(beat, 4), 'end': end, 'hits': hits}}
    (out / 'timing.json').write_text(json.dumps(timing, indent=1), encoding='utf-8')
    return timing
