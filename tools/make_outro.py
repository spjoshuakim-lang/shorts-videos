"""Build the 'how to subscribe on Shorts' outro clip (1080x1920, ~9s, with narration + soft beat).
usage: python3 make_outro.py voice_dir out.mp4 [ko|en]   (en -> tools/assets/subscribe_outro_en.mp4)
           (voice_dir holds o1.wav and o2.wav; tools/assets has the built clip)
Append it to any finished short with:  bash tools/add_outro.sh in.mp4 out.mp4
The screen is a generic phone mock-up (no YouTube logo): channel row at the bottom-left with a red '구독' button,
a finger taps it, it turns into '구독중' and a bell appears.
"""
import json, math, os, subprocess, sys, tempfile, wave
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_story as R

W, H, FPS = R.W, R.H, R.FPS

TX_KO = dict(title="쇼츠에서 구독하는 법", sub_line="모르면 손해 보는 돈 정보 #shorts", on="구독중", off="구독", done="구독 완료!",
             here="여기!", cap1="화면 아래 채널 이름 옆\n'구독' 버튼을 눌러주세요!", cap2="매일 모르면 손해 보는\n정보를 올려드릴게요!",
             bell="알림 설정까지 하면 새 영상을 바로 받아요")
TX_EN = dict(title="How to subscribe on Shorts", sub_line="Korea stock outlook #shorts", on="Subscribed", off="Subscribe",
             done="Subscribed!", here="Tap here!", cap1="Tap 'Subscribe' next to\nthe channel name below!",
             cap2="New Korea stock videos\nevery day!", bell="Turn on the bell to get new videos first")

