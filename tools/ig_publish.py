"""인스타그램 릴스 제출 (2026-12-26부터 Codex 의 Shared Instagram Reel 워크플로 사용. 예전 ig_queue 방식은 중단).

usage: python3 tools/ig_publish.py BODY.mp4 COVER.jpg CAPTION.txt NAME [--publish]
  - --publish 가 없으면 검사만 하고 아무것도 올리지 않음(종료 코드 4). --publish 는 동수가 릴스 공개를 승인한 영상에만 사용
  - 먼저 비공개 저장소 spjoshuakim-lang/beauty-daily-shorts 를 add_repo(push)로 연결하고 clone 해 둘 것
    (기본 위치: 이 저장소 옆 폴더, 다른 곳이면 BDS_DIR 로 지정). 규칙은 그 저장소 main 의 CLAUDE_REELS.md
  - 그 저장소에는 reel_inbox/ 파일만 추가함. submit_reel.py 등 다른 파일은 고치지 않음. 인증정보는 다루지 않음
  - COVER 는 공용 워크플로가 받지 않아 쓰지 않음(예전 명령과 순서를 맞추려고 남김)
  - 끝의 유튜브 '구독하기' 장면 자르기: BODY 옆 timing.json 또는 IG_END=<초>
  - 중복 방지: 같은 NAME 이 ig_queue/·ig_out/(예전 방식)·reels_shared/(새 방식)에 있거나, 같은 파일이 이미 제출됐으면 중단
종료 코드: 0 게시 확인(state=done, permalink 출력) / 4 검사만 / 1 중단·실패·확인 안 됨
★ 1 로 끝나면 다시 제출하거나 기록을 지우지 말고 사용자에게 알릴 것(이미 게시됐을 수 있음)."""
import glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BDS = os.environ.get("BDS_DIR") or os.path.join(os.path.dirname(HERE), "beauty-daily-shorts")
SLUG = "spjoshuakim-lang/beauty-daily-shorts"
ID = ["-c", "user.name=spjoshuakim-lang", "-c", "user.email=spjoshuakim-lang@users.noreply.github.com"]


def git(d, *a, check=True):
    r = subprocess.run(["git", "-C", d, *ID, *a], capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f"git {a[0]} 실패: {r.stderr[-300:]}")
    return r


def push(d, branch):
    for _ in range(3):
        if git(d, "push", "-q", "origin", f"HEAD:{branch}", check=False).returncode == 0:
            return
        git(d, "fetch", "-q", "origin", branch)
        git(d, "rebase", "-q", "--autostash", "FETCH_HEAD")
    sys.exit("push 실패")


def end_time(body):
    if os.environ.get("IG_END"):
        return float(os.environ["IG_END"])
    t = os.path.join(os.path.dirname(os.path.abspath(body)), "timing.json")
    if not os.path.exists(t):
        return None
    d = json.load(open(t))
    return sum(d[k]["dur"] for k in sorted(d, key=int)[:-1]) - 0.1


def make_media(body, mp4):
    end = end_time(body)
    if not end:
        shutil.copy(body, mp4)
        return
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", body, "-t", f"{end:.2f}", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "19", "-pix_fmt", "yuv420p", "-af", f"afade=t=out:st={end - 0.6:.2f}:d=0.6", "-c:a", "aac",
                    "-b:a", "128k", "-ar", "48000", "-movflags", "+faststart", mp4], check=True)


def check_media(mp4):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height", "-of", "json", mp4],
                       capture_output=True, text=True, check=True)
    s = json.loads(r.stdout)["streams"]
    v = [x for x in s if x.get("width")]
    if not v or v[0]["codec_name"] != "h264" or v[0]["height"] <= v[0]["width"] or not any(x["codec_name"] == "aac" for x in s):
        sys.exit("H.264/AAC 세로 MP4 가 아님")
    if os.path.getsize(mp4) >= 99_000_000:
        sys.exit("99MB 이상")


