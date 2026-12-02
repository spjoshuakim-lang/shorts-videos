"""Original, royalty-free trend-style beat + SFX synthesizer (no samples, no copyrighted material).
usage: python3 music.py STYLE SEED cues.json out.wav
STYLE: phonk | lofi | trap | house | jersey
"""
import json, sys, wave
import numpy as np

SR = 44100
NOTE = lambda m: 440.0 * 2 ** ((m - 69) / 12)

def env(n, a=0.003, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1) * np.exp(-t / d)

def osc(freq, dur, kind="sine", a=0.003, d=0.2):
    n = int(dur * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(np.broadcast_to(freq, n)) / SR
    if kind == "sine": s = np.sin(ph)
    elif kind == "square": s = np.sign(np.sin(ph)) * 0.6
    elif kind == "saw": s = 2 * ((ph / (2 * np.pi)) % 1) - 1
    elif kind == "tri": s = 2 * np.abs(2 * ((ph / (2 * np.pi)) % 1) - 1) - 1
    return s * env(n, a, d)

def lp(x, k=8):  # cheap low-pass
    return np.convolve(x, np.ones(k) / k, mode="same")

def kick(punch=1.0):
    n = int(0.4 * SR); t = np.arange(n) / SR
    f = 150 * np.exp(-t * 25 * punch) + 42
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)

def snare(tone=200):
    n = int(0.22 * SR)
    return (np.random.randn(n) * 0.7 + osc(tone, 0.22, "tri", d=0.05)[:n]) * env(n, 0.001, 0.07)

def clap():
    n = int(0.25 * SR); x = np.random.randn(n) * env(n, 0.001, 0.08)
    return lp(x, 3) - lp(x, 30)

def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR); x = np.random.randn(n)
    return (x - lp(x, 4)) * env(n, 0.001, 0.06 if open_ else 0.015) * 0.5

def bass808(m, dur, slide_to=None):
    n = int(dur * SR); t = np.arange(n) / SR
    f = np.full(n, NOTE(m))
    if slide_to is not None:
        f = NOTE(m) + (NOTE(slide_to) - NOTE(m)) * np.minimum(t / 0.08, 1)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR)
    s = np.tanh(s * 2.2) * np.minimum(t / 0.004, 1) * np.exp(-t / max(dur * 0.9, 0.2))
    return s

def cowbell(m, dur=0.18):
    return (osc(NOTE(m), dur, "square", d=0.08) + osc(NOTE(m) * 1.48, dur, "square", d=0.06)) * 0.5

def chord(ms, dur, kind="saw", d=0.6):
    return lp(sum(osc(NOTE(x), dur, kind, a=0.01, d=d) for x in ms) / len(ms), 20)

STYLES = {  # bpm, root midi
    "phonk": (130, 41), "lofi": (82, 45), "trap": (142, 42), "house": (124, 45), "jersey": (145, 43),
}
MINOR_PROGS = [[0, 8, 3, 10], [0, 5, 8, 7], [0, 10, 8, 7], [0, 3, 8, 10]]

