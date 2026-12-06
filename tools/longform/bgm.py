"""Background music for long-form videos (self-synthesised, copyright-free).
usage: python3 tools/longform/bgm.py STYLE SEED DURATION_SEC OUT.wav
STYLE: calm (soft pad + plucks + light beat, news/finance feel), bright (major key, upbeat 112bpm),
       lofi / house (from tools/music.py, quieter mix). SEED changes key, chord progression and arp pattern.
"""
import os, sys
import numpy as np, soundfile as sf

SR = 44100
PROGS_MINOR = [[0, -4, 3, -2], [0, -2, -4, -5], [0, 3, -4, -2], [0, -4, -2, -5]]   # Am F C G etc. (semitones from root)
PROGS_MAJOR = [[0, 7, 9, 5], [0, 5, 9, 7], [0, 9, 5, 7], [5, 7, 0, 9]]

def note(m): return 440 * 2 ** ((m - 69) / 12)

def synth(style, seed, dur):
    rng = np.random.default_rng(seed)
    major = style == 'bright'
    bpm = 112 if major else rng.choice([92, 96, 100])
    beat = 60 / bpm; N = int(SR * dur); L = np.zeros(N + SR * 4); R = np.zeros(N + SR * 4)
    root = 57 + int(rng.integers(-3, 4))
    prog = (PROGS_MAJOR if major else PROGS_MINOR)[int(rng.integers(0, 4))]
    third = 4 if major else 3
    def add(start, sig, pan=0.5):
        s = int(start * SR); e = min(len(L), s + len(sig))
        if s >= len(L): return
        L[s:e] += sig[:e - s] * (1 - pan); R[s:e] += sig[:e - s] * pan
    def env(n, a, r):
        e = np.ones(n); ai = max(1, int(a * SR)); ri = max(1, int(r * SR)); e[:ai] = np.linspace(0, 1, ai); e[-ri:] *= np.linspace(1, 0, ri); return e
    arp_pat = rng.permutation([0, 1, 2, 3, 4, 2, 1, 3])
    bars = int(dur / (4 * beat)) + 2
    for b in range(bars):
        t0 = b * 4 * beat; r0 = root + prog[b % 4]
        q = 4 if (prog[b % 4] in (5, 7) and major) else third
        ch = [r0, r0 + q, r0 + 7, r0 + 12]
        n = int(4 * beat * SR) + int(0.5 * SR); t = np.arange(n) / SR
        pad = np.zeros(n)
        for m in ch[:3]:
            for det in (-0.1, 0.1):
                ff = note(m) * 2 ** (det / 12)
                pad += sum(np.sin(2 * np.pi * ff * k * t + rng.random() * 6) / k ** 1.7 for k in range(1, 6))
        add(t0, pad * env(n, 0.6, 0.8) * 0.032)
        bt = np.arange(int(beat * 2 * SR)) / SR; fb = note(r0 - 12)
        for k in (0, 2):
            add(t0 + k * beat, (np.sin(2 * np.pi * fb * bt) + 0.3 * np.sin(4 * np.pi * fb * bt)) * np.exp(-bt * 1.8) * 0.15)
        if b >= 2:
            arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[3] + 12, ch[1] + 24]
            for i in range(8):
                f = note(arp[arp_pat[i] % len(arp)]); pt = np.arange(int(0.45 * SR)) / SR
                add(t0 + i * beat / 2, (np.sin(2 * np.pi * f * pt) + 0.25 * np.sin(4 * np.pi * f * pt)) * np.exp(-pt * 9) * 0.042, 0.3 + 0.4 * (i % 2))
        if b >= 4:
            for k in range(4):
                kt = np.arange(int(0.3 * SR)) / SR
                if k in (0, 2) or (major and k == 3):
                    f = 60 + 90 * np.exp(-kt * 30); ph = 2 * np.pi * np.cumsum(f) / SR
                    add(t0 + k * beat, np.sin(ph) * np.exp(-kt * 9) * 0.26)
                else:
                    add(t0 + k * beat, rng.standard_normal(len(kt)) * np.exp(-kt * 22) * 0.055)
                hn = int(0.06 * SR); hh = np.diff(rng.standard_normal(hn), prepend=0) * np.exp(-np.arange(hn) / SR * 60) * 0.028
                add(t0 + (k + 0.5) * beat, hh, 0.65)
    m = np.stack([L[:N], R[:N]], 1)
    return m

def build(style, seed, dur):
    if style in ('calm', 'bright'):
        m = synth(style, seed, dur)
    else:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
        import music
        x = music.build(style, int(seed), dur)
        if music.SR != SR: x = np.interp(np.arange(int(len(x) * SR / music.SR)) * music.SR / SR, np.arange(len(x)), x)
        x = x[:int(dur * SR)]; m = np.stack([x, x], 1)
    f = int(SR * 4); m[-f:] *= np.linspace(1, 0, f)[:, None]; f = int(SR * 1.5); m[:f] *= np.linspace(0, 1, f)[:, None]
    return m / (np.max(np.abs(m)) + 1e-9) * 0.85

if __name__ == '__main__':
    style, seed, dur, out = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    sf.write(out, build(style, seed, dur).astype(np.float32), SR); print('bgm ok', style, seed)
