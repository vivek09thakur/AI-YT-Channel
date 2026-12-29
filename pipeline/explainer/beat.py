#!/usr/bin/env python3
"""beat.py: the beat under a brainrot reel, and its mix with the voice.

Everything is synthesised here with numpy: nothing is downloaded and nothing is under copyright. A reel gets a drum
groove (kick, clap, hats), a driven 808 bass that follows a four-bar minor progression and a cowbell riff, the lead of
phonk. Tempo, key, groove, progression and riff come from the reel's seed, so every reel has a beat of its own and the
same reel always the same one.

The voice is put on the beat by the caller (pipeline/explainer/brainrot.py: every line starts on one). Here the music
gives way while someone speaks (duck), every shout of the catchword gets a hit, a roll leads into every fourth bar, and
the last beat of the reel is a hit that rings out.

    plan(seed)                               tempo, key, groove, progression and riff of a reel
    track(total, seed, hits=(), end=None)    the music alone: mono float at SR, `total` seconds long
    mix(voice, music)                        the voice over the ducked music, limited
    write_wav(path, x)

    python pipeline/explainer/beat.py --seconds 20 --seed demo --out beat.wav        a beat on its own, to listen to
"""
import argparse, hashlib, wave

import numpy as np

SR = 48000
TEMPOS = (112, 116, 120, 124, 128)                       # beats a minute; a line of the rhyme is 4 to 6 beats long
ROOTS = (55.00, 61.74, 65.41, 73.42, 82.41)              # A1 B1 C2 D2 E2: low enough for an 808, its overtones reach a phone speaker
PROGRESSIONS = ((0, 0, -4, -2), (0, -4, -2, 0), (0, 3, -4, -2), (0, -2, -4, -5))   # semitones from the root, a bar each (minor)
PENTA = (0, 3, 5, 7, 10, 12, 15)                         # minor pentatonic: any riff on it sits over all four bars
RHYTHMS = ((1, 0, 1, 1, 0, 1, 1, 0), (1, 1, 0, 1, 0, 1, 0, 1), (1, 0, 0, 1, 1, 0, 1, 0), (1, 1, 1, 0, 1, 0, 1, 0))   # eighths of a bar
# sixteenths of a bar on which each voice plays
GROOVES = {
    'bounce': {'kick': (0, 6, 8, 14), 'clap': (4, 12), 'hat': (0, 2, 4, 6, 8, 10, 12, 14), 'open': (14,), 'bass': (0, 6, 8, 14)},
    'four': {'kick': (0, 4, 8, 12), 'clap': (4, 12), 'hat': (0, 4, 8, 12), 'open': (2, 6, 10, 14), 'bass': (2, 6, 10, 14)},
    'drift': {'kick': (0, 3, 8, 11), 'clap': (4, 12), 'hat': tuple(range(16)), 'open': (), 'bass': (0, 3, 8, 11)},
}
SPEECH, MUSIC, UNDER = 0.16, 0.6, 0.45   # the level of speech; the music against it between the lines; what is left of that under a voice
CEILING = 0.72                           # peaks are rounded off here: the AAC encoder adds up to 1.5 dB of its own, and 0 dBFS is 1.0
HEARD = 200                              # Hz: what a phone speaker plays starts about here, and the levels above are measured from here up
# how loud each voice of the beat is. A phone plays next to nothing under HEARD, so the tune, the claps and the overtones
# of the bass carry the beat there; the weight under it is for headphones and must not eat the room of the rest.
GAIN = {'kick': 0.6, 'clap': 0.85, 'roll': 0.55, 'hat': 0.42, 'open': 0.3, 'bass': 0.38, 'lead': 0.95, 'hit': 0.5, 'first': 0.6, 'last': 0.75}


def rng_of(seed):
    return np.random.default_rng(int(hashlib.sha1(str(seed).encode('utf-8')).hexdigest()[:12], 16))


