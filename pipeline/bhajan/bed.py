"""The sound bed of a bhajan short, made from numbers: a tanpura drone, a soft pad and temple bells under the recited verses.

Nothing here is a recording, so nothing can be claimed: the tanpura is additive synthesis of plucked strings (Pa, Sa, Sa,
low Sa, the classic tuning) whose harmonics sweep the way a jawari bridge makes them, the pad is three slow sines, the bells
are pipeline/bells.py rung in the pauses of the voice. Levels are set in LUFS with ffmpeg's ebur128 (bells.lufs), so the
voice sits at VOICE_LUFS and the bed BED_DB under it whatever edge-tts delivered.

  mix(voice_wav, out_wav, sa=146.83)   # voice (mono, any rate) -> out (48 kHz mono) with the bed and the bells
"""
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bells  # noqa: E402

SR = bells.SR
VOICE_LUFS, BED_DB, PAD_DB = -16.0, -13.0, -8.0  # bed under the voice, pad under the tanpura
REVERB = 'aecho=0.8:0.55:38|76|121:0.20|0.12|0.06'  # a hint of temple stone around the voice


def pluck(f0, dur, t0=0.0, n_harm=22, gain=1.0):
    """One tanpura string: harmonics with a formant that sweeps from the 9th harmonic down to the 2nd over the first
    seconds (the jawari "sweep"), higher harmonics dying sooner, a touch of inharmonicity so it does not sound like an organ."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    sweep = 2.0 + 7.0 * np.exp(-t / 1.6)
    for k in range(1, n_harm + 1):
        fk = f0 * k * (1 + 0.00035 * k * k)
        if fk > SR / 2 - 500:
            break
        formant = np.exp(-((k - sweep) / 3.2) ** 2) + 0.22
        a = formant * (1.0 / k ** 0.55) * np.exp(-t * (0.42 + 0.11 * k))
        x += a * np.sin(2 * np.pi * fk * t + 0.7 * k)
    attack = np.clip(t / 0.012, 0, 1)
    return x * attack * 0.08 * gain


def tanpura(dur, sa=146.83, cycle=4.4):
    """Pa (low), Sa, Sa (slightly detuned), low Sa, plucked one after another every cycle/4 seconds, each ringing ~7 s."""
    n = int(dur * SR) + SR
    out = np.zeros(n)
    strings = [(sa * 0.75, 0.9), (sa, 1.0), (sa * 1.0017, 1.0), (sa * 0.5, 1.1)]
    t, i = 0.3, 0
    ring = 7.0
    while t < dur:
        f, g = strings[i % 4]
        w = pluck(f, ring, gain=g)
        s = int(t * SR)
        e = min(n, s + len(w))
        out[s:e] += w[:e - s]
        t += cycle / 4 * (1 + 0.04 * np.sin(i * 1.7))  # a human hand is not a metronome
        i += 1
    return out[:int(dur * SR)]


def pad(dur, sa=146.83):
    n = int(dur * SR)
    t = np.arange(n) / SR
    lfo = 0.5 + 0.5 * np.sin(2 * np.pi * t / 11.0)
    x = (np.sin(2 * np.pi * sa * t) * 0.5 + np.sin(2 * np.pi * sa * 2 * t) * (0.25 + 0.15 * lfo)
         + np.sin(2 * np.pi * sa * 1.5 * t) * 0.18 * (1 - lfo))
    return x * 0.05


def fade(x, s_in=2.0, s_out=2.5):
    n = len(x)
    a, b = min(n, int(s_in * SR)), min(n, int(s_out * SR))
    env = np.ones(n)
    env[:a] = np.linspace(0, 1, a)
    env[n - b:] = np.minimum(env[n - b:], np.linspace(1, 0, b))
    return x * env


def _gain_to(x, target_lufs):
    cur = bells.lufs(x)
    if cur < -60:
        return x
    return x * 10 ** ((target_lufs - cur) / 20)


def write_wav(path, x):
    bells._run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'pipe:0', str(path)],
               input=x.astype('<f4').tobytes())


def with_reverb(src, dst):
    bells._run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-af', REVERB, '-ar', str(SR), '-ac', '1', str(dst)])


def mix(voice_wav, out_wav, sa=146.83, tail=0.0):
    """Write out_wav = voice (with a little reverb) + tanpura + pad + bells. `tail` seconds of bed-only are appended
    (the voice is padded with silence). Returns (duration s, bell count)."""
    voice_wav, out_wav = Path(voice_wav), Path(out_wav)
    rev = out_wav.with_name(out_wav.stem + '_rev.wav')
    with_reverb(voice_wav, rev)
    voice = bells.read_mono(rev)
    rev.unlink(missing_ok=True)
    if tail > 0:
        voice = np.concatenate([voice, np.zeros(int(tail * SR))])
    voice = _gain_to(voice, VOICE_LUFS)
    dur = len(voice) / SR
    drone = _gain_to(tanpura(dur, sa), VOICE_LUFS + BED_DB)
    soft = _gain_to(pad(dur, sa), VOICE_LUFS + BED_DB + PAD_DB)
    bed = fade(drone[:len(voice)] + soft[:len(voice)])
    rings, n_bells = bells.stem(voice, sa)
    out = voice + bed + rings
    peak = float(np.abs(out).max())
    if peak > 0.97:  # soft limit instead of clipping (bells on a loud syllable)
        out = np.tanh(out / peak * 1.4) / np.tanh(1.4) * 0.97
    write_wav(out_wav, out)
    return dur, n_bells


if __name__ == '__main__':
    d, b = mix(sys.argv[1], sys.argv[2])
    print(f'bed: {d:.1f}s, {b} bells -> {sys.argv[2]}')
