"""Google Chirp 3 HD 한국어 음성 (가장 자연스러움. 2026-12-26 동수가 선택한 기본 음성).
usage: python3 tools/tts_google.py SPEC.json OUT_DIR     SPEC = {"lines": {key: {"text": "...", "voice": "ko-KR-Chirp3-HD-Charon", "speed": 0.97}}}
- 비공개 저장소 beauty-daily-shorts 의 전용 브랜치 claude-tts 로 요청하고 결과를 받음(main 은 건드리지 않음). 키는 GitHub 안에서만 쓰임
- 먼저 beauty-daily-shorts 를 add_repo(push)로 연결해 clone 해 둘 것(기본: 이 저장소 옆 폴더, 다른 곳이면 BDS_DIR)
- 목소리: 여성 Aoede Kore Leda Sulafat Vindemiatrix Achernar Despina Gacrux / 남성 Charon Algenib Orus Puck Iapetus Schedar Sadaltager Umbriel
- speed 0.7~1.3 (0.92~1.05 권장). 높낮이 조절 없음: 역할 구분은 목소리 이름으로. 한 달 200,000자에서 자동 중단(무료 한도 안)
- 실패하면 종료 코드 1. 그때는 tools/tts_cloud.py 로 대신하되 pitch 는 "+0Hz", rate 는 -5~+5% 로(높낮이를 바꾸면 부자연스러움)"""
import json, os, random, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BDS = os.environ.get("BDS_DIR") or os.path.join(os.path.dirname(HERE), "beauty-daily-shorts")
ID = ["-c", "user.name=spjoshuakim-lang", "-c", "user.email=spjoshuakim-lang@users.noreply.github.com"]
B = "claude-tts"

def git(d, *a, check=True, text=True):
    r = subprocess.run(["git", "-C", d, *ID, *a], capture_output=True, text=text)
    if check and r.returncode: sys.exit(f"git {a[0]} 실패: {(r.stderr if text else r.stderr.decode())[-300:]}")
    return r

def trim(p):
    """앞뒤 숨소리 구간을 정리해 자막과 입 모양이 맞게 함"""
    import numpy as np, soundfile as sf
    x, s = sf.read(p); n = int(.02 * s); e = [np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, len(x) - n, n)]
    on = [i for i, v in enumerate(e) if v > .012]
    if not on: return
    a, b = max(0, on[0] * n - int(.07 * s)), min(len(x), (on[-1] + 1) * n + int(.16 * s)); y = x[a:b].copy()
    f = int(.02 * s); y[:f] *= np.linspace(0, 1, f); y[-f * 3:] *= np.linspace(1, 0, f * 3); sf.write(p, y, s)

def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    ref = f"+refs/heads/{B}:refs/remotes/origin/{B}"
    git(BDS, "fetch", "-q", "--depth=1", "origin", ref)
    wt = tempfile.mkdtemp() + "/w"; git(BDS, "worktree", "add", "-q", "--detach", wt, f"origin/{B}")
    try:
        job = time.strftime("%Y%m%d_%H%M%S") + f"_{random.randint(1000, 9999)}"
        json.dump({"lines": spec["lines"]}, open(f"{wt}/queue/{job}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        git(wt, "add", f"queue/{job}.json"); git(wt, "commit", "-q", "-m", f"narration request {job}"); git(wt, "push", "-q", "origin", f"HEAD:{B}")
        print("queued", job, flush=True); end = time.time() + 420; done = None
        while time.time() < end and done is None:
            time.sleep(8); git(BDS, "fetch", "-q", "--depth=1", "origin", ref, check=False)
            r = git(BDS, "show", f"origin/{B}:out/{job}/done.json", check=False)
            if r.returncode == 0: done = json.loads(r.stdout)
        if not done: sys.exit("시간 초과")
        if not done["ok"]: sys.exit("google tts 실패: " + done.get("error", "?"))
        for k in spec["lines"]:
            mp3 = git(BDS, "show", f"origin/{B}:out/{job}/{k}.mp3", text=False).stdout
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "pipe:0", "-af", "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,adelay=60,apad=pad_dur=0.12",
                            "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", f"{out}/{k}.wav"], input=mp3, check=True)
            trim(f"{out}/{k}.wav")
        print("DONE", len(spec["lines"]))
    finally:
        git(BDS, "worktree", "remove", "--force", wt, check=False)

if __name__ == "__main__": main()
