"""Single-line Korean TTS (offline, sherpa-onnx + mimic3 KSS voice). usage: python3 tts_ko.py "text" out.wav [speed]"""
import sys, sherpa_onnx, soundfile as sf
d = '/home/claude/tts/vits-mimic3-ko_KO-kss_low'
cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(
    model=f'{d}/ko_KO-kss_low.onnx', lexicon='', tokens=f'{d}/tokens.txt', data_dir=f'{d}/espeak-ng-data'), num_threads=2))
a = sherpa_onnx.OfflineTts(cfg).generate(sys.argv[1], sid=0, speed=float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
sf.write(sys.argv[2], a.samples, a.sample_rate); print(len(a.samples) / a.sample_rate)
