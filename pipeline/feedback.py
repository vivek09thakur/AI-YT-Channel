"""Audience notes for the planning prompts.

The Maintain workflow (pipeline/learn_feedback.py) writes notes/<group>.md on the videos branch every other day: a short
list of what worked and what did not on that channel, from YouTube analytics. The generation workflows download the
file for their group and pass it as --feedback; block() turns it into a prompt section (empty string when the file is
missing or empty, so a channel without notes behaves as before).
"""
import re
import sys
from pathlib import Path

LIMIT = 1800  # characters of notes that go into a prompt; the writer keeps them well under this
IDEAS = 'Try next'  # the section of topic ideas; only meaningful while a topic is being chosen

# words that say nothing about what a topic is about (for off_topic)
GENERIC = {'about', 'after', 'again', 'also', 'always', 'before', 'being', 'between', 'could', 'does', 'during', 'even', 'ever',
           'every', 'exactly', 'first', 'from', 'have', 'inside', 'into', 'just', 'keep', 'like', 'make', 'makes', 'many',
           'more', 'most', 'much', 'never', 'only', 'other', 'over', 'pick', 'really', 'same', 'should', 'some', 'still',
           'than', 'that', 'their', 'them', 'then', 'there', 'these', 'they', 'thing', 'things', 'this', 'those', 'through',
           'under', 'very', 'what', 'when', 'where', 'which', 'while', 'with', 'without', 'work', 'works', 'would', 'your'}


def strip_section(text, name):
    """Drop the '<name>:' line and its '- ' bullets from the notes."""
    return re.sub(rf'^{re.escape(name)}:.*\n(?:[ \t]*-.*\n?)*', '', text + '\n', flags=re.M).strip()


def topic_words(topic):
    """The words that carry the topic ('How Does the Omnitrix Pick an Alien?' -> ['omnitrix', 'alien'])."""
    return [w for w in re.findall(r'[a-z0-9]{4,}', str(topic).lower()) if w not in GENERIC]


def off_topic(topic, text):
    """'' when `text` (a title plus script) mentions the topic, else the problem to send back to the model: a script
    about something else never contains any of the topic's words (the notes list other titles, and a weak model
    sometimes writes about one of those instead)."""
    words = topic_words(topic)
    if not words:
        return ''
    have = {w for w in re.findall(r'[a-z0-9]+', str(text).lower())}
    for w in words:
        stem = w[:-1] if w.endswith('s') else w
        if any(h.startswith(stem) for h in have):
            return ''
    return (f'it is not about the topic "{topic}" (none of {", ".join(words[:6])} appears in it). '
            'The topic is fixed; write about exactly that, not about any title mentioned in the audience notes')


def drop_told(text, told):
    """The notes without the 'Try next' ideas that are already on the channel (`told`: its titles and topics; word
    overlap, pipeline/dedupe.py). The notes are up to two days old and their writer saw the numbers of the newest
    videos only, so an idea may be a story that went out since, or weeks ago: on 24 Dec 2026 three of the four ideas
    for the story channel were stories it had told. A section left without ideas goes as a whole."""
    from dedupe import IDEA_WORDS, closest   # here: only a prompt that chooses a topic needs it
    out, ideas, kept = [], None, 0
    for line in text.splitlines():
        if ideas is not None and line.lstrip().startswith('-'):
            same = closest(line.lstrip(' \t-'), told, IDEA_WORDS)
            if same:
                print(f'audience notes: idea "{line.lstrip(" -")}" is on the channel already ("{same}"); left out', file=sys.stderr)
                continue
            kept += 1
        elif ideas is not None:   # the section is over
            if not kept:
                del out[ideas]
            ideas = None
        if line.startswith(IDEAS + ':'):
            ideas, kept = len(out), 0
        out.append(line)
    if ideas is not None and not kept:
        del out[ideas]
    return '\n'.join(out).strip()


def load(path):
    """-> notes text ('' when there is no usable file)."""
    if not path:
        return ''
    p = Path(path)
    if not p.is_file():
        print(f'audience notes: none ({p} missing); planning without feedback', file=sys.stderr)
        return ''
    text = p.read_text(encoding='utf-8', errors='replace').strip()
    text = re.sub(r'^#.*$', '', text, flags=re.M).strip()  # headings carry no information for the model
    if len(text) < 40:
        print('audience notes: file is empty; planning without feedback', file=sys.stderr)
        return ''
    if len(text) > LIMIT:
        text = text[:LIMIT].rsplit('\n', 1)[0]
    m = re.search(r'written (\d{4}-\d{2}-\d{2})', text)
    print(f'audience notes: {len(text.splitlines())} lines' + (f', written {m.group(1)}' if m else ''), file=sys.stderr)
    return text


def block(path, what='choosing and writing', topic_fixed=False, told=()):
    """Prompt section for the notes file, or '' when there are none. topic_fixed = the prompt already names the topic:
    the 'Try next' ideas are left out (they are other titles, and a weak model may write about one of them instead)
    and the notes are marked as guidance only. told = the titles and topics already on the channel: an idea that
    repeats one of them is left out, so the notes never ask for a story a second time."""
    text = load(path)
    if not text:
        return ''
    if topic_fixed:
        text = strip_section(text, IDEAS)
    elif told:
        text = drop_told(text, list(told))
    if not text:
        return ''
    return ('Audience feedback from this channel\'s YouTube analytics (what kept viewers and what lost them lately). '
            f'Follow it when {what}: prefer the kinds of subjects, angles and hooks that worked, stay away from the kinds '
            'that did not. The word budget above stays the hard limit.'
            + (' These notes only shape the telling; the topic stated above stays the subject, whatever the notes mention.' if topic_fixed else '')
            + f'\n{text}\n')
