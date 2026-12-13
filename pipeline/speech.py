"""edge-tts with word timings, shared by the mythology and explainer pipelines.

tts() streams one clip and keeps the WordBoundary events Microsoft sends with the audio, so the subtitles can follow
the spoken words instead of being spread over the clip by word count (which drifted a second or more by the end of a
scene). Word times are seconds from the start of the mp3, cached as <clip>.words.json next to it.
"""
import asyncio, json, re, sys, time
from pathlib import Path

try:  # behind a corporate proxy the OS trust store knows the proxy root, certifi's bundle (pinned by edge-tts) does not
    import truststore; truststore.inject_into_ssl()
except ImportError:
    pass

END_OF_CLAUSE = re.compile(r'[.!?…,;:]["”’)]*$')


def words_path(mp3):
    mp3 = Path(mp3)
    return mp3.with_name(mp3.stem + '.words.json')


def load_words(mp3):
    """Cached word timings for a clip, or None when the clip was made without them."""
    p = words_path(mp3)
    if not p.is_file():
        return None
    try:
        words = json.loads(p.read_text(encoding='utf-8'))
        return words if isinstance(words, list) and words else None
    except (json.JSONDecodeError, OSError):
        return None


async def _stream(text, voice, rate, pitch):
    import edge_tts
    com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary='WordBoundary')
    audio, words = bytearray(), []
    async for chunk in com.stream():
        if chunk['type'] == 'audio':
            audio += chunk['data']
        elif chunk['type'] == 'WordBoundary':
            s = chunk['offset'] / 1e7
            words.append({'w': chunk['text'], 's': round(s, 3), 'e': round(s + chunk['duration'] / 1e7, 3)})
    return bytes(audio), words


def attach(words, text):
    """edge-tts reports bare words; take the punctuation back from the narration ("Ayodhya." stays "Ayodhya." on screen)."""
    tokens, ti = text.split(), 0
    for w in words:
        core = re.sub(r'\W', '', w['w']).lower()
        for j in range(ti, min(ti + 3, len(tokens))):
            if core and core in re.sub(r'\W', '', tokens[j]).lower():
                w['w'], ti = tokens[j], j + 1
                break
    return words


def spread(text, duration, lead=0.1):
    """Word timings for a clip made without them: spread by word length (the old behaviour, as a fallback)."""
    tokens = text.split()
    total = sum(len(t) + 1 for t in tokens) or 1
    out, t = [], lead
    for tok in tokens:
        d = (duration - lead) * (len(tok) + 1) / total
        out.append({'w': tok, 's': round(t, 3), 'e': round(t + d, 3)})
        t += d
    return out


SENTENCE_END = re.compile(r'(?:[.!?\u2026\u0964\u0965]+)["\u201d\u2019)]*$')
DEVANAGARI = re.compile(r'[\u0900-\u097F]')


def is_hindi(text):
    """True when the text is mostly written in Devanagari."""
    letters = [c for c in str(text) if c.isalpha() or DEVANAGARI.match(c)]
    return bool(letters) and sum(1 for c in letters if DEVANAGARI.match(c)) > len(letters) / 2


def _sentences(items, word=lambda x: x):
    out, cur = [], []
    for it in items:
        cur.append(it)
        if SENTENCE_END.search(word(it)):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def _fit(tokens, spoken):
    """Timings for `tokens` laid over `spoken` (timed words of the same sentence in another language): a token that sits
    at 40 % of the written sentence is shown when the voice is 40 % through the spoken one, so pauses carry over."""
    size = [max(1, len(re.sub(r'\W', '', w['w']))) for w in spoken]
    total_spoken, total = sum(size), sum(len(t) + 1 for t in tokens) or 1

    def at(frac, start):
        x, acc = frac * total_spoken, 0.0
        for w, c in zip(spoken, size):
            if x < acc + c or (not start and x <= acc + c):
                return w['s'] + (w['e'] - w['s']) * (x - acc) / c
            acc += c
        return spoken[-1]['e']

    out, done = [], 0
    for t in tokens:
        s = at(done / total, True)
        done += len(t) + 1
        e = max(at(done / total, False), s + 0.05)
        out.append({'w': t, 's': round(s, 3), 'e': round(e, 3)})
    return out


def retime(text, spoken):
    """Word timings for `text` (the subtitle) from `spoken`, the timed words of the same narration in another language.

    Sentence by sentence when both sides have the same number of sentences, else over the whole clip. The highlighted
    subtitle word is then in step with the voice, though it can not be the exact word being spoken."""
    tokens = [t for t in text.split() if _WORDY.search(t)]  # a bare "..." is a beat, not a caption word
    if not tokens or not spoken:
        return []
    a, b = _sentences(tokens), _sentences(spoken, lambda w: w['w'])
    pairs = zip(a, b) if len(a) == len(b) else [(tokens, spoken)]
    out = []
    for toks, words in pairs:
        out.extend(_fit(toks, words))
    for prev, cur in zip(out, out[1:]):  # never let a word start before the one in front of it
        if cur['s'] < prev['s']:
            cur['s'] = prev['s']
        cur['e'] = max(cur['e'], cur['s'] + 0.05)
    return out


