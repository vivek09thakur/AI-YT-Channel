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


def block(path, what='choosing and writing'):
    """Prompt section for the notes file, or '' when there are none."""
    text = load(path)
    if not text:
        return ''
    return ('Audience feedback from this channel\'s YouTube analytics (what kept viewers and what lost them lately). '
            f'Follow it when {what}: prefer the kinds of subjects, angles and hooks that worked, stay away from the kinds '
            f'that did not. The word budget above stays the hard limit.\n{text}\n')
