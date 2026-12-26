"""Natural Korean narration (Microsoft neural voice) made by GitHub Actions, for render_story.py / render_outlook.py.

usage: python3 tools/tts_cloud.py SPEC.json VOICE_DIR [VOICE] [RATE] [PITCH]   (PITCH e.g. "+12Hz", default "+0Hz")
  - reads spec["voice"] = {v1: [text, asr_ref], ...} (or {v1: "text"}) and writes VOICE_DIR/<key>.wav (24 kHz mono PCM16)
  - VOICE default ko-KR-SunHiNeural (여성, 또렷). 남성: ko-KR-InJoonNeural / ko-KR-HyunsuMultilingualNeural. RATE default +8%
  - This voice reads digits, %, English names correctly ("5,241.55", "SK하이닉스", "FOMC") — no need to spell numbers in Hangul.
- Google Chirp 3 HD: VOICE "ko-KR-Chirp3-HD-<Aoede|Sulafat|Charon|Algenib|...>" (PITCH 무시, 무료 한도 안에서만). 실패 "no_google_key" = Secret 미등록
How: pushes tts_queue/<job>.json to the videos branch -> .github/workflows/tts.yml makes tts_out/<job>/*.mp3 (~1 min)
-> this script polls, converts to wav, then rebases the local branch onto origin/videos (autostash).
Exit code != 0 on any failure (timeout 9 min) -> fall back to tools/tts_best.py (offline voice).
Run it from inside the shorts-videos clone (videos branch checked out)."""
import json, os, random, subprocess, sys, time

def sh(*a, check=True, **kw):
    return subprocess.run(list(a), check=check, capture_output=True, text=kw.pop("text", True), **kw)

def main():
    spec_path, out = sys.argv[1], sys.argv[2]
    voice = sys.argv[3] if len(sys.argv) > 3 else "ko-KR-SunHiNeural"
    rate = sys.argv[4] if len(sys.argv) > 4 else "+8%"
    pitch = sys.argv[5] if len(sys.argv) > 5 else "+0Hz"
    spec = json.load(open(spec_path, encoding="utf-8"))
    lines = {k: (v[0] if isinstance(v, list) else v) for k, v in spec["voice"].items()}
    os.makedirs(out, exist_ok=True)
    job = time.strftime("%Y%m%d_%H%M%S") + f"_{random.randint(1000, 9999)}"
    os.makedirs("tts_queue", exist_ok=True)
    qp = f"tts_queue/{job}.json"
    json.dump({"voice": voice, "rate": rate, "pitch": pitch, "lines": lines}, open(qp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sh("git", "-c", "user.name=spjoshuakim-lang", "-c", "user.email=spjoshuakim-lang@users.noreply.github.com", "add", qp)
    sh("git", "-c", "user.name=spjoshuakim-lang", "-c", "user.email=spjoshuakim-lang@users.noreply.github.com",
       "commit", "-q", "-m", f"tts request {job}", "--", qp)
    for i in range(4):
        r = sh("git", "-c", "push.negotiate=true", "push", "-q", "origin", "HEAD:videos", check=False)
        if r.returncode == 0: break
        sh("git", "fetch", "-q", "--depth=50", "origin", "videos", check=False)
        sh("git", "rebase", "-q", "--autostash", "FETCH_HEAD", check=False)
    else:
        sys.exit(f"push failed: {r.stderr[-300:]}")
    print("queued", job, flush=True)
    t0 = time.time(); done = None
    while time.time() - t0 < 540:
        time.sleep(15)
        if sh("git", "fetch", "-q", "--depth=1", "origin", "videos", check=False).returncode: continue
        r = sh("git", "show", f"FETCH_HEAD:tts_out/{job}/done.json", check=False)
        if r.returncode == 0: done = json.loads(r.stdout); break
    if not done: sys.exit("timeout waiting for GitHub Actions TTS")
    if not done.get("ok"): sys.exit("actions tts failed: " + done.get("error", "?"))
    for k in lines:
        mp3 = sh("git", "show", f"FETCH_HEAD:tts_out/{job}/{k}.mp3", text=False).stdout
        p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "pipe:0",
                            "-af", "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,adelay=60,apad=pad_dur=0.12",
                            "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", f"{out}/{k}.wav"], input=mp3, capture_output=True)
        if p.returncode: sys.exit(f"ffmpeg failed for {k}: {p.stderr[-200:]}")
        print(k, "ok", flush=True)
    # bring the Actions commit into the local branch so later pushes fast-forward
    sh("git", "fetch", "-q", "--depth=50", "origin", "videos", check=False)
    sh("git", "rebase", "-q", "--autostash", "FETCH_HEAD", check=False)
    print("DONE", voice, out)

if __name__ == "__main__":
    main()
