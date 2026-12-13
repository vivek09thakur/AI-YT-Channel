"""Temple-bell rings in the pauses of a narrated video, the way the folk-art story shorts do it (engine/audio/audio.py,
style "bells"): no continuous bed, one soft ring at the start, one just after each sentence that ends in a real pause
(spaced at least BELL_GAP seconds apart), one near the end. Mixed BELL_DB under the voice's loudness, voice untouched.

  python pipeline/bells.py in.mp4 out.mp4          # also works on a plain audio file
"""
import re, subprocess, sys
from pathlib import Path

import numpy as np

SR = 48000
SA = 146.83  # tonic (D3); rings alternate two and one octaves above it
BELL_GAP, BELL_PAUSE, BELL_DB = 5.0, 0.45, -18.0


def _run(cmd, **kw):
    return subprocess.run([str(c) for c in cmd], capture_output=True, check=True, **kw)


def read_mono(path):
    raw = _run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def lufs(x):
    """Integrated loudness (BS.1770, gated) by ffmpeg's ebur128, so the bells sit at a known level under the voice."""
    r = _run(['ffmpeg', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-filter_complex', 'ebur128', '-f', 'null', '-'],
             input=x.astype('<f4').tobytes()).stderr.decode(errors='ignore')
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', r)
    return float(m[-1]) if m else -70.0


def bell(f0, dur=3.0, gain=1.0):
    t = np.arange(int(dur * SR)) / SR
    x = sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, .9), (2.0, .6, 1.2), (2.4, .4, 1.5), (3.0, .3, 1.8), (4.2, .2, 2.5)))
    return x * 0.45 * gain


def pauses(x):
    """Start times (s) of silences >= BELL_PAUSE: 20 ms RMS envelope, threshold 30 dB under its peak."""
    hop = int(0.02 * SR)
    nb = len(x) // hop
    rms = np.sqrt((x[:nb * hop].reshape(nb, hop) ** 2).mean(1))
    quiet = rms < rms.max() * 10 ** (-30 / 20)
    out, i = [], 0
    while i < nb:
        if quiet[i]:
            j = i
            while j < nb and quiet[j]:
                j += 1
            if (j - i) * hop / SR >= BELL_PAUSE and i > 0:
                out.append(i * hop / SR)
            i = j
        else:
            i += 1
    return out


def ring_times(voice, dur):
    times, last = [0.4], 0.4
    for t in pauses(voice):
        if t - last >= BELL_GAP and t < dur - 3.0:
            times.append(t + 0.12)
            last = t
    if dur - 2.6 - last >= 2.5:
        times.append(dur - 2.6)
    return times


def stem(voice, sa=SA):
    """The bells track for a voice track, scaled to BELL_DB under the voice's loudness. Returns (samples, ring count)."""
    n = len(voice)
    out = np.zeros(n)
    times = ring_times(voice, n / SR)
    for k, t in enumerate(times):
        w = bell(sa * (4 if k % 2 == 0 else 3))
        s = int(t * SR)
        e = min(n, s + len(w))
        if s < n:
            out[s:e] += w[:e - s]
    out *= 10 ** ((lufs(voice) + BELL_DB - lufs(out)) / 20)
    return out, len(times)


def add(src, dest, sa=SA):
    """Write `dest` = `src` with the bells mixed in (video copied untouched, audio re-encoded). Returns the ring count."""
    src, dest = Path(src), Path(dest)
    voice = read_mono(src)
    bells, rings = stem(voice, sa)
    wav = dest.with_name(dest.stem + '_bells.wav')
    _run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'pipe:0', str(wav)], input=bells.astype('<f4').tobytes())
    has_video = bool(_run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=codec_type', '-of', 'csv=p=0', src]).stdout.strip())
    maps = ['-map', '0:v', '-c:v', 'copy'] if has_video else []
    _run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', wav, '-filter_complex', '[0:a][1:a]amix=inputs=2:duration=first:normalize=0[a]',
          *maps, '-map', '[a]', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', *(['-movflags', '+faststart'] if has_video else []), dest])
    wav.unlink(missing_ok=True)
    return rings


if __name__ == '__main__':
    print(f'bells: {add(sys.argv[1], sys.argv[2])} rings -> {sys.argv[2]}')
