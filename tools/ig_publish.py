"""인스타그램 릴스 게시 요청 (GitHub Actions + 인스타 공식 API, Zapier 사용 안 함).

usage: python3 tools/ig_publish.py BODY.mp4 COVER.jpg CAPTION.txt NAME
  - videos 브랜치가 checkout 된 저장소 안에서 실행. NAME 예: 20261223_am_beauty_vs_sunscreen (영문·숫자·_ 만)
  - 영상은 YYYY-MM/ig/NAME.mp4, 표지는 YYYY-MM/ig/NAME.jpg 로 커밋 → ig_queue/NAME.json push → 결과 ig_out/NAME.json 대기
  - 마지막 줄에 결과 JSON 출력. 종료 코드: 0 게시됨, 3 토큰 없음(건너뜀), 1 실패
  - 같은 NAME 은 두 번 게시되지 않음. 실패해도 새 NAME 으로 다시 올리지 말 것(이미 게시됐을 수 있음)."""
import json, os, re, subprocess, sys, time

REPO = "spjoshuakim-lang/shorts-videos"
ID = ["-c", "user.name=spjoshuakim-lang", "-c", "user.email=spjoshuakim-lang@users.noreply.github.com"]


def git(*a, check=True):
    return subprocess.run(["git", *ID, *a], check=check, capture_output=True, text=True)


def push():
    for _ in range(4):
        r = git("-c", "push.negotiate=true", "push", "-q", "origin", "HEAD:videos", check=False)
        if r.returncode == 0:
            return
        git("fetch", "-q", "--depth=50", "origin", "videos", check=False)
        git("rebase", "-q", "--autostash", "FETCH_HEAD", check=False)
    sys.exit("push failed: " + r.stderr[-300:])


def main():
    body, cover, cap, name = sys.argv[1:5]
    if not re.fullmatch(r"\d{8}_[A-Za-z0-9_]+", name):
        sys.exit("NAME 형식 오류")
    caption = open(cap, encoding="utf-8").read().strip()
    if not caption or len(caption) > 2200 or caption.count("#") > 30:
        sys.exit("caption 은 1~2200자, 해시태그 30개 이하")
    q = f"ig_queue/{name}.json"
    if os.path.exists(q):
        sys.exit(f"{name} 은 이미 요청됨")
    d = f"{name[:4]}-{name[4:6]}/ig"
    os.makedirs(d, exist_ok=True)
    os.makedirs("ig_queue", exist_ok=True)
    mp4, jpg = f"{d}/{name}.mp4", f"{d}/{name}.jpg"
    # 인스타 규격: moov 앞쪽, edit list 없음, AAC 128k/48k 이하
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", body, "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
                    "-ar", "48000", "-use_editlist", "0", "-movflags", "+faststart", mp4], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", cover, "-q:v", "3", jpg], check=True)
    git("add", mp4, jpg)
    git("commit", "-q", "-m", f"instagram media {name}", "--", mp4, jpg)
    push()
    sha = git("rev-parse", "HEAD").stdout.strip()
    raw = f"https://raw.githubusercontent.com/{REPO}/{sha}/"
    json.dump({"video": mp4, "video_url": raw + mp4, "cover_url": raw + jpg, "caption": caption},
              open(q, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    git("add", q)
    git("commit", "-q", "-m", f"instagram request {name}", "--", q)
    push()
    print("queued", name, flush=True)
    end = time.time() + int(os.environ.get("IG_WAIT", "1500"))
    while time.time() < end:
        time.sleep(15)
        if git("fetch", "-q", "--depth=1", "origin", "videos", check=False).returncode:
            continue
        r = git("show", f"FETCH_HEAD:ig_out/{name}.json", check=False)
        if r.returncode == 0:
            git("fetch", "-q", "--depth=50", "origin", "videos", check=False)
            git("rebase", "-q", "--autostash", "FETCH_HEAD", check=False)
            res = json.loads(r.stdout)
            print(json.dumps(res, ensure_ascii=False))
            sys.exit(0 if res.get("ok") else 3 if res.get("status") == "no_token" else 1)
    sys.exit("timeout waiting for Instagram result")


if __name__ == "__main__":
    main()
