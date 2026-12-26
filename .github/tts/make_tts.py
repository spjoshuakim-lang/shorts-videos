"""tts_queue/<job>.json -> tts_out/<job>/<key>.mp3 + done.json   (runs in GitHub Actions)
job json: {"voice": "ko-KR-SunHiNeural", "rate": "+8%", "pitch": "+0Hz", "lines": {"v1": "문장", ...}}
voice 가 "ko-KR-Chirp3-HD-<이름>" 이면 Google Cloud TTS 사용(Secret GOOGLE_TTS_SA_JSON). pitch 는 무시, rate 는 말하기 속도.
요금 방지: 한 작업 3,000자, 한 달 200,000자(무료 한도 1,000,000자)를 넘으면 중단. 키·토큰·응답 본문은 출력하지 않음."""
import asyncio, base64, glob, json, os, time
import edge_tts

KEY = os.environ.pop("GOOGLE_TTS_SA_JSON", "")
USAGE = "tts_out/google_usage.json"

def google(lines, voice, rate, out):
    if not KEY.strip(): raise RuntimeError("no_google_key")
    import requests
    from google.auth.transport.requests import Request
    from google.oauth2 import service_account
    try:
        cr = service_account.Credentials.from_service_account_info(json.loads(KEY), scopes=["https://www.googleapis.com/auth/cloud-platform"])
    except Exception as e:
        raise RuntimeError("google_key_format " + type(e).__name__) from None
    try:
        cr.refresh(Request())
    except Exception as e:
        raise RuntimeError("google_auth " + type(e).__name__) from None
    n = sum(map(len, lines.values())); month = time.strftime("%Y-%m")
    use = json.load(open(USAGE)) if os.path.exists(USAGE) else {}
    if n > 3000 or use.get(month, 0) + n > 200000: raise RuntimeError("google_char_limit")
    use[month] = use.get(month, 0) + n; json.dump(use, open(USAGE, "w"))
    speed = min(1.3, max(.7, 1 + float(rate.strip("%")) / 100)); keys = []
    for k, text in lines.items():
        for i in range(3):
            r = requests.post("https://texttospeech.googleapis.com/v1/text:synthesize", timeout=40, allow_redirects=False,
                              headers={"Authorization": "Bearer " + cr.token},
                              json={"input": {"text": text}, "voice": {"languageCode": "ko-KR", "name": voice},
                                    "audioConfig": {"audioEncoding": "MP3", "sampleRateHertz": 44100, "speakingRate": speed}})
            if r.status_code == 200: break
            if r.status_code not in (429, 500, 503): break
            time.sleep(4)
        if r.status_code != 200:
            try: st = r.json()["error"]["status"]
            except Exception: st = "?"
            raise RuntimeError(f"google_http {r.status_code} {st}")
        open(f"{out}/{k}.mp3", "wb").write(base64.b64decode(r.json()["audioContent"])); keys.append(k); print(k, flush=True)
    return keys

async def one(text, voice, rate, pitch, path):
    last = None
    for _ in range(4):
        try:
            await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(path)
            if os.path.getsize(path) > 1000: return
            last = "empty audio"
        except Exception as e:
            last = repr(e)
        await asyncio.sleep(3)
    raise RuntimeError(last)

async def main():
    for q in sorted(glob.glob("tts_queue/*.json")):
        job = os.path.splitext(os.path.basename(q))[0]; out = f"tts_out/{job}"; os.makedirs(out, exist_ok=True)
        spec = json.load(open(q, encoding="utf-8"))
        voice = spec.get("voice", "ko-KR-SunHiNeural"); rate = spec.get("rate", "+8%"); pitch = spec.get("pitch", "+0Hz")
        done = {"ok": True, "voice": voice, "rate": rate, "keys": []}
        try:
            if "Chirp3-HD" in voice: done["keys"] = google(spec["lines"], voice, rate, out)
            else:
              for k, text in spec["lines"].items():
                await one(text, voice, rate, pitch, f"{out}/{k}.mp3"); done["keys"].append(k); print(job, k, flush=True)
        except Exception as e:
            done = {"ok": False, "error": str(e)[:500]}; print("FAILED", job, e, flush=True)
        json.dump(done, open(f"{out}/done.json", "w", encoding="utf-8"), ensure_ascii=False)
        os.remove(q)

asyncio.run(main())