def main(vdir, out, lang="ko"):
    X = TX_EN if lang == "en" else TX_KO
    R.apply_theme("night")
    v = {}
    for k in ("o1", "o2"):
        with wave.open(f"{vdir}/{k}.wav") as w: v[k] = w.getnframes() / w.getframerate()
    t_o1, t_o2 = 0.3, 0.3 + v["o1"] + 0.4
    dur = t_o2 + v["o2"] + 0.8
    BG = R.make_bg(R.T["bg2"], seed=7)
    PX0, PY0, PX1, PY1 = 230, 250, 850, 1380
    NAME = R.text_im("Korea Stock Insight" if lang == "en" else "@지금_뜨는_이야기", 24 if lang == "en" else 30, (255, 255, 255))
    BX, BY = PX0 + 120 + NAME.width + 80, 1250  # subscribe button centre, right after the channel name
    if lang != "en":  # keep the Korean pill inside the phone even with a long channel handle
        BX = min(BX, PX1 - 30 - 70)
    if lang == "en":  # wider English pill: keep it clear of the name and inside the phone
        half = max(R.text_im(X["off"], 28, (255, 255, 255)).width, R.text_im(X["on"], 28, (255, 255, 255)).width) / 2 + 22
        BX = min(PX0 + 120 + NAME.width + 18 + half, PX1 - 10 - half)
    TAP = 3.6

    def frame(t):
        img = BG.copy()
        R.txt(img, W / 2, 150, X["title"], 74, R.WHITE)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([PX0 - 18, PY0 - 18, PX1 + 18, PY1 + 18], 70, fill=(40, 42, 52, 255))
        d.rounded_rectangle([PX0, PY0, PX1, PY1], 56, fill=(14, 15, 22, 255))
        pts = [(PX0 + 30 + i * 46, 900 - 260 * (i / 12) ** 1.6 + 40 * math.sin(i * 1.3)) for i in range(13)]
        d.line(pts, fill=(255, 202, 58, 120), width=8)
        img.alpha_composite(lay)
        for i, e in enumerate(("👍", "💬", "↗️")):
            R.paste_c(img, R.emoji(e, 64), PX1 - 60, 880 + i * 110)
        # channel row
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.ellipse([PX0 + 30, BY - 36, PX0 + 102, BY + 36], fill=(255, 255, 255, 255))
        img.alpha_composite(lay)
        R.paste_c(img, R.emoji("📈", 50), PX0 + 66, BY)
        R.paste_c(img, NAME, PX0 + 120 + NAME.width / 2, BY)
        SUB = R.text_im(X["sub_line"], 28, (200, 200, 210), bold=False)
        R.txt(img, PX0 + 40 + SUB.width / 2, BY + 70, X["sub_line"], 28, (200, 200, 210), bold=False)
        done = t >= TAP + 0.1
        bw, bh = (230 if lang == "en" else 140), 64
        if not done and t > 0.6:  # pulse ring
            r = 1 + 0.25 * ((t * 1.4) % 1)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            a = int(255 * (1 - (t * 1.4) % 1))
            d.rounded_rectangle([BX - bw / 2 * r, BY - bh / 2 * r, BX + bw / 2 * r, BY + bh / 2 * r], bh / 2 * r,
                                outline=(255, 202, 58, a), width=6)
            img.alpha_composite(lay)
        sc = 0.88 if TAP <= t < TAP + 0.12 else 1.0
        R.pill(img, BX, BY, X["on"] if done else X["off"], int((28 if lang == "en" else 34) * sc), ((90, 90, 100, 255) if done else (230, 33, 23, 255)),
               (255, 255, 255), padx=int((20 if lang == "en" else 30) * sc), pady=int(22 * sc))
        if done:
            k = R.pop((t - TAP - 0.1) / 0.4)
            R.paste_c(img, R.emoji("🔔", 60), min(BX + 115, PX1 - 40), BY - 70, scale=k)
            R.paste_c(img, R.emoji("✅", 120), W / 2, 560, scale=k)
            R.txt(img, W / 2, 700, X["done"], 80, R.GOLD, scale=k)
        else:
            R.txt(img, BX - (150 if lang == "en" else 130), BY - 150, X["here"], 56, R.GOLD, scale=1 + 0.06 * math.sin(t * 8))
            R.paste_c(img, R.emoji("⬇️", 70), BX, BY - 85 + 8 * math.sin(t * 8))
        # finger: slides in, taps, leaves
        if 2.4 < t < TAP + 1.4:
            p = R.ease((t - 2.4) / (TAP - 2.4)); x = 980 + (BX + 30 - 980) * p; y = 1700 + (BY + 70 - 1700) * p
            if t > TAP + 0.6: y += (t - TAP - 0.6) * 500
            R.paste_c(img, R.emoji("👆", 130), x, y, scale=0.9 if TAP <= t < TAP + 0.12 else 1)
        cap = X["cap1"] if t < t_o2 else X["cap2"]
        lines = cap.split("\n")
        for i, ln in enumerate(lines):
            R.txt(img, W / 2, 1530 + i * 78, ln, 56, R.T["cap_fg"], stroke=7, sfill=R.T["cap_bg"], maxw=W - 120)
        R.txt(img, W / 2, 1760, X["bell"], 36, R.GRAY, bold=False)
        fade = min(1, t / 0.25)
        img = img.convert("RGB")
        if fade < 1: img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, fade)
        return img

    tmp = tempfile.mkdtemp()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", f"{tmp}/v.mp4"], stdin=subprocess.PIPE)
    for i in range(int(round(dur * FPS))):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    frame(2.0).save(f"{tmp}/a.png"); frame(TAP + 0.8).save(f"{tmp}/b.png")
    tl = {"voices": [[t_o1, f"{vdir}/o1.wav"], [t_o2, f"{vdir}/o2.wav"]], "cues": [[TAP, "tick"]], "duration": dur}
    json.dump(tl, open(f"{tmp}/tl.json", "w"))
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([sys.executable, f"{here}/mix_story.py", "lofi", "808", f"{tmp}/tl.json", f"{tmp}/a.wav"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{tmp}/v.mp4", "-i", f"{tmp}/a.wav", "-map", "0:v", "-map",
                    "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", out], check=True)
    print("ok", out, round(dur, 1), "previews:", tmp)

if __name__ == "__main__":
    main(*sys.argv[1:4])
