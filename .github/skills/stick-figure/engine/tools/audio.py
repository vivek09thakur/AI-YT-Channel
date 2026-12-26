#!/usr/bin/env python3
"""The sound of a stick-figure reel: the voice, a quiet playful underscore that follows the shots, and cartoon sound
effects where the shots ask for them. Everything is synthesised here; nothing is downloaded and nothing is under
copyright.

    audio.py --voice voice.mp3 --cues cues.json --out mix.wav

cues.json (written by pipeline/stick/generate_figure_reel.py): {total, shots: [{start, end, tr}], sfx: [[name, second,
volume]], answer: second or null}. A whoosh is added on every whip transition by itself.

The instruments and effects are the ones of the stick-figure skill's audio.py (github.com/artemnovitckii/
claude-animation-skills, MIT). There they are arranged by hand for one reel; here the arrangement is made from the cues:
light and curious through the questions, a chord and a rising line on the answer, pad and plucks through the
explanation, bright for the follow shot.
"""
import argparse, json, subprocess, sys, wave

import numpy as np
from scipy import signal

SR = 44100
rng = np.random.default_rng(3)


def T(n): return np.arange(n) / SR


def place(buf, x, at, g=1.0):
    i = int(at * SR); j = min(len(buf), i + len(x))
    if i < 0 or i >= len(buf):
        return
    buf[i:j] += x[:j - i] * g


def bp(x, lo, hi, order=2):
    b, a = signal.butter(order, [lo / (SR / 2), min(hi / (SR / 2), .99)], 'band'); return signal.lfilter(b, a, x)


def lp(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2), 'low'); return signal.lfilter(b, a, x)


def hp(x, f, order=2):
    b, a = signal.butter(order, f / (SR / 2), 'high'); return signal.lfilter(b, a, x)


# ---------------- effects ----------------
def whoosh(dur=.35, up=True):
    n = int(dur * SR); x = rng.standard_normal(n); t = T(n)
    lo, hi = bp(x, 250, 1200), bp(x, 1500, 6000); k = np.linspace(0, 1, n) if up else np.linspace(1, 0, n)
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    return (lo * (1 - k) + hi * k) * e * 1.6


def thud(f0=70, dur=.35, g=1):
    n = int(dur * SR); t = T(n); f = f0 * (1 + 1.5 * np.exp(-t * 30))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
    x += lp(rng.standard_normal(n), 900) * np.exp(-t * 40) * .6
    return x * g


def clang(f0=520, dur=1.0):
    n = int(dur * SR); t = T(n); x = np.zeros(n)
    for k, (r, a, d) in enumerate([(1, 1, 5), (2.76, .6, 7), (5.4, .4, 10), (8.9, .25, 14), (1.5, .5, 6)]):
        x += a * np.sin(2 * np.pi * f0 * r * t + k) * np.exp(-t * d)
    x += hp(rng.standard_normal(n), 2000) * np.exp(-t * 60) * .8
    return x * .5 + thud(90, dur, .7)[:n]


def pluck(f, dur=.5):
    n = int(dur * SR); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = .5 * (buf[i % p] + buf[(i + 1) % p]) * .995
    return out


def chime(f=1760, dur=.8):
    n = int(dur * SR); t = T(n)
    return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.01 * t) + .3 * np.sin(2 * np.pi * f * 3 * t)) * np.exp(-t * 6) * np.minimum(1, t / .003) * .5


def sparkle():
    out = np.zeros(int(.7 * SR))
    for i, f in enumerate([2093, 2637, 3136, 4186]):
        place(out, chime(f, .5) * .5, i * .05)
    return out


def tick():
    n = int(.04 * SR); t = T(n)
    return hp(rng.standard_normal(n), 3000) * np.exp(-t * 200) * .8 + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 150) * .4


def pop(f=600):
    n = int(.12 * SR); t = T(n); fr = f * (1 + 2 * t * 10)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 40)


def boing(f=220, dur=.5):
    n = int(dur * SR); t = T(n); fr = f * (1 + .35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 3)) * (1 + t)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 5) * .6


def scribble(dur=.18):
    n = int(dur * SR); t = T(n)
    return bp(rng.standard_normal(n), 1500, 6000) * (0.5 + .5 * np.sin(2 * np.pi * 30 * t)) * np.sin(np.pi * t / dur) * .5


def riser(dur=1.4):
    n = int(dur * SR); t = T(n); f = 200 * (2 ** (t / dur * 2.5))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * .3 + bp(rng.standard_normal(n), 800, 5000) * .3 * (t / dur)
    return x * (t / dur) ** 2