def tts(text, voice, mp3, rate='+0%', pitch='+0Hz', tries=4):
    """Synthesise text to mp3 and return its word timings [{w, s, e}] (also written to <mp3 stem>.words.json)."""
    mp3 = Path(mp3)
    last = None
    for k in range(tries):
        try:
            audio, words = asyncio.run(_stream(text, voice, rate, pitch))
            if len(audio) > 1000 and words:
                mp3.write_bytes(audio)
                words = attach(words, text)
                words_path(mp3).write_text(json.dumps(words, ensure_ascii=False), encoding='utf-8')
                return words
            last = RuntimeError(f'edge-tts returned {len(audio)} bytes and {len(words)} words')
        except Exception as e:  # network hiccups are the normal failure here
            last = e
        print(f'    tts retry {k + 1}: {last}', file=sys.stderr, flush=True)
        time.sleep(2 + 3 * k)
    raise RuntimeError(f'edge-tts failed: {last}')


# ----------------------------------------------------------------------------- shaped narration
# edge-tts has no speaking styles (the SSML express-as tags are stripped), so expression is built from the outside:
# every sentence is spoken as its own request with a rate and pitch that follow the scene's tone and the sentence's
# shape (a question lifts, a line that trails off slows down, the takeaway settles), the dead air edge-tts leaves
# around each clip is cut, and the sentences are joined again with pauses of a chosen length.

TONES = {  # per-scene tone from the planner -> (rate %, pitch Hz) over the base
    'calm': (0, 0), 'wonder': (-3, 1), 'tense': (6, 3), 'sorrow': (-7, -3), 'triumph': (4, 2)}
PAUSE = {'?': 0.42, '!': 0.32, '…': 0.45, '.': 0.3, '\u0964': 0.3}  # seconds after a sentence, by the way it ends
PCM_SR = 24000  # edge-tts delivers 24 kHz mp3
_TERMINAL = re.compile(r'(?:\.{3}|[.!?\u2026\u0964\u0965]+)["\u201d\u2019)]*(?=\s+\S)')
_BEAT = re.compile(r'\s+(?:\.{3}|\u2026)+$')  # a standalone "..." after a sentence: a beat before the next one, not a trail-off
_WORDY = re.compile(r'[^\W_]')


def sentences(text):
    """Split narration into sentences, each keeping its final punctuation ("..." counts as an end, so a dramatic pause
    can be put there). A bare "..." between sentences stays attached to the one before it."""
    text = ' '.join(str(text).split())
    out, start = [], 0
    for m in _TERMINAL.finditer(text):
        out.append(text[start:m.end()].strip())
        start = m.end()
    rest = text[start:].strip()
    if rest:
        out.append(rest)
    merged = []
    for s in out:
        if s and not _WORDY.search(s) and merged:
            merged[-1] += ' ' + s
        elif s and _WORDY.search(s):
            merged.append(s)
    return merged


def spoken(sent):
    """The sentence as sent to edge-tts: without a trailing beat (the pause is added here, with a known length)."""
    return _BEAT.sub('', sent)


def ending(sent):
    """The style key for a sentence: '…' for a line that trails off, else its last mark."""
    core = spoken(sent).rstrip('"\u201d\u2019)')
    if core.endswith('...') or core.endswith('\u2026'):
        return '…'
    return core[-1] if core and core[-1] in PAUSE else '.'


def pause_after(sent):
    return PAUSE['…'] if _BEAT.search(sent) else PAUSE[ending(sent)]


def sentence_style(sent, i, n, tone='calm', takeaway=False):
    """(rate %, pitch Hz) offsets for sentence i of n in a scene read with `tone`."""
    r, p = TONES.get(tone or 'calm', (0, 0))
    end = ending(sent)
    if end == '?':
        r, p = r - 2, p + 3
    elif end == '!':
        r, p = r + 4, p + 3
    elif end == '…':
        r -= 5
    if takeaway and i == n - 1:
        r, p = r - 6, p - 2
    return r, p


def _pct(v):
    return f'{int(v):+d}%'


def _hz(v):
    return f'{int(v):+d}Hz'


def _num(s):
    return int(re.sub(r'[^-+\d]', '', str(s)) or 0)


