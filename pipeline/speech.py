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
    tokens = text.split()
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