def build(style, seed, dur):
    rng = np.random.default_rng(seed); np.random.seed(seed)
    bpm, root = STYLES[style]
    beat = 60 / bpm; s16 = beat / 4
    n = int(dur * SR); mix = np.zeros(n + SR * 2)
    def add(sig, at, g=1.0):
        i = int(at * SR)
        if i >= n: return
        j = min(len(mix), i + len(sig)); mix[i:j] += sig[: j - i] * g
    prog = MINOR_PROGS[rng.integers(len(MINOR_PROGS))]
    scale = [0, 3, 5, 7, 10, 12, 15]
    mel = [scale[i] for i in rng.integers(0, len(scale), 16)]
    bars = int(dur / (beat * 4)) + 1
    for b in range(bars):
        t0 = b * beat * 4; deg = prog[b % 4]; r = root + deg
        if style == "phonk":
            for s in range(16):
                t = t0 + s * s16
                if s in (0, 6, 10): add(kick(), t, 0.9)
                if s in (4, 12): add(clap(), t, 0.6)
                add(hat(), t, 0.35 if s % 2 else 0.5)
                if rng.random() < 0.65: add(cowbell(r + 36 + mel[s]), t, 0.28)
            add(bass808(r, beat * 2.5), t0, 0.7)
            add(bass808(r + 7, beat * 1.5, slide_to=r), t0 + beat * 2.5, 0.6)
        elif style == "lofi":
            for s in range(16):
                t = t0 + s * s16 + (s16 * 0.12 if s % 2 else 0)  # swing
                if s in (0, 10): add(kick(0.6), t, 0.7)
                if s in (4, 12): add(lp(snare(180), 6), t, 0.45)
                if s % 2 == 0: add(lp(hat(), 3), t, 0.25)
            add(chord([r + 24, r + 27, r + 31, r + 34], beat * 4, "tri", d=1.5), t0, 0.35)
            add(osc(NOTE(r + 12), beat * 4, "sine", d=1.2), t0, 0.3)
        elif style == "trap":
            for s in range(16):
                t = t0 + s * s16
                if s in (0, 7, 10): add(kick(), t, 0.85)
                if s == 8: add(clap(), t, 0.5); add(snare(220), t, 0.5)
                add(hat(), t, 0.35)
                if s in (13, 14, 15):  # hat roll
                    for k in range(3): add(hat(), t + k * s16 / 3, 0.25)
            add(bass808(r, beat * 3.5), t0, 0.75)
            add(lp(osc(NOTE(r + 24 + mel[b % 16]), beat * 2, "saw", d=0.8), 12), t0, 0.15)
        elif style == "house":
            for s in range(16):
                t = t0 + s * s16
                if s % 4 == 0: add(kick(0.8), t, 0.85)
                if s % 4 == 2: add(hat(True), t, 0.4)
                if s in (4, 12): add(clap(), t, 0.45)
                if s in (3, 6, 11, 14): add(chord([r + 24, r + 27, r + 31], s16 * 1.5, "saw", d=0.12), t, 0.3)
            for s in (2, 6, 10, 14): add(osc(NOTE(r), s16 * 1.8, "saw", d=0.15), t0 + s * s16, 0.35)
        elif style == "jersey":
            pat = [0, 3, 6, 8, 10, 11, 14]  # bouncy jersey-club kick pattern
            for s in range(16):
                t = t0 + s * s16
                if s in pat: add(kick(), t, 0.8)
                if s in (4, 12): add(clap(), t, 0.5)
                if s % 2: add(hat(), t, 0.3)
            add(bass808(r, beat * 2), t0, 0.6); add(bass808(r + 3, beat * 2), t0 + beat * 2, 0.6)
            add(lp(osc(NOTE(r + 36 + mel[b % 16]), s16, "square", d=0.06), 4), t0 + beat, 0.2)
    return mix[:n]

def sfx(kind):
    if kind == "tick":
        return osc(1300 + np.random.randint(-150, 150), 0.12, "sine", 0.002, 0.03)
    n = int(0.9 * SR); t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * (60 * np.exp(-t * 3) + 35) * t) * np.exp(-t * 3)
    w = int(0.3 * SR); noise = lp(np.random.randn(w), 6) * np.sin(np.linspace(0, np.pi, w)) * 0.8
    return np.concatenate([noise, sub])  # whoosh then hit (caller shifts by 0.3s)

def main(style, seed, cues_path, out):
    c = json.load(open(cues_path)); dur = c["duration"] + 0.3
    music = build(style, int(seed), dur)
    music = music / (np.max(np.abs(music)) + 1e-9) * 0.6
    fx = np.zeros_like(music)
    for at, kind in c["cues"]:
        s = sfx(kind); at = at - (0.3 if kind == "impact" else 0)
        i = max(0, int(at * SR)); j = min(len(fx), i + len(s)); fx[i:j] += s[: j - i] * (0.5 if kind == "tick" else 0.8)
    mix = music + fx
    mix = np.tanh(mix * 1.2); mix = mix / np.max(np.abs(mix)) * 0.89
    f = int(0.25 * SR); mix[:f] *= np.linspace(0, 1, f); f = int(0.7 * SR); mix[-f:] *= np.linspace(1, 0, f)
    with wave.open(out, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    print("ok", style, seed)

if __name__ == "__main__":
    main(*sys.argv[1:5])
