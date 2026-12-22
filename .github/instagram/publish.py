"""ig_queue/<job>.json 을 인스타그램 릴스로 게시하고 ig_out/<job>.json 에 결과를 남깁니다.
GitHub Actions(.github/workflows/instagram.yml)에서만 실행. 토큰은 Secret IG_ACCESS_TOKEN (로그에 출력하지 않음).
한 번 결과가 남은 job 은 다시 게시하지 않습니다(중복 게시 방지)."""
import glob, json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

VER = os.environ.get("IG_VERSION", "v26.0")
POLL = float(os.environ.get("IG_POLL", "20"))
TOKEN = os.environ.get("IG_ACCESS_TOKEN", "").strip()
# 통합 로그인(시스템 사용자) 토큰은 graph.facebook.com + 계정 ID, Instagram 로그인 토큰(IG...)은 graph.instagram.com + /me
IG_LOGIN = TOKEN.startswith("IG")
API = os.environ.get("IG_API") or ("https://graph.instagram.com" if IG_LOGIN else "https://graph.facebook.com")
USER_ID = os.environ.get("IG_USER_ID", "").strip()


class IGError(Exception):
    pass


def clean(s):
    return str(s).replace(TOKEN, "***") if TOKEN else str(s)


def call(method, url, params=None, headers=None, body=None, timeout=60):
    h = {"Authorization": f"Bearer {TOKEN}", **(headers or {})}
    if params and method == "GET":
        url += "?" + urllib.parse.urlencode(params)
    elif params:
        body = urllib.parse.urlencode(params).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=h, method=method), timeout=timeout) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise IGError(clean(f"HTTP {e.code}: {e.read().decode(errors='replace')[:500]}"))
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        raise IGError(clean(f"{type(e).__name__}: {e}"))


def wait_ready(cid):
    st = {}
    end = time.time() + 480
    while time.time() < end:
        st = call("GET", f"{API}/{VER}/{cid}", {"fields": "status_code,status"})
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            raise IGError(f"container {st}")
        time.sleep(POLL)
    raise IGError(f"container timeout {st}")


def container(uid, job, resumable):
    p = {"media_type": "REELS", "caption": job["caption"], "share_to_feed": "true", "is_ai_generated": "true"}
    if job.get("cover_url"):
        p["cover_url"] = job["cover_url"]
    if not resumable:
        p["video_url"] = job["video_url"]
        c = call("POST", f"{API}/{VER}/{uid}/media", p)
    else:  # 메타가 GitHub 주소를 못 읽을 때: 파일을 직접 전송
        p["upload_type"] = "resumable"
        c = call("POST", f"{API}/{VER}/{uid}/media", p)
        data = open(job["video"], "rb").read()
        call("POST", c.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{VER}/{c['id']}", body=data, timeout=300,
             headers={"Authorization": f"OAuth {TOKEN}", "offset": "0", "file_size": str(len(data)),
                      "Content-Type": "application/octet-stream"})
    wait_ready(c["id"])
    return c["id"]


def publish(job):
    if IG_LOGIN:
        me = call("GET", f"{API}/{VER}/me", {"fields": "user_id,username"})
        me = me["data"][0] if isinstance(me.get("data"), list) else me
        uid = me["user_id"]
    else:
        uid = USER_ID
        me = call("GET", f"{API}/{VER}/{uid}", {"fields": "username"})
    # 컨테이너는 게시 전 단계라 다시 만들어도 중복 게시가 되지 않음
    try:
        cid = container(uid, job, False)
    except IGError as first:
        try:
            cid = container(uid, job, True)
        except IGError as second:
            raise IGError(f"url: {first} / direct: {second}")
    try:
        mid = call("POST", f"{API}/{VER}/{uid}/media_publish", {"creation_id": cid})["id"]
    except IGError as e:  # 응답만 끊겼을 수 있으므로 재시도하지 않고 상태만 확인
        time.sleep(POLL)
        try:
            done = call("GET", f"{API}/{VER}/{cid}", {"fields": "status_code"}).get("status_code") == "PUBLISHED"
        except IGError:
            done = False
        if done:
            return {"ok": True, "status": "published", "username": me.get("username"), "permalink": None}
        raise IGError(f"publish 결과 불확실, 앱에서 확인 필요: {e}")
    link = None
    try:
        link = call("GET", f"{API}/{VER}/{mid}", {"fields": "permalink"}).get("permalink")
    except IGError:
        pass
    return {"ok": True, "status": "published", "username": me.get("username"), "media_id": mid, "permalink": link}


def refresh():
    """토큰을 60일 연장. 새 문자열이 오면 IG_SECRETS_PAT 이 있을 때만 Secret 을 교체."""
    try:
        r = call("GET", f"{API}/refresh_access_token", {"grant_type": "ig_refresh_token", "access_token": TOKEN})
    except IGError as e:
        return {"refreshed": False, "note": str(e)[:200]}
    new, out = r.get("access_token", ""), {"refreshed": True, "days": int(r.get("expires_in", 0)) // 86400}
    if new and new != TOKEN:
        print(f"::add-mask::{new}")
        pat = os.environ.get("IG_SECRETS_PAT", "")
        out["saved"] = False
        if pat:
            p = subprocess.run(["gh", "secret", "set", "IG_ACCESS_TOKEN", "--repo", os.environ["GITHUB_REPOSITORY"]],
                               input=new, text=True, capture_output=True, env={**os.environ, "GH_TOKEN": pat})
            out["saved"] = p.returncode == 0
    else:
        out["saved"] = True
    return out


def check():
    """게시 없이 토큰만 점검. 값은 남기지 않고 형식(앞 2글자·길이·이상 문자)과 두 서버의 응답만 기록."""
    raw = os.environ.get("IG_ACCESS_TOKEN", "")
    out = {"ok": False, "status": "check", "kind": TOKEN[:2] if TOKEN[:2] in ("IG", "EA") else "other", "length": len(TOKEN),
           "edge_space": raw != raw.strip(), "inner_space": any(c.isspace() for c in TOKEN),
           "odd_chars": sum(not (c.isascii() and c.isalnum()) for c in TOKEN)}
    for k, u, f in (("facebook", f"https://graph.facebook.com/{VER}/{USER_ID}", "username"),
                    ("instagram", f"https://graph.instagram.com/{VER}/me", "user_id,username")):
        try:
            call("GET", u, {"fields": f})
            out[k] = "ok"
            out["ok"] = True
        except IGError as e:
            out[k] = str(e)[:250]
    return out


def main():
    os.makedirs("ig_out", exist_ok=True)
    worked = False
    for q in sorted(glob.glob("ig_queue/*.json")):
        out = "ig_out/" + os.path.basename(q)
        if os.path.exists(out):
            continue
        job = json.load(open(q, encoding="utf-8"))
        if not TOKEN:
            res = {"ok": False, "status": "no_token", "error": "Secret IG_ACCESS_TOKEN 없음"}
        elif job.get("check"):
            res = check()
        else:
            try:
                res = publish(job)
                worked = True
            except Exception as e:
                res = {"ok": False, "status": "failed", "error": clean(f"{type(e).__name__}: {e}")[:1200]}
        res["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        if worked and IG_LOGIN:  # 시스템 사용자 토큰은 만료되지 않아 연장이 필요 없음
            res["token"] = refresh()
        json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(os.path.basename(q), res["status"], flush=True)


if __name__ == "__main__":
    main()