def _decode(mp3_bytes):
    import subprocess
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'pipe:0', '-ac', '1', '-ar', str(PCM_SR), '-f', 'f32le', '-'],
                         input=mp3_bytes, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def _trim(x, db=-40.0, keep_in=0.03, keep_out=0.08):
    """Cut the silence edge-tts pads around a clip (0.2 s in front, 0.6-1.5 s behind) down to a short breath.
    Returns (samples, seconds removed in front)."""
    import numpy as np
    thr = float(np.abs(x).max()) * 10 ** (db / 20)
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx):
        return x, 0.0
    i = max(0, idx[0] - int(keep_in * PCM_SR))
    j = min(len(x), idx[-1] + int(keep_out * PCM_SR))
    return x[i:j], i / PCM_SR


def tts_shaped(text, voice, mp3, rate='+0%', pitch='+0Hz', tone='calm', takeaway=False, tries=4):
    """Synthesise narration sentence by sentence with expressive variation and write one mp3 plus its word timings.

    Each sentence gets rate/pitch = base + sentence_style(); the clips are trimmed and joined with PAUSE gaps so the
    pace is set here, not by edge-tts' padding. Falls back to tts() for a one-sentence text or when ffmpeg is missing."""
    import subprocess
    import numpy as np
    mp3 = Path(mp3)
    parts = sentences(text)
    if len(parts) < 2:
        return tts(text, voice, mp3, rate=rate, pitch=pitch, tries=tries)
    base_r, base_p = _num(rate), _num(pitch)
    pcm, words, t = [], [], 0.0
    for i, sent in enumerate(parts):
        r, p = sentence_style(sent, i, len(parts), tone, takeaway)
        r, p = max(-25, min(40, base_r + r)), max(-15, min(15, base_p + p))
        say = spoken(sent)
        last = None
        for k in range(tries):
            try:
                audio, w = asyncio.run(_stream(say, voice, _pct(r), _hz(p)))
                if len(audio) > 500 and w:
                    break
                last = RuntimeError(f'edge-tts returned {len(audio)} bytes and {len(w)} words for {say!r}')
            except Exception as e:
                last = e
            print(f'    tts retry {k + 1}: {last}', file=sys.stderr, flush=True)
            time.sleep(2 + 3 * k)
        else:
            raise RuntimeError(f'edge-tts failed: {last}')
        x, cut = _trim(_decode(audio))
        dur = len(x) / PCM_SR
        for ww in attach(w, say):
            s = max(0.0, ww['s'] - cut)
            words.append({'w': ww['w'], 's': round(t + s, 3), 'e': round(t + min(dur, max(s + 0.05, ww['e'] - cut)), 3)})
        pcm.append(x)
        t += dur
        if i < len(parts) - 1:
            gap = pause_after(sent)
            pcm.append(np.zeros(int(gap * PCM_SR), np.float32))
            t += gap
    pcm.append(np.zeros(int(0.15 * PCM_SR), np.float32))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(PCM_SR), '-ac', '1', '-i', 'pipe:0',
                    '-c:a', 'libmp3lame', '-b:a', '96k', str(mp3)], input=np.concatenate(pcm).tobytes(), check=True)
    words_path(mp3).write_text(json.dumps(words, ensure_ascii=False), encoding='utf-8')
    return words


def phrases(words, max_words=4, max_chars=26, bridge=0.6, tail=0.25):
    """Group timed words into caption phrases: [{s, e, words: [{w, s, e}]}].

    A phrase ends at max_words / max_chars, at the end of a clause, or before a pause longer than 0.45 s. It stays on
    screen until the next phrase starts when that gap is under `bridge` seconds, else `tail` seconds after its last word.
    """
    out, cur = [], []

    def flush():
        if cur:
            out.append({'s': cur[0]['s'], 'e': cur[-1]['e'], 'words': list(cur)})
            cur.clear()

    for w in words:
        if cur:
            text = ' '.join(x['w'] for x in cur)
            if (len(cur) >= max_words or len(text) + 1 + len(w['w']) > max_chars
                    or (END_OF_CLAUSE.search(cur[-1]['w']) and len(cur) >= 2) or w['s'] - cur[-1]['e'] > 0.45):
                flush()
        cur.append(w)
    flush()
    for i, p in enumerate(out):
        nxt = out[i + 1]['s'] if i + 1 < len(out) else None
        p['e'] = nxt if nxt is not None and nxt - p['e'] <= bridge else p['e'] + tail
    return out


def current(phrases_, t):
    """(phrase, index of the word being spoken or -1) at time t, or (None, -1) between phrases."""
    for p in phrases_:
        if p['s'] <= t < p['e']:
            k = -1
            for j, w in enumerate(p['words']):
                if w['s'] <= t:
                    k = j
            return p, k
    return None, -1