def ledger(name, item, msg):
    os.makedirs(f"{HERE}/reels_shared", exist_ok=True)
    p = f"reels_shared/{name}.json"
    json.dump(item, open(f"{HERE}/{p}", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    git(HERE, "add", p)
    git(HERE, "commit", "-q", "-m", msg, "--", p)
    push(HERE, "videos")


def main():
    a = [x for x in sys.argv[1:] if x != "--publish"]
    go = "--publish" in sys.argv
    if len(a) != 4:
        sys.exit(__doc__)
    body, _, cap, name = a
    if not re.fullmatch(r"\d{8}_[A-Za-z0-9_]+", name):
        sys.exit("NAME 형식 오류")
    if not os.path.exists(f"{BDS}/submit_reel.py"):
        sys.exit(f"{SLUG} 를 {BDS} 에 clone 해 둘 것")
    if git(HERE, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip() != "videos":
        sys.exit("shorts-videos 는 videos 브랜치여야 함")
    # 최신 기록으로 맞춘 뒤 중복 확인
    git(HERE, "fetch", "-q", "origin", "videos")
    git(HERE, "rebase", "-q", "--autostash", "FETCH_HEAD")
    git(BDS, "fetch", "-q", "origin", "main")
    for p in (f"ig_queue/{name}.json", f"ig_out/{name}.json", f"reels_shared/{name}.json"):
        if os.path.exists(f"{HERE}/{p}"):
            sys.exit(f"중단: 이미 처리한 이름 ({p}). 다시 제출하지 않음")
    tmp = tempfile.mkdtemp()
    mp4, txt = f"{tmp}/reel.mp4", f"{tmp}/caption.txt"
    make_media(body, mp4)
    check_media(mp4)
    caption = open(cap, encoding="utf-8").read().strip()
    open(txt, "w", encoding="utf-8").write(caption)
    key = hashlib.sha256(open(mp4, "rb").read()).hexdigest()
    for f in glob.glob(f"{HERE}/reels_shared/*.json"):
        if json.load(open(f, encoding="utf-8")).get("digest") == key:
            sys.exit(f"중단: 같은 영상이 이미 제출됨 ({os.path.basename(f)})")
    names = git(BDS, "ls-tree", "-r", "--name-only", "FETCH_HEAD").stdout.split()
    for f in names:
        if f.startswith("reels_history/") and f.endswith(".json") and key in git(BDS, "show", f"FETCH_HEAD:{f}").stdout:
            sys.exit(f"중단: 공용 기록에 이미 있음 ({f})")
    # 저장소에 있는 최신 submit_reel.py 를 별도 작업 폴더에서 그대로 사용
    wt = f"{tmp}/bds"
    git(BDS, "worktree", "add", "-q", "--detach", wt, "FETCH_HEAD")
    try:
        r = subprocess.run([sys.executable, "submit_reel.py", mp4, txt], cwd=wt, capture_output=True, text=True)
        print(r.stdout.strip() or r.stderr.strip())
        if r.returncode:
            sys.exit("submit_reel.py 검사 실패")
        if not go:
            print("검사만 완료 (게시하지 않음)")
            sys.exit(4)
        item = {"digest": key, "state": "submitted", "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        ledger(name, item, f"reel submit {name}")
        # 이 환경의 프록시는 Git Data API 쓰기를 막으므로 reel_inbox 는 git push 로 넣음 → submit_reel.py 는 실행 요청만 함
        os.makedirs(f"{wt}/reel_inbox", exist_ok=True)
        shutil.copy(mp4, f"{wt}/reel_inbox/{key}.mp4")
        shutil.copy(txt, f"{wt}/reel_inbox/{key}.txt")
        git(wt, "add", f"reel_inbox/{key}.mp4", f"reel_inbox/{key}.txt")
        git(wt, "commit", "-q", "-m", f"Stage shared Instagram Reel {key[:12]}")
        push(wt, "main")
        r = subprocess.run([sys.executable, "submit_reel.py", mp4, txt, "--publish"], cwd=wt, capture_output=True, text=True)
        print((r.stdout + r.stderr).strip(), flush=True)
        res = {}
        if r.returncode == 0:
            end = time.time() + int(os.environ.get("IG_WAIT", "480"))
            while time.time() < end and res.get("state") != "done":
                time.sleep(15)
                if git(wt, "fetch", "-q", "origin", "main", check=False).returncode:
                    continue
                q = git(wt, "show", f"FETCH_HEAD:reels_history/shared-{key}.json", check=False)
                if q.returncode == 0:
                    res = json.loads(q.stdout)
        ok = res.get("state") == "done" and bool(res.get("permalink"))
        item.update(state="done" if ok else "unconfirmed", stage=res.get("stage"), permalink=res.get("permalink"))
        ledger(name, item, f"reel result {name}")
        print(json.dumps(item, ensure_ascii=False))
        sys.exit(0 if ok else 1)
    finally:
        git(BDS, "worktree", "remove", "--force", wt, check=False)


if __name__ == "__main__":
    main()
