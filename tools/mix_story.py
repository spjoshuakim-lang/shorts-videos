"""Mix narration + original synthesized beat (ducked under voice) + SFX.
usage: python3 mix_story.py STYLE SEED timeline.json out.wav
"""
import json, sys, wave, os
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from music import build, sfx, SR

def read_wav(p):
    with wave.open(p) as w:
        sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        x = np.frombuffer(w.readframes(n), dtype=np.int16 if sw == 2 else np.int32).astype(np.float64)
    x = x.reshape(-1, ch).mean(1) / (32768.0 if sw == 2 else 2 ** 31)
    if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
    return x

def main(style, seed, tl_path, out):
    tl = json.load(open(tl_path)); dur = tl["duration"]; n = int(dur * SR)
    music = build(style, int(seed), dur + 0.5)[:n]
    music = music / (np.max(np.abs(music)) + 1e-9)
    voice = np.zeros(n); active = np.zeros(n)
    for at, p in tl["voices"]:
        v = read_wav(p); v = v / (np.max(np.abs(v)) + 1e-9) * 0.95
        i = int(at * SR); j = min(n, i + len(v)); voice[i:j] += v[: j - i]; active[i:j] = 1
    k = int(0.25 * SR)  # smooth ducking envelope
    env = np.convolve(active, np.ones(k) / k, mode="same")
    gain = 0.30 - 0.20 * env  # 0.30 when silent, 0.10 under voice
    fx = np.zeros(n)
    for at, kind in tl["cues"]:
        s = sfx(kind); at = at - (0.3 if kind == "impact" else 0)
        i = max(0, int(at * SR)); j = min(n, i + len(s)); fx[i:j] += s[: j - i] * (0.25 if kind == "tick" else 0.45)
    mix = music * gain + fx + voice
    mix = np.tanh(mix * 1.1); mix = mix / np.max(np.abs(mix)) * 0.92
    f = int(0.15 * SR); mix[:f] *= np.linspace(0, 1, f); f = int(0.6 * SR); mix[-f:] *= np.linspace(1, 0, f)
    with wave.open(out, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    print("ok", style, seed, round(dur, 1))

if __name__ == "__main__":
    main(*sys.argv[1:5])
