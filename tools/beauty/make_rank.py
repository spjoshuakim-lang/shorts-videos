"""One command: SPEC.json -> finished vertical beauty RANKING Short ('지금 뜨는 이야기' 화장품 순위·팁) (narration + music + subscribe outro) + thumbnail.
usage (run from the shorts-videos clone, videos branch):
  python3 tools/beauty/make_rank.py SPEC.json OUT_DIR            # full: neural TTS -> render -> music -> mix -> outro
  python3 tools/beauty/make_rank.py SPEC.json OUT_DIR --stills   # after TTS, only preview stills (OUT_DIR/stills/*.jpg) + thumb
  add --reuse-voice to skip TTS when OUT_DIR/voice/*.wav already exist
Outputs: OUT_DIR/final.mp4, OUT_DIR/thumb.jpg (1080x1920), OUT_DIR/timing.json
spec keys: see render_rank.py docstring + voice (default ko-KR-SunHiNeural), rate (+10%), pitch (+0Hz), music (calm|bright|lofi|house), seed, music_gain
★ 2026-12-23 동수 요청("귀여운 캐릭터로 코믹버전, 매번 템플릿(패턴)을 다르게") — 기본이 COMIC 버전입니다.
  spec 에 "style" 이 없으면 "comic" (기존 화면은 "style": "classic"). "template"·"cast"·"voice2" 가 없으면 이 스크립트가
  저장소의 최근 beauty spec(YYYY-MM/*_beauty_*.json)을 보고 겹치지 않게 골라 SPEC.json 에 적어 둡니다(직전 4편과 다른 템플릿,
  직전 3편과 다른 캐릭터 짝). 대화형으로 만들려면 줄마다 "by": "host"|"guest" (render_comic.py 상단·example_spec_comic.json 참고).
  "by" 가 하나도 없으면 진행자 혼자 말하고 게스트는 표정·리액션만 합니다.
COMIC version: spec "style": "comic" -> render_comic.py (cute characters, templates, speech bubbles, sound effects).
  Lines are spoken by the host (voice/rate/pitch) or the guest (voice2/rate2/pitch2, line "by": "guest") — one TTS job per voice.
  With --reuse-voice only missing OUT_DIR/voice/<key>.wav lines are synthesised (rename kept wavs to the new line keys first).
TTS uses tools/tts_cloud.py (GitHub Actions). If it times out, the Actions job may still finish: wait for it, then convert
tts_out/<job>/*.mp3 into OUT_DIR/voice/<key>.wav and rerun with --reuse-voice. Never upload without narration.
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE)
SR = 24000
sys.path.insert(0, HERE)
from render_rank import scenes

TEMPLATES = ("manhwa", "chat", "classroom", "quizshow", "diary")
TOPIC_CHAR = [("lipstick", ("립", "입술", "틴트", "글로스")), ("soap", ("클렌징", "세안", "샴푸", "클렌저", "비누", "폼", "두피", "헤어", "모발")),
              ("tube", ("선크림", "자외선", "선스틱", "선케어", "핸드크림", "튜브")), ("puff", ("쿠션", "파운데이션", "퍼프", "베이스", "메이크업", "브러시", "컨실러")),
              ("bottle", ("세럼", "앰플", "에센스", "토너", "오일", "향수")), ("jar", ("크림", "보습", "바디", "밤")), ("drop", ("수분", "미스트", "물", "건조"))]
HOST_NAME = {"jar": "촉촉쌤", "drop": "방울쌤", "lipstick": "립스쌤", "tube": "쭈욱쌤", "puff": "퐁퐁쌤", "bottle": "세럼쌤", "soap": "몽글쌤"}
GUEST_NAME = {"jar": "크림이", "drop": "방울이", "lipstick": "립이", "tube": "쭈욱이", "puff": "퐁퐁이", "bottle": "세럼이", "soap": "몽글이"}

def resolve_comic(spec, spec_path):
    """default = comic. Fill template / cast / voice2 so they differ from the recent videos, and record them in SPEC.json."""
    if spec.get("style") == "classic": return
    import glob, random
    import chars
    changed = spec.get("style") != "comic"; spec["style"] = "comic"
    repo = os.path.dirname(TOOLS); recent = []
    for p in sorted(glob.glob(os.path.join(repo, "20??-??", "*_beauty_*.json")), key=os.path.basename):
        if os.path.abspath(p) == os.path.abspath(spec_path): continue
        try: d = json.load(open(p, encoding="utf-8"))
        except Exception: continue
        if d.get("style") == "comic": recent.append(d)
    rnd = random.Random(int(spec.get("seed", 7)) * 31 + len(recent))
    if spec.get("template") not in TEMPLATES:
        used = [d.get("template") for d in recent[-4:]]; pairs = {(d.get("format"), d.get("template")) for d in recent[-10:]}
        c1 = [t for t in TEMPLATES if t not in used] or list(TEMPLATES)
        c2 = [t for t in c1 if (spec.get("format", "rank"), t) not in pairs] or c1
        spec["template"] = rnd.choice(c2); changed = True
    cast = spec.get("cast") or {}
    if not (cast.get("host", {}).get("char") in chars.PALETTES and cast.get("guest", {}).get("char") in chars.PALETTES):
        txt = json.dumps({k: spec.get(k) for k in ("title", "hook", "items")}, ensure_ascii=False)
        score = {c: sum(txt.count(w) for w in ws) for c, ws in TOPIC_CHAR}
        recent_pairs = {(d.get("cast", {}).get("host", {}).get("char"), d.get("cast", {}).get("guest", {}).get("char")) for d in recent[-3:]}
        names = list(chars.PALETTES); best = sorted(names, key=lambda c: (-score.get(c, 0), rnd.random()))
        host = cast.get("host", {}).get("char") if cast.get("host", {}).get("char") in names else best[0]
        guests = [g for g in names if g != host and (host, g) not in recent_pairs]; rnd.shuffle(guests)
        guest = cast.get("guest", {}).get("char") if cast.get("guest", {}).get("char") in names else (guests or [g for g in names if g != host])[0]
        hc = rnd.choice(list(chars.PALETTES[host])); gcs = [c for c in chars.PALETTES[guest] if c != hc] or list(chars.PALETTES[guest])
        cast = {"host": dict({"char": host, "name": HOST_NAME[host], "color": hc, "acc": rnd.choice(["glasses", "bowtie", "headband", "bow"])}, **{k: v for k, v in cast.get("host", {}).items() if k != "char"}),
                "guest": dict({"char": guest, "name": GUEST_NAME[guest], "color": rnd.choice(gcs)}, **{k: v for k, v in cast.get("guest", {}).items() if k != "char"})}
        spec["cast"] = cast; changed = True
    if "voice2" not in spec:
        v1 = spec.get("voice", "ko-KR-SunHiNeural"); spec["voice2"] = "ko-KR-InJoonNeural" if "SunHi" in v1 else "ko-KR-SunHiNeural"; changed = True
    if "swap" not in spec: spec["swap"] = rnd.random() < 0.35; changed = True
    if changed:
        json.dump(spec, open(spec_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("comic:", spec["template"], spec["cast"]["host"]["name"], "/", spec["cast"]["guest"]["name"], flush=True)

def run(*a):
    print("+", " ".join(map(str, a))[:200], flush=True); subprocess.run(list(map(str, a)), check=True)

def main():
    spec_path, out = sys.argv[1], sys.argv[2]; flags = sys.argv[3:]
    spec = json.load(open(spec_path, encoding="utf-8")); resolve_comic(spec, spec_path); sc = scenes(spec)
    f = spec.get("format", "rank"); n = len(spec["items"])
    assert (n == 2) if f == "vs" else (3 <= n <= 6), "vs: 2 items, others: 3~6 items"
    os.makedirs(out, exist_ok=True); vdir = f"{out}/voice"; keys = {}
    for i, (_, d) in enumerate(sc):
        assert d.get("lines"), f"scene {i} has no lines"
        for j, l in enumerate(d["lines"]): keys[f"{i:02d}_{j:02d}"] = l["say"]
    comic = spec.get("style") == "comic"
    renderer = f"{HERE}/render_comic.py" if comic else f"{HERE}/render_rank.py"
    need = {k: v for k, v in keys.items() if not ("--reuse-voice" in flags and os.path.exists(f"{vdir}/{k}.wav"))}
    if need:
        who = {}
        if comic:
            from render_comic import line_speakers
            who = line_speakers(spec)
        v1 = spec.get("voice", "ko-KR-SunHiNeural")
        for role in ("host", "guest"):
            part = {k: v for k, v in need.items() if who.get(k, "host") == role}
            if not part: continue
            if role == "host": voice, rate, pitch = v1, spec.get("rate", "+10%"), spec.get("pitch", "+0Hz")
            else: voice, rate, pitch = spec.get("voice2", v1), spec.get("rate2", spec.get("rate", "+10%")), spec.get("pitch2", "+15Hz" if spec.get("voice2", v1) == v1 else "+0Hz")
            vs = f"{out}/voice_spec_{role}.json"; json.dump({"voice": {k: [v, v] for k, v in part.items()}}, open(vs, "w", encoding="utf-8"), ensure_ascii=False)
            run("python3", f"{TOOLS}/tts_cloud.py", vs, vdir, voice, rate, pitch)
    timing = {}; chunks = []
    for i, (kind, d) in enumerate(sc):
        pre = 0.15 if kind == "hook" else 0.35; t = pre; lines = []; parts = [np.zeros(int(SR * pre), np.float32)]
        for j in range(len(d["lines"])):
            x, sr = sf.read(f"{vdir}/{i:02d}_{j:02d}.wav", dtype="float32")
            if x.ndim > 1: x = x.mean(1)
            if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x).astype(np.float32)
            lines.append([t, t + len(x) / SR]); parts.append(x); t += len(x) / SR
            gap = 0.18; parts.append(np.zeros(int(SR * gap), np.float32)); t += gap
        tail = {"summary": 1.0, "cta": 1.0}.get(kind, 0.35)
        parts.append(np.zeros(int(SR * tail), np.float32)); t += tail
        a = np.concatenate(parts); timing[str(i)] = {"dur": len(a) / SR, "lines": lines}; chunks.append(a)
    json.dump(timing, open(f"{out}/timing.json", "w"), indent=1)
    voice = np.concatenate(chunks); voice = voice / (np.max(np.abs(voice)) + 1e-9) * 0.9
    sf.write(f"{out}/voice.wav", voice, SR, subtype="PCM_16"); total = len(voice) / SR
    if "--stills" in flags:
        run("python3", renderer, spec_path, f"{out}/timing.json", out, "--stills"); print(f"stills ok, narration {total:.1f}s"); return
    run("python3", renderer, spec_path, f"{out}/timing.json", out)
    run("python3", f"{TOOLS}/longform/bgm.py", spec.get("music", "bright"), spec.get("seed", 7), total + 1, f"{out}/bgm.wav")
    ins = ["-i", f"{out}/voice.wav", "-i", f"{out}/bgm.wav"]; sfxmix = ""; nin = 2
    if comic and os.path.exists(f"{out}/sfx.json"):
        run("python3", f"{HERE}/sfx.py", f"{out}/sfx.json", total + 1, f"{out}/sfx.wav")
        ins += ["-i", f"{out}/sfx.wav"]; sfxmix = f"[2:a]aresample=48000,volume={spec.get('sfx_gain', 0.9)}[fx];"; nin = 3
    run("ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex",
        "[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=80,volume=1.5,asplit=2[v][sc];"
        f"[1:a]aresample=48000,volume={spec.get('music_gain', 0.2)}[b];[b][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[bd];" + sfxmix +
        ("[v][bd][fx]amix=inputs=3" if nin == 3 else "[v][bd]amix=inputs=2") + ":duration=first:normalize=0,alimiter=limit=0.95[a]", "-map", "[a]", "-c:a", "pcm_s16le", f"{out}/mix.wav")
    run("ffmpeg", "-y", "-loglevel", "error", "-i", f"{out}/video_only.mp4", "-i", f"{out}/mix.wav", "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{out}/body.mp4")
    run("bash", f"{TOOLS}/add_outro.sh", f"{out}/body.mp4", f"{out}/final.mp4", "ko")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{out}/final.mp4"], capture_output=True, text=True).stdout)
    print(f"DONE {out}/final.mp4 {dur:.1f}s {os.path.getsize(f'{out}/final.mp4') / 1e6:.1f}MB")

if __name__ == "__main__":
    main()