def heartbeat():
    out = np.zeros(int(.8 * SR)); place(out, thud(55, .3, .8), 0); place(out, thud(50, .3, .6), .22); return out


def tada():
    out = np.zeros(int(1.3 * SR))
    for i, f in enumerate([1046, 1318, 1568, 2093]):
        place(out, chime(f, 1.1) * .45, i * .06)
    place(out, sparkle() * .6, .1)
    return out


def stamp():
    out = np.zeros(int(.6 * SR)); place(out, thud(55, .5), 0); place(out, clang(240, .5) * .35, .01)
    place(out, hp(rng.standard_normal(int(.2 * SR)), 800) * np.exp(-T(int(.2 * SR)) * 25) * .35, 0)
    return out


SFX = {'pop': lambda: pop(520), 'whoosh': lambda: whoosh(.45), 'thud': lambda: thud(60, .45), 'boing': lambda: boing(260, .45),
       'ding': lambda: chime(1046, 1.0), 'sparkle': sparkle, 'tick': tick, 'riser': riser, 'tada': tada, 'stamp': stamp,
       'heartbeat': heartbeat, 'scribble': lambda: np.concatenate([scribble(), scribble(), scribble()])}

# ---------------- instruments ----------------
BEAT = 60 / 104
_cache = {}


def midi(m): return 440 * 2 ** ((m - 69) / 12)


def pizz(m, dur=.45, g=1.0):
    k = ('pz', m, round(dur, 2))
    if k not in _cache:
        x = pluck(midi(m), dur); n = len(x); t = T(n)
        x = bp(x, 180, 3500) * np.exp(-t * 7) + bp(rng.standard_normal(n), 1500, 5000) * np.exp(-t * 300) * .15
        _cache[k] = x / (np.max(np.abs(x)) + 1e-9)
    return _cache[k] * g


def glock(m, dur=1.2, g=1.0):
    n = int(dur * SR); t = T(n); f = midi(m)
    x = (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6) + .15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 12))
    return x * np.exp(-t * 3.5) * np.minimum(1, t / .002) * .5 * g


def reed(m, dur=.22, g=1.0):
    n = int(dur * SR); t = T(n); f = midi(m); ph = (f * t) % 1
    x = lp(np.sign(np.sin(2 * np.pi * ph)) * .6 + (2 * ph - 1) * .4, 900)
    return x * np.minimum(1, t / .015) * np.exp(-t * 6) * np.minimum(1, (dur - t) / .03) * .5 * g


def strings(ms, dur, g=1.0):
    n = int(dur * SR); t = T(n); x = np.zeros(n)
    for m in ms:
        for d in (-.004, 0, .005):
            ph = np.cumsum(midi(m) * (1 + d) * (1 + .003 * np.sin(2 * np.pi * 5 * t))) / SR; x += 2 * (ph % 1) - 1
    x = lp(x / (len(ms) * 3), 1100); e = np.minimum(1, t / .5) * np.minimum(1, (dur - t) / .5)
    return x * e * g


DM = [(38, (62, 65, 69)), (43, (62, 67, 71)), (38, (62, 65, 69)), (45, (61, 64, 67))]    # Dm G Dm A7
DMAJ = [(38, (62, 66, 69)), (43, (62, 67, 71)), (45, (61, 64, 69)), (38, (62, 66, 69))]   # D G A D
MOTIF = [(0, 74), (.5, 77), (1, 81), (2, 79), (2.5, 77), (3, 76)]


def playful(music, t0, t1, prog, g=1.0, glock_on=True, stabs=True):
    t, bar = t0, 0
    while t < t1 - .05:
        root, ch = prog[bar % 4]
        place(music, pizz(root, .5, .9), t, g); place(music, pizz(root + 7, .5, .7), t + 2 * BEAT, g)
        if stabs:
            for bt in (1, 3):
                for m in ch:
                    place(music, pizz(m - 12, .3, .28), t + bt * BEAT, g)
        if glock_on and bar % 2 == 0:
            for bt, m in MOTIF:
                if t + bt * BEAT < t1:
                    place(music, glock(m + (1 if prog is DMAJ and m % 12 == 5 else 0), 1.0, .35), t + bt * BEAT, g)
        t += 4 * BEAT; bar += 1


def sneak(music, t0, t1, g=1.0):
    steps, t, i = [38, 38, 41, 40, 39, 38, 36, 37], t0, 0
    while t < t1 - .05:
        place(music, reed(steps[i % 8] + 12, .2, .8), t, g); place(music, pizz(steps[i % 8], .35, .6), t, g)
        t += BEAT; i += 1


