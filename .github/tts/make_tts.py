"""tts_queue/<job>.json -> tts_out/<job>/<key>.mp3 + done.json   (runs in GitHub Actions)
job json: {"voice": "ko-KR-SunHiNeural", "rate": "+8%", "pitch": "+0Hz", "lines": {"v1": "문장", ...}}"""
import asyncio, glob, json, os
import edge_tts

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
            for k, text in spec["lines"].items():
                await one(text, voice, rate, pitch, f"{out}/{k}.mp3"); done["keys"].append(k); print(job, k, flush=True)
        except Exception as e:
            done = {"ok": False, "error": str(e)[:500]}; print("FAILED", job, e, flush=True)
        json.dump(done, open(f"{out}/done.json", "w", encoding="utf-8"), ensure_ascii=False)
        os.remove(q)

asyncio.run(main())
