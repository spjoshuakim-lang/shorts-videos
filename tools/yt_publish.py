"""유튜브 직접 업로드 (유튜브 공식 API, 2026-12-26 동수 승인).
usage: python3 tools/yt_publish.py VIDEO.mp4 THUMB.jpg META.json NAME [--publish]
- VIDEO·THUMB 는 이 저장소 안에서 이미 commit·push 된 파일의 경로. META = {"title","description","tags":[..]}
- --publish 없으면 점검만(인증·채널·파일·같은 제목). 종료 코드 4 = 점검 통과. --publish = 공개 업로드 한 번, 0 = 공개 확인(ID 출력)
- 비공개 저장소 beauty-daily-shorts 의 전용 브랜치 claude-youtube 로 요청(main 은 건드리지 않음). 먼저 add_repo(push)·clone 필요(기본: 옆 폴더, BDS_DIR)
- 공식 AI 사용 표시(containsSyntheticMedia)는 켜서 올림. 설명란 문구는 넣지 않음
★ --publish 가 1 로 끝나면 이름을 바꾸거나 기록을 지워 다시 올리지 말고, 채널 목록을 확인한 뒤 알릴 것(이미 올라갔을 수 있음)."""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BDS = os.environ.get("BDS_DIR") or os.path.join(os.path.dirname(HERE), "beauty-daily-shorts")
ID = ["-c", "user.name=spjoshuakim-lang", "-c", "user.email=spjoshuakim-lang@users.noreply.github.com"]
B = "claude-youtube"

def git(d, *a, check=True):
    r = subprocess.run(["git", "-C", d, *ID, *a], capture_output=True, text=True)
    if check and r.returncode: sys.exit(f"git {a[0]} 실패: {r.stderr[-300:]}")
    return r

def main():
    a = [x for x in sys.argv[1:] if x != "--publish"]; go = "--publish" in sys.argv
    if len(a) != 4 or not re.fullmatch(r"\d{8}_[A-Za-z0-9_]+", a[3]): sys.exit(__doc__)
    name, mode = a[3], "publish" if go else "check"; m = json.load(open(a[2], encoding="utf-8")); q = {"mode": mode, **{k: m[k] for k in ("title", "description", "tags")}}
    git(HERE, "fetch", "-q", "origin", "videos"); head = git(HERE, "rev-parse", "FETCH_HEAD").stdout.strip()
    for k, p in (("video", a[0]), ("thumb", a[1])):
        rel = os.path.relpath(os.path.abspath(p), HERE); b = open(p, "rb").read()
        if git(HERE, "rev-parse", f"{head}:{rel}").stdout.strip() != git(HERE, "hash-object", rel).stdout.strip(): sys.exit(f"push 된 파일과 다름: {rel}")
        q[k] = f"https://raw.githubusercontent.com/spjoshuakim-lang/shorts-videos/{head}/{rel}"; q[k + "_sha"] = hashlib.sha256(b).hexdigest()
    ref = f"+refs/heads/{B}:refs/remotes/origin/{B}"; git(BDS, "fetch", "-q", "--depth=1", "origin", ref)
    if git(BDS, "cat-file", "-e", f"origin/{B}:out/{name}.publish.json", check=False).returncode == 0: sys.exit("중단: 이미 업로드를 요청한 이름")
    wt = tempfile.mkdtemp() + "/w"; git(BDS, "worktree", "add", "-q", "--detach", wt, f"origin/{B}")
    try:
        old = f"{wt}/out/{name}.{mode}.json"
        if os.path.exists(old): os.remove(old)
        json.dump(q, open(f"{wt}/queue/{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        git(wt, "add", "-A", "queue", "out"); git(wt, "commit", "-q", "-m", f"youtube {mode} {name}"); git(wt, "push", "-q", "origin", f"HEAD:{B}")
        print("요청", mode, name, flush=True); end = time.time() + int(os.environ.get("YT_WAIT", "540")); r = None
        while time.time() < end:
            time.sleep(8); git(BDS, "fetch", "-q", "--depth=1", "origin", ref, check=False)
            if git(BDS, "cat-file", "-e", f"origin/{B}:queue/{name}.json", check=False).returncode == 0: continue
            x = git(BDS, "show", f"origin/{B}:out/{name}.{mode}.json", check=False)
            if x.returncode == 0:
                r = json.loads(x.stdout)
                if not (r["state"] == "pending" and "error" not in r and "video" not in r): break
        print(json.dumps(r, ensure_ascii=False))
        sys.exit(1 if not r else 4 if r["state"] == "ok" else 0 if r["state"] == "done" else 1)
    finally:
        git(BDS, "worktree", "remove", "--force", wt, check=False)

if __name__ == "__main__": main()