def plan(seed):
    """What the beat of this reel is, drawn from its seed."""
    r = rng_of(seed)
    rhythm = RHYTHMS[int(r.integers(len(RHYTHMS)))]
    notes, k = [], int(r.integers(0, 3))
    for on in rhythm * 2:                                 # two bars; the tune walks up and down the scale
        k = int(np.clip(k + int(r.integers(-2, 3)), 0, len(PENTA) - 1))
        notes.append(PENTA[k] if on else None)
    notes[0] = PENTA[0] if notes[0] is not None else None   # it starts on the key note
    return {'bpm': int(TEMPOS[int(r.integers(len(TEMPOS)))]), 'root': float(ROOTS[int(r.integers(len(ROOTS)))]),
            'groove': sorted(GROOVES)[int(r.integers(len(GROOVES)))], 'progression': list(PROGRESSIONS[int(r.integers(len(PROGRESSIONS)))]),
            'riff': notes}


# ----------------------------------------------------------------------------- one-shots

def _t(dur):
    return np.arange(int(dur * SR)) / SR


def _band(x, lo=None, hi=None):
    """x between lo and hi Hz (None = open on that side), with soft edges."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if lo:
        g *= np.clip((f - lo * 0.7) / (lo * 0.3), 0, 1)
    if hi:
        g *= np.clip((hi * 1.3 - f) / (hi * 0.3), 0, 1)
    return np.fft.irfft(X * g, len(x))


def kick(r):
    t = _t(0.32)
    f = 48 + 110 * np.exp(-t * 38)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
    knock = _band(r.standard_normal(len(t)), 1200, 3800) * np.exp(-t * 190) * 1.6     # what is left of a kick on a small speaker
    return (np.tanh(1.6 * x) + knock) * np.minimum(1, t / 0.002)


def clap(r):
    t = _t(0.22)
    n = _band(r.standard_normal(len(t)), 900, 4500)
    env = sum(np.where(t >= d, np.exp(-(t - d) * 120), 0) for d in (0.0, 0.011, 0.023)) * 0.6 + np.exp(-t * 28) * 0.5
    return n * env * 2.2


def hat(r, is_open=False):
    t = _t(0.22 if is_open else 0.05)
    return _band(r.standard_normal(len(t)), 7000) * np.exp(-t * (22 if is_open else 140)) * 2.0


def sub(f, dur):
    """An 808 note: a sine that drops onto its pitch, driven so that it has overtones a small speaker can play."""
    t = _t(dur)
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 40))) / SR
    x = np.sin(ph) + 0.7 * np.sin(2 * ph) + 0.55 * np.sin(3 * ph) + 0.3 * np.sin(4 * ph)
    env = np.minimum(1, t / 0.004) * np.exp(-t * 4.5) * np.clip((dur - t) / 0.02, 0, 1)
    return np.tanh(1.8 * x * env) * 0.8


def bell(f):
    """The 808 cowbell, tuned: two square waves a fifth apart, band-limited, with a fast decay."""
    t = _t(0.34)
    x = np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.48 * t))
    env = np.minimum(1, t / 0.002) * (0.7 * np.exp(-t * 18) + 0.3 * np.exp(-t * 6))
    return _band(x, 350, 6500) * env * 0.5


def hit(r, big=False):
    """A drum hit with a drop under it: small on a shouted catchword, big on the first and the last beat of a reel."""
    t = _t(0.9 if big else 0.3)
    f = (38 + 80 * np.exp(-t * 9)) if big else (50 + 90 * np.exp(-t * 30))
    x = np.tanh(2.0 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (4.5 if big else 14)))
    x += _band(r.standard_normal(len(t)), 3000) * np.exp(-t * (6 if big else 22)) * (0.9 if big else 0.6)
    c = clap(r)
    x[:len(c)] += c[:len(x)] * 0.8
    return x * np.minimum(1, t / 0.002)


def _put(buf, x, at, gain=1.0):
    i = int(round(at * SR))
    if 0 <= i < len(buf):
        j = min(len(buf), i + len(x))
        buf[i:j] += x[:j - i] * gain


# ----------------------------------------------------------------------------- the track

def track(total, seed, hits=(), end=None):
    """The music of a reel: `total` seconds, playing until `end` (the last beat, where the closing hit falls; None = to
    the end). `hits` are the seconds at which the catchword is shouted."""
    p, r = plan(seed), rng_of(f'{seed}/sound')
    n = int(round(total * SR))
    end = total if end is None else min(float(end), total)
    step = 60.0 / p['bpm'] / 4
    drums, bass, lead, acc = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    g = GROOVES[p['groove']]
    k, c, hc, ho = kick(r), clap(r), hat(r), hat(r, True)
    bells = {s: bell(p['root'] * 8 * 2 ** (s / 12)) for s in set(x for x in p['riff'] if x is not None)}
    bass_len = {s: (min(x for x in g['bass'] + (16,) if x > s) - s) * step for s in g['bass']}
    i = 0
    while i * step < end - 1e-6:
        bar, s, at = i // 16, i % 16, i * step
        roll = bar % 4 == 3 and s >= 12                    # the last beat before every fourth bar: the drums roll into it
        if s in g['kick'] and not roll:
            _put(drums, k, at, GAIN['kick'])
        if roll:
            _put(drums, c, at, GAIN['roll'] * (0.7 + 0.1 * (s - 12)))
        elif s in g['clap']:
            _put(drums, c, at, GAIN['clap'])
        if s in g['hat']:
            _put(drums, hc, at, GAIN['hat'] * (0.7 if s % 4 else 1.0))
        if s in g['open']:
            _put(drums, ho, at, GAIN['open'])
        if s in g['bass']:
            f = p['root'] * 2 ** (p['progression'][bar % 4] / 12)
            _put(bass, sub(f, min(bass_len[s], 0.5)), at, GAIN['bass'])
        if s % 2 == 0:
            note = p['riff'][(bar % 2) * 8 + s // 2]
            if note is not None:
                _put(lead, bells[note], at, GAIN['lead'])
        i += 1
    _put(acc, hit(r, big=True), 0.0, GAIN['first'])
    last = -1.0
    for h in sorted(float(x) for x in hits):
        if h - last >= 0.2 and 0.05 < h < end - 0.05:
            _put(acc, hit(r), h, GAIN['hit'])
            last = h
    if end < total:
        _put(acc, hit(r, big=True), end, GAIN['last'])
    x = drums + bass + lead + acc
    peak = float(np.abs(x).max()) or 1.0
    return x / peak


# ----------------------------------------------------------------------------- the mix

def envelope(x, win=0.04):
    """How loud x is around every sample: the mean of |x| over `win` seconds."""
    w = max(1, int(win * SR))
    c = np.cumsum(np.concatenate([np.zeros(w), np.abs(x), np.zeros(w)]))
    return (c[2 * w:] - c[:-2 * w])[:len(x)] / (2 * w)


def speaking(voice):
    """0 to 1 for every sample: whether someone speaks there, with slow edges so that the music does not pump."""
    env = envelope(voice, 0.03)
    top = float(np.percentile(env, 95)) or 1.0
    return envelope(np.clip(env / (0.25 * top), 0, 1), 0.09)


def rms(x):
    return float(np.sqrt(np.mean(np.square(x)))) if len(x) else 0.0


def heard(x):
    """x as a phone speaker plays it: without what lies under HEARD."""
    return _band(x, HEARD)


def mix(voice, music):
    """The voice at a fixed level over the music, which drops to UNDER of itself while someone speaks; peaks are
    rounded off below full scale. The two are set against each other by what a phone plays of them (heard), so the
    weight of the bass does not decide how loud the tune is. Both mono float arrays of one length."""
    n = min(len(voice), len(music))
    voice, music = voice[:n], music[:n]
    on = speaking(voice)
    said = heard(voice)[on > 0.5]
    v = voice * (SPEECH / (rms(said) or 1.0)) if len(said) else voice
    m = music * (SPEECH * MUSIC / (rms(heard(music)) or 1.0))
    y = v + m * (1 - (1 - UNDER) * on)
    return np.tanh(y / CEILING) * CEILING


def write_wav(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--seconds', type=float, default=20)
    ap.add_argument('--seed', default='demo')
    ap.add_argument('--out', default='beat.wav')
    a = ap.parse_args()
    p = plan(a.seed)
    beat = 60.0 / p['bpm']
    end = int((a.seconds - 1.2) / beat) * beat
    write_wav(a.out, track(a.seconds, a.seed, end=end) * 0.8)
    print(f"{a.out}: {a.seconds:.1f} s, {p['bpm']} bpm, {p['groove']}, root {p['root']} Hz, bars {p['progression']}")


if __name__ == '__main__':
    main()
