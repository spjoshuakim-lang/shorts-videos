"""One command: SPEC.json -> finished long-form outlook video (16:9) + thumbnail + chapters.
usage (run from the shorts-videos clone, videos branch):
  python3 tools/longform/make_lo.py SPEC.json OUT_DIR            # full: neural TTS -> render -> music -> mix
  python3 tools/longform/make_lo.py SPEC.json OUT_DIR --stills   # after TTS, only preview stills (OUT_DIR/stills/*.jpg)
  add --reuse-voice to skip TTS when OUT_DIR/voice/*.wav already exist (e.g. after fixing visuals)
Outputs in OUT_DIR: final.mp4, thumb.jpg, chapters.txt (YouTube 목차), timing.json, stills/ (with --stills)
spec keys: see render_lo.py docstring + voice (default ko-KR-SunHiNeural), rate (+8%), music (calm|bright|lofi|house), seed
Exit code != 0 on failure (TTS failure included: then retry once; do not upload a video without narration).
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE)
TYPES = {'hook', 'cards', 'line_chart', 'range_bars', 'bars', 'flow', 'timeline', 'pros_cons', 'checklist', 'big_number', 'outro'}
SR = 24000

def run(*a, **kw):
    print('+', ' '.join(map(str, a))[:200], flush=True); subprocess.run(list(map(str, a)), check=True, **kw)

def validate(spec):
    ids = [s['id'] for s in spec['scenes']]
    assert len(ids) == len(set(ids)), 'duplicate scene ids'
    for s in spec['scenes']:
        assert s['type'] in TYPES, f"unknown type {s['type']}"
        assert s['lines'], f"scene {s['id']} has no lines"
        for l in s['lines']: assert l.get('say'), f"scene {s['id']} line without say"
    assert spec['scenes'][0]['type'] == 'hook' and spec['scenes'][-1]['type'] == 'outro', 'first scene must be hook, last outro'
    assert len(spec['scenes'][-1]['lines']) >= 4, 'outro needs >= 4 lines (vs, comment, blog, subscribe)'

def main():
    spec_path, out = sys.argv[1], sys.argv[2]; flags = sys.argv[3:]
    spec = json.load(open(spec_path, encoding='utf-8')); validate(spec)
    os.makedirs(out, exist_ok=True); vdir = f'{out}/voice'
    keys = {}
    for i, s in enumerate(spec['scenes']):
        for j, l in enumerate(s['lines']): keys[f'{i:02d}_{j:02d}'] = l['say']
    if not ('--reuse-voice' in flags and all(os.path.exists(f'{vdir}/{k}.wav') for k in keys)):
        vs = f'{out}/voice_spec.json'; json.dump({'voice': {k: [v, v] for k, v in keys.items()}}, open(vs, 'w', encoding='utf-8'), ensure_ascii=False)
        run('python3', f'{TOOLS}/tts_cloud.py', vs, vdir, spec.get('voice', 'ko-KR-SunHiNeural'), spec.get('rate', '+8%'))
    # timing + narration track
    timing = {}; chunks = []
    for i, s in enumerate(spec['scenes']):
        pre = 0.4 if s['type'] == 'hook' else 0.7; t = pre; lines = []; parts = [np.zeros(int(SR * pre), np.float32)]
        for j in range(len(s['lines'])):
            x, sr = sf.read(f'{vdir}/{i:02d}_{j:02d}.wav', dtype='float32')
            if x.ndim > 1: x = x.mean(1)
            if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x).astype(np.float32)
            lines.append([t, t + len(x) / SR]); parts.append(x); t += len(x) / SR
            gap = 0.35; parts.append(np.zeros(int(SR * gap), np.float32)); t += gap
        tail = 1.6 if s['type'] == 'outro' else 0.8
        parts.append(np.zeros(int(SR * tail), np.float32)); t += tail
        a = np.concatenate(parts); timing[s['id']] = {'dur': len(a) / SR, 'lines': lines}; chunks.append(a)
    json.dump(timing, open(f'{out}/timing.json', 'w'), indent=1)
    voice = np.concatenate(chunks); voice = voice / (np.max(np.abs(voice)) + 1e-9) * 0.9
    sf.write(f'{out}/voice.wav', voice, SR, subtype='PCM_16')
    total = len(voice) / SR
    # chapters
    c = 0.0; ch = []
    for s in spec['scenes']:
        label = s.get('chapter') or s.get('title') or ((('Intro', 'Outro') if spec.get('lang') == 'en' else ('인트로', '마무리'))[0 if s['type'] == 'hook' else 1])
        ch.append(f'{int(c // 60)}:{int(c % 60):02d} {label}'); c += timing[s['id']]['dur']
    open(f'{out}/chapters.txt', 'w', encoding='utf-8').write('\n'.join(ch) + '\n')
    run('python3', f'{HERE}/thumb_lo.py', spec_path, f'{out}/thumb.jpg')
    if '--stills' in flags:
        run('python3', f'{HERE}/render_lo.py', spec_path, f'{out}/timing.json', out, '--stills'); print('stills in', f'{out}/stills'); return
    ids = [s['id'] for s in spec['scenes']]
    half = [ids[0::2], ids[1::2]]
    ps = [subprocess.Popen(['python3', f'{HERE}/render_lo.py', spec_path, f'{out}/timing.json', out] + h) for h in half if h]
    if any(p.wait() for p in ps): sys.exit('render failed')
    open(f'{out}/vlist.txt', 'w').write(''.join(f"file 'scenes/{i}.mp4'\n" for i in ids))
    run('ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{out}/vlist.txt', '-c', 'copy', f'{out}/video_only.mp4')
    run('python3', f'{HERE}/bgm.py', spec.get('music', 'calm'), spec.get('seed', 7), total + 1, f'{out}/bgm.wav')
    run('ffmpeg', '-y', '-loglevel', 'error', '-i', f'{out}/voice.wav', '-i', f'{out}/bgm.wav', '-filter_complex',
        '[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=80,volume=1.5,asplit=2[v][sc];'
        f'[1:a]aresample=48000,volume={spec.get("music_gain", 0.22)}[b];[b][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[bd];'
        '[v][bd]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]', '-map', '[a]', '-c:a', 'pcm_s16le', f'{out}/mix.wav')
    run('ffmpeg', '-y', '-loglevel', 'error', '-i', f'{out}/video_only.mp4', '-i', f'{out}/mix.wav', '-map', '0:v', '-map', '1:a',
        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{out}/final.mp4')
    size = os.path.getsize(f'{out}/final.mp4') / 1e6
    print(f'DONE {out}/final.mp4 {total:.1f}s {size:.1f}MB'); print(open(f'{out}/chapters.txt', encoding='utf-8').read())

if __name__ == '__main__':
    main()
