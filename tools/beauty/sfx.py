"""Comic sound effects, synthesised (copyright-free). usage: python3 tools/beauty/sfx.py SFX.json DURATION_SEC OUT.wav
SFX.json = [[time_sec, kind], ...]  kinds: pop whoosh ding buzz boing sparkle tada drum  (written by render_comic.py)"""
import json, sys
import numpy as np, soundfile as sf

SR = 48000

def env(n, a=0.004, d=0.2):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4)); return e

def tone(f, dur, d=0.2, a=0.004, kind="sine"):
    n = int(SR * dur); t = np.arange(n) / SR
    if callable(f): ph = 2 * np.pi * np.cumsum(f(t)) / SR
    else: ph = 2 * np.pi * f * t
    w = np.sin(ph) if kind == "sine" else (np.sign(np.sin(ph)) * 0.6 if kind == "square" else 2 * ((ph / (2 * np.pi)) % 1) - 1)
    return w * env(n, a, d)

def noise(dur, d=0.2, a=0.002, seed=1):
    n = int(SR * dur); return np.random.default_rng(seed).standard_normal(n) * env(n, a, d)

def make(kind):
    if kind == "pop": return 0.22 * tone(lambda t: 520 + 900 * np.minimum(1, t / 0.05), 0.09, d=0.03)
    if kind == "whoosh":
        n = noise(0.42, d=10, seed=3); t = np.arange(len(n)) / SR; e = np.sin(np.pi * t / 0.42) ** 2
        return 0.12 * np.convolve(n * e, np.ones(9) / 9, mode="same")
    if kind == "ding":
        out = np.zeros(int(SR * 1.0))
        for i, f in enumerate((1046.5, 1318.5, 1568.0)):
            s = int(SR * 0.13 * i); x = tone(f, 0.6, d=0.22) + 0.35 * tone(f * 2.01, 0.6, d=0.12); out[s:s + len(x)] += x[:len(out) - s]
        return 0.22 * out
    if kind == "buzz":
        x = tone(lambda t: 150 + 6 * np.sin(2 * np.pi * 9 * t), 0.5, d=0.5, a=0.01, kind="square"); return 0.13 * np.convolve(x, np.ones(5) / 5, mode="same")
    if kind == "boing": return 0.26 * tone(lambda t: 260 + 170 * np.sin(2 * np.pi * 11 * t) * np.exp(-5 * t) + 220 * np.exp(-7 * t), 0.5, d=0.2)
    if kind == "sparkle":
        out = np.zeros(int(SR * 0.7))
        for i, f in enumerate((1760, 2093, 2637, 3136, 3520, 4186)):
            s = int(SR * 0.045 * i); x = tone(f, 0.3, d=0.08); out[s:s + len(x)] += x[:len(out) - s]
        return 0.13 * out
    if kind == "tada":
        out = np.zeros(int(SR * 1.0))
        for j, (s0, dur) in enumerate(((0.0, 0.12), (0.14, 0.8))):
            for f in (523.25, 659.25, 783.99):
                x = tone(f, dur, d=0.35 if j else 0.08, a=0.01, kind="saw"); s = int(SR * s0); out[s:s + len(x)] += x[:len(out) - s]
        return 0.08 * np.convolve(out, np.ones(7) / 7, mode="same")
    if kind == "drum":
        out = np.zeros(int(SR * 0.6))
        for s0, g in ((0.0, 1.0), (0.17, 1.2)):
            x = tone(lambda t: 120 * np.exp(-6 * t) + 55, 0.35, d=0.12) + 0.25 * noise(0.35, d=0.03, seed=int(s0 * 100))
            s = int(SR * s0); out[s:s + len(x)] += g * x[:len(out) - s]
        return 0.3 * out
    return np.zeros(1)

def main():
    ev = json.load(open(sys.argv[1])); dur = float(sys.argv[2]); out = np.zeros(int(SR * (dur + 1)))
    cache = {}
    for t, kind in ev:
        if kind not in cache: cache[kind] = make(kind).astype(np.float32)
        x = cache[kind]; s = int(max(0, t) * SR)
        if s >= len(out): continue
        out[s:s + len(x)] += x[:len(out) - s]
    out = np.clip(out, -0.95, 0.95)
    sf.write(sys.argv[3], np.stack([out, out], 1), SR, subtype="PCM_16")
    print("sfx ok", len(ev), "events")

if __name__ == "__main__":
    main()
