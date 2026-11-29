"""Synthesize an ORIGINAL music bed that follows the film's structure, so there is nothing to license.

    <python with numpy, scipy, soundfile> scripts/make_bed.py samples/bed.wav --bpm 120 --duration 18 \
        --lift 3.0 --breakdown 10.5 --peak 11.0 --end 14.0

Structure (references/sound-design.md): sparse pad intro, a lift on the hook's hit, product beats on a four-on-the-floor
pulse, a short breakdown (about -7 dB) before the peak, the biggest section for the peak montage, one big hit on the end
card and a long tail. Everything lands on the beat grid, so picture cuts on the beat line up with the music.
For a real campaign use a licensed track (Pixabay Content License tracks work; log each in sfx/CREDITS.md) and the same
structure; pass its offset to scripts/master.py.
"""
import argparse

import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter

SR = 48000
rng = np.random.default_rng(7)


def lp(x, f, order=2):
    b, a = butter(order, f / (SR / 2), "low"); return lfilter(b, a, x)


def hp(x, f, order=2):
    b, a = butter(order, f / (SR / 2), "high"); return lfilter(b, a, x)


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-t / decay)


def kick(n=int(0.35 * SR)):
    t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.12)


def snare(n=int(0.25 * SR)):
    return hp(rng.standard_normal(n), 1800) * env(n, 0.001, 0.07) * 0.6


def hat(n=int(0.08 * SR)):
    return hp(rng.standard_normal(n), 7000) * env(n, 0.001, 0.02) * 0.35


def pluck(freq, n=int(0.5 * SR)):
    t = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * freq * k * t) / k for k in (1, 2, 3)) * env(n, 0.002, 0.16)
    return lp(y, 3200)


def bass(freq, n=int(0.45 * SR)):
    t = np.arange(n) / SR
    y = (2 * ((freq * t) % 1) - 1) * 0.6 + np.sin(2 * np.pi * freq * t)
    return lp(y, 420) * env(n, 0.004, 0.25)


def pad(freqs, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    y = sum(sum((2 * (((f * (1 + d)) * t) % 1) - 1) for d in (-0.004, 0.0, 0.004)) for f in freqs)
    return lp(y, 1400) * 0.05


def hz(note):  # midi -> Hz
    return 440.0 * 2 ** ((note - 69) / 12)


def put(buf, y, t, gain=1.0):
    s = int(t * SR)
    if s < 0 or s >= len(buf):
        return
    e = min(len(buf), s + len(y)); buf[s:e] += y[: e - s] * gain


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("--bpm", type=float, default=120); ap.add_argument("--duration", type=float, default=18)
    ap.add_argument("--lift", type=float, default=3.0); ap.add_argument("--breakdown", type=float, default=10.5)
    ap.add_argument("--peak", type=float, default=11.0); ap.add_argument("--end", type=float, default=14.0)
    a = ap.parse_args()
    beat = 60 / a.bpm
    buf = np.zeros(int((a.duration + 1) * SR))
    chords = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]          # Am F C G, a bar each (4 beats)
    bar = 4 * beat
    # pad: the whole film, swelling into the lift, thin in the breakdown, long tail
    for b in range(int(a.duration / bar) + 2):
        t0 = b * bar
        ch = chords[b % 4]
        g = 0.5 if t0 < a.lift else 1.0
        if a.breakdown <= t0 < a.peak:
            g *= 0.5
        put(buf, pad([hz(m) for m in ch], bar + 0.6), t0, g)
    # pulse: kick on every beat from the lift, hats on the off-beats, bass on the root, plucks as a 8th-note arp
    beats = int(a.duration / beat)
    for i in range(beats):
        t = i * beat
        if t < a.lift or t >= a.end + 0.25:
            continue
        in_break = a.breakdown <= t < a.peak
        peak = a.peak <= t < a.end
        if not in_break:
            put(buf, kick(), t, 0.9 if peak else 0.7)
            put(buf, hat(), t + beat / 2, 0.8 if peak else 0.5)
        if peak and i % 2 == 1:
            put(buf, snare(), t, 0.8)
        ch = chords[(int(t / bar)) % 4]
        put(buf, bass(hz(ch[0] - 12)), t, 0.0 if in_break else 0.8)
        for k in range(2):
            note = ch[(i * 2 + k) % 3] + (12 if k else 0)
            put(buf, pluck(hz(note)), t + k * beat / 2, 0.16 if not in_break else 0.07)
    # the end card: one big hit, then the tail
    put(buf, kick() * 1.0, a.end, 1.0)
    put(buf, lp(rng.standard_normal(int(1.2 * SR)), 900) * env(int(1.2 * SR), 0.01, 0.5) * 0.4, a.end, 1.0)
    buf = buf[: int(a.duration * SR)]
    fade = int(2.4 * SR)
    buf[-fade:] *= np.linspace(1, 0, fade)
    buf /= max(1e-9, np.max(np.abs(buf))) / 0.8
    sf.write(a.out, np.stack([buf, buf], axis=1).astype(np.float32), SR, subtype="PCM_24")
    print(f"bed: {a.bpm:.0f} BPM, {a.duration:.1f} s -> {a.out}")


if __name__ == "__main__":
    main()