def arrange(cues, n):
    """The underscore for one reel: questions, answer, explanation, follow shot."""
    music = np.zeros(n)
    total, shots = cues['total'], cues.get('shots') or [{'start': 0, 'end': cues['total'], 'tr': 'cut'}]
    answer = cues.get('answer')
    answer = min(max(answer, 1.0), total * .5) if answer else min(total * .25, 9.0)
    follow = shots[-1]['start'] if len(shots) > 2 else total * .85
    follow = max(follow, answer + 2.0)
    # the questions: light and curious
    playful(music, 0, max(1.0, answer - .2), DM, .8, glock_on=False)
    # the answer: a held chord and a rising line
    hold = min(3.2, follow - answer)
    place(music, strings((50, 57, 62, 65), max(1.2, hold), .42), answer - .05)
    for k, m in enumerate([62, 65, 69, 72, 74, 77, 81, 84]):
        if k * .11 < hold:
            place(music, glock(m, .9, .26 + k * .02), answer + .15 + k * .11)
    # the explanation: shot by shot, plucks, then a pad with sparse plucks, a tiptoe now and then
    inside = [s for s in shots if s['start'] >= answer + hold - .5 and s['end'] <= follow + .01]
    if not inside and follow - (answer + hold) > 1.5:
        inside = [{'start': answer + hold, 'end': follow}]
    for i, s in enumerate(inside):
        a, b = max(s['start'], answer + hold), s['end']
        if b - a < .8:
            continue
        if i % 3 == 0:
            playful(music, a, b, DM, .6, glock_on=False, stabs=False)
        elif i % 3 == 1:
            place(music, strings((50, 57, 62), b - a + .3, .33), a - .05)
            for k in range(int((b - a) / (BEAT * 1.5))):
                place(music, pizz([38, 45][k % 2], .6, .55), a + .1 + k * BEAT * 1.5)
        else:
            sneak(music, a + .05, b - .1, .85); place(music, strings((50, 56, 62), b - a, .22), a)
    # the follow shot: bright, and a last chord
    playful(music, follow, total - .7, DMAJ, .9)
    place(music, strings((50, 57, 62, 66), 1.2, .5), max(follow, total - 1.3))
    for m in (62, 66, 69, 74):
        place(music, pizz(m - 12, .8, .5), max(follow, total - 1.2)); place(music, glock(m + 12, 1.3, .25), max(follow, total - 1.2))
    return lp(music, 6000)


def effects(cues, n):
    sfx = np.zeros(n)
    shots = cues.get('shots') or []
    for s in shots[:-1]:
        if s.get('tr') == 'whip':
            place(sfx, whoosh(.36), s['end'] - .22, .35)
    for name, at, vol in cues.get('sfx') or []:
        if name in SFX:
            place(sfx, SFX[name](), max(0.0, float(at)), float(vol))
    return sfx


def load_voice(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).astype(np.float64)


def mix(voice, cues):
    n = int((cues['total'] + .05) * SR)
    vo = hp(voice, 90)
    env = lp(np.abs(signal.hilbert(vo)), 20)                     # gentle compression
    vo = vo * np.where(env > .15, (.15 / np.maximum(env, 1e-6)) ** .4, 1.0)
    vo = vo / (np.max(np.abs(vo)) + 1e-9) * .9
    VO = np.zeros(n); VO[:min(n, len(vo))] = vo[:n]
    duck = 1 - .55 * np.clip(lp(np.abs(VO), 6) / .05, 0, 1)      # the music steps back under the voice
    out = VO + arrange(cues, n) * .22 * duck + effects(cues, n) * .7
    fade = np.ones(n); fl = int(.5 * SR); fade[-fl:] = np.linspace(1, 0, fl)
    out *= fade
    return out / (np.max(np.abs(out)) + 1e-9) * .89


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--voice', required=True)
    ap.add_argument('--cues', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    cues = json.load(open(a.cues, encoding='utf-8'))
    out = mix(load_voice(a.voice), cues)
    pcm = (np.clip(out, -1, 1) * 32767).astype('<i2')
    with wave.open(a.out, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.repeat(pcm, 2).tobytes())
    print(f'{a.out}: {len(out) / SR:.2f} s, rms {20 * np.log10(np.sqrt(np.mean(out ** 2)) + 1e-12):.1f} dB, '
          f'{len(cues.get("sfx") or [])} cues, {len(cues.get("shots") or [])} shots')


if __name__ == '__main__':
    sys.exit(main())
