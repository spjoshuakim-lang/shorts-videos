"""Make narration v1..v8 from spec["voice"], picking the clearest of 18 takes per line with Korean ASR.
usage: python3 tts_best.py spec.json out_dir [only_keys,comma,separated]
Prints per line: key, error rate (0 = perfect), length, what ASR heard. Error > 0.2 means rewrite that line
(spell numbers in Hangul words, e.g. '이억 구천구백만 원'; commas add pauses; avoid tricky words) and rerun with only_keys.
"""
import json, os, re, sys, sherpa_onnx, soundfile as sf
from rapidfuzz.distance import Levenshtein as L
d = '/home/claude/tts/vits-mimic3-ko_KO-kss_low'; a = '/home/claude/tts/sherpa-onnx-zipformer-korean-2024-06-24'
def tts(ns):
    return sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
        vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{d}/ko_KO-kss_low.onnx', lexicon='', tokens=f'{d}/tokens.txt',
        data_dir=f'{d}/espeak-ng-data', noise_scale=ns, noise_scale_w=0.6), num_threads=2)))
asr = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f'{a}/encoder-epoch-99-avg-1.int8.onnx',
    decoder=f'{a}/decoder-epoch-99-avg-1.int8.onnx', joiner=f'{a}/joiner-epoch-99-avg-1.int8.onnx', tokens=f'{a}/tokens.txt', num_threads=2)
norm = lambda s: re.sub(r'[^가-힣0-9]', '', s)
S = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
only = sys.argv[3].split(',') if len(sys.argv) > 3 else None
engines = {ns: tts(ns) for ns in (0.33, 0.5, 0.667)}
for k, (text, ref) in S['voice'].items():
    if only and k not in only: continue
    best = None
    for ns, e in engines.items():
        for sp in (0.95, 1.0, 1.05):
            for _ in range(2):
                g = e.generate(text, sid=0, speed=sp)
                s = asr.create_stream(); s.accept_waveform(g.sample_rate, g.samples); asr.decode_stream(s)
                c = L.normalized_distance(norm(s.result.text), norm(ref))
                if best is None or c < best[0]: best = (c, g, s.result.text)
    sf.write(f'{out}/{k}.wav', best[1].samples, best[1].sample_rate)
    print(k, f'err={best[0]:.2f}', f'{len(best[1].samples) / best[1].sample_rate:.1f}s', best[2], flush=True)
