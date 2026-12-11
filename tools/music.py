#!/usr/bin/env python3
"""Original synthwave loop generator (numpy only, made from scratch, copyright-free).

Usage: python3 music.py out.wav SECONDS [--bpm 100] [--seed N]
Returns the beat length so the renderer can cut slides on the beat.
"""
import argparse
import random
import wave

import numpy as np

SR = 44100


def note_freq(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))
    return e


def saw(f, n, detune=0.0):
    t = np.arange(n) / SR
    out = np.zeros(n)
    for d in (-detune, 0.0, detune):
        ph = (t * f * (1 + d)) % 1.0
        out += 2 * ph - 1
    return out / 3


def lowpass(x, alpha):
    # simple one-pole lowpass
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += alpha * (x[i] - acc)
        y[i] = acc
    return y


def lowpass_fast(x, alpha):
    # vectorised approximation: moving average of width ~1/alpha
    w = max(1, min(int(1 / alpha), len(x)))
    k = np.ones(w) / w
    return np.convolve(x, k, mode="same")[: len(x)]


def kick(n):
    t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 7)


def snare(n, rng):
    t = np.arange(n) / SR
    noise = rng.uniform(-1, 1, n)
    noise = noise - lowpass_fast(noise, 0.2)
    return (0.7 * noise + 0.3 * np.sin(2 * np.pi * 190 * t)) * np.exp(-t * 14)


def hat(n, rng):
    t = np.arange(n) / SR
    noise = rng.uniform(-1, 1, n)
    noise = noise - lowpass_fast(noise, 0.5)
    return noise * np.exp(-t * 45)


PROGRESSIONS = [
    [0, -4, -7, -2],   # i - VI - III - VII (minor feel)
    [0, -2, -4, -5],
    [0, 3, -4, -2],
    [0, -7, -4, -2],
]


def make(seconds, bpm=None, seed=None):
    rng = np.random.default_rng(seed)
    r = random.Random(seed)
    bpm = bpm or r.choice([96, 100, 104, 108])
    beat = 60.0 / bpm
    root = r.choice([45, 47, 48, 50, 52])  # A2..E3
    prog = r.choice(PROGRESSIONS)
    arp_shape = r.choice([[0, 7, 12, 15], [0, 3, 7, 12], [0, 12, 7, 15], [0, 7, 15, 19]])
    n = int(seconds * SR) + SR
    mix = np.zeros(n)
    beat_n = int(beat * SR)
    bars = int(np.ceil(seconds / (beat * 4))) + 1

    k = kick(int(0.4 * SR))
    s = snare(int(0.3 * SR), rng)
    h = hat(int(0.06 * SR), rng)

    for bar in range(bars):
        chord_root = root + prog[bar % len(prog)]
        for b in range(4):
            pos = (bar * 4 + b) * beat_n
            if pos >= n:
                break
            # drums
            seg = mix[pos:pos + len(k)]
            seg += 0.9 * k[:len(seg)]
            if b in (1, 3):
                seg = mix[pos:pos + len(s)]
                seg += 0.45 * s[:len(seg)]
            for e in (0, 1):
                hp = pos + e * beat_n // 2
                seg = mix[hp:hp + len(h)]
                seg += 0.18 * h[:len(seg)]
            # bass: 8th notes
            for e in range(2):
                bp = pos + e * beat_n // 2
                bl = beat_n // 2
                seg = mix[bp:bp + bl]
                if len(seg) == 0:
                    continue
                tone = saw(note_freq(chord_root - 12), len(seg), 0.003)
                tone = lowpass_fast(tone, 0.08)
                seg += 0.35 * tone * env(len(seg), 0.003, 0.18)
            # arp: 16th notes
            for e in range(4):
                ap = pos + e * beat_n // 4
                al = beat_n // 4
                seg = mix[ap:ap + al]
                if len(seg) == 0:
                    continue
                m = chord_root + 12 + arp_shape[(b * 4 + e) % len(arp_shape)]
                tone = saw(note_freq(m), len(seg), 0.006)
                tone = lowpass_fast(tone, 0.25)
                seg += 0.12 * tone * env(len(seg), 0.002, 0.08)
        # pad per bar
        pp = bar * 4 * beat_n
        pl = 4 * beat_n
        seg = mix[pp:pp + pl]
        if len(seg):
            pad = np.zeros(len(seg))
            for iv in (0, 3, 7):
                pad += saw(note_freq(chord_root + 12 + iv), len(seg), 0.01)
            pad = lowpass_fast(pad, 0.05)
            t = np.arange(len(seg)) / SR
            pad *= np.minimum(1, t / 0.4) * np.minimum(1, (len(seg) / SR - t) / 0.3)
            seg += 0.07 * pad

    mix = mix[: int(seconds * SR)]
    # simple echo
    d = int(beat * 0.75 * SR)
    echo = np.zeros_like(mix)
    echo[d:] = mix[:-d] * 0.25
    mix = mix + echo
    # fades + normalise
    fade = int(0.8 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix[: int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))
    mix = np.tanh(mix * 1.2)
    mix /= max(1e-6, np.max(np.abs(mix))) / 0.85
    return mix, beat


def write_wav(path, mix):
    stereo = np.stack([mix, mix], axis=1)
    data = (stereo * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("seconds", type=float)
    ap.add_argument("--bpm", type=int)
    ap.add_argument("--seed", type=int)
    a = ap.parse_args()
    mix, beat = make(a.seconds, a.bpm, a.seed)
    write_wav(a.out, mix)
    print(f"beat={beat:.4f}")
