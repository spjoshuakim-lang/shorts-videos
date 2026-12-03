"""Ranking Shorts renderer (v2).  usage: python3 render.py spec.json out_dir
Writes out_dir/video.mp4 (silent, 1080x1920, 30fps) and out_dir/cues.json (sound cue times).
Spec keys (see example_spec.json):
  topic, basis, value_fmt ("{v:,.1f}조" style), items [{name, value}] rank1 first (10 items, values > 0),
  hook_top, hook_lines [2 lines], hook_big, fact_title, fact_bars [{label, value, text}] (2 bars),
  fact_big, cta_top, source, disclaimer
Optional (for English or other languages): reveal_text, cta_button, cta_lines [3 lines],
  rank_fmt ("{r}위" default, "#{r}" for English), mystery_text ("1위는?" default, "And #1 is...")

v2 layout (retention-first):
  s1 hook     - every line is already on screen at frame 0 (no empty first frame)
  s2 spotlight- one stock at a time in huge type, mini board below; #1/#2 hidden as "???"
  s3 board    - full TOP 10 board (good still to pause on)
  s4 fact     - the surprising comparison
  s5 cta
  A thin gold progress bar runs across the top of the whole video.
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
_fc = {}
def font(size, bold=True):
    k = (size, bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FB if bold else FR, size, index=1)  # index 1 = KR
    return _fc[k]

BG, CARD, CARD2 = (10, 16, 30), (22, 31, 52), (30, 42, 70)
WHITE, GRAY, DIM = (245, 247, 250), (150, 160, 180), (70, 80, 100)
RED, GOLD, SILVER = (255, 77, 79), (255, 196, 61), (200, 210, 225)

def ease(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def pop(t):
    t = max(0.0, min(1.0, t)); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def grow(t, start=0.6, dur=0.35):
    return start + (1 - start) * pop(t / dur)

def fit(d, text, size, maxw, bold=True):
    while size > 20 and d.textlength(text, font=font(size, bold)) > maxw:
        size -= 2
    return font(size, bold)

def center(d, y, text, size, fill, bold=True, maxw=W - 80):
    f = fit(d, text, size, maxw, bold)
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)

def scaled(img, cx, cy, text, size, fill, s, maxw=W - 80, bold=True):
    if s <= 0.01: return
    d0 = ImageDraw.Draw(img); f = fit(d0, text, size, maxw, bold)
    bb = d0.textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0] + 20, bb[3] - bb[1] + 20
    tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((10 - bb[0], 10 - bb[1]), text, font=f, fill=fill)
    nw, nh = max(1, int(w * s)), max(1, int(h * s))
    tmp = tmp.resize((nw, nh), Image.LANCZOS)
    img.paste(tmp, (int(cx - nw / 2), int(cy - nh / 2)), tmp)

def base():
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    for x in range(0, W, 90): d.line([(x, 0), (x, H)], fill=(16, 24, 42))
    for y in range(0, H, 90): d.line([(0, y), (W, y)], fill=(16, 24, 42))
    return img, d

def rank_col(r):
    return GOLD if r == 1 else SILVER if r == 2 else RED

def main(spec_path, out):
    S = json.load(open(spec_path, encoding="utf-8"))
    os.makedirs(out, exist_ok=True)
    items = S["items"][:10]
    n = len(items)
    vmax = max(i["value"] for i in items)
    fmt = S["value_fmt"]
    rfmt = S.get("rank_fmt", "{r}위")
    mystery = S.get("mystery_text", "1위는?")
    RK = lambda r: rfmt.format(r=r)
    VT = lambda it: fmt.format(v=it["value"])

    # ---------- s1: hook (fully visible at frame 0) ----------
    def s1(t):
        img, d = base()
        tag = S["hook_top"]; f = fit(d, tag, 56, W - 200)
        tw = d.textlength(tag, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 40, 250, (W + tw) / 2 + 40, 350], 50, fill=GOLD)
        d.text(((W - tw) / 2, 262), tag, font=f, fill=BG)
        scaled(img, W / 2, 600, S["hook_lines"][0], 92, WHITE, grow(t, 0.9, 0.3))
        scaled(img, W / 2, 740, S["hook_lines"][1], 72, SILVER, grow(t, 0.9, 0.3))
        pulse = 1 + 0.05 * pop(min(1, max(0, (t - 0.5) / 0.3))) - 0.05 * ease((t - 0.8) / 0.4)
        scaled(img, W / 2, 1040, S["hook_big"], 270, RED, pulse)
        if int(t * 4) % 2 == 0 or t < 0.5:
            center(d, 1380, S.get("reveal_text", f"{n}위부터 공개합니다") + "  ▼", 60, GOLD)
        return img

    # ---------- shared mini board ----------
    MB_TOP, MB_H = 1130, 70
    def mini_board(d, shown, cur):
        for k, it in enumerate(items):
            r = k + 1; y = MB_TOP + k * MB_H
            on = r in shown
            d.rounded_rectangle([60, y, W - 60, y + MB_H - 10], 14,
                                fill=CARD2 if r == cur else CARD)
            d.text((84, y + 6), str(r), font=font(42), fill=rank_col(r) if on else DIM)
            if on:
                vt = VT(it); vf = font(38); vw = d.textlength(vt, font=vf)
                nf = fit(d, it["name"], 40, W - 60 - 30 - vw - 170 - 20)
                d.text((170, y + 8), it["name"], font=nf, fill=WHITE)
                d.text((W - 90 - vw, y + 10), vt, font=vf, fill=rank_col(r))
            else:
                d.text((170, y + 8), "? ? ?", font=font(40), fill=DIM)
        if cur:
            y = MB_TOP + (cur - 1) * MB_H
            d.rounded_rectangle([60, y, W - 60, y + MB_H - 10], 14, outline=rank_col(cur), width=4)

    def spot_header(d):
        center(d, 110, S["topic"], 58, GRAY)
        center(d, 190, S["basis"], 34, GRAY, bold=False)

    def spotlight(img, d, r, t, big=False):
        it = items[r - 1]; col = rank_col(r)
        d.rounded_rectangle([60, 290, W - 60, 1070], 40, fill=(40, 34, 20) if r == 1 else CARD)
        s = grow(t, 0.55, 0.4 if big else 0.3)
        scaled(img, W / 2, 470, RK(r), 230 if big else 190, col, s)
        scaled(img, W / 2, 730, it["name"], 120, WHITE, grow(t - 0.08, 0.6, 0.3), maxw=W - 180)
        scaled(img, W / 2, 900, VT(it), 100, col, grow(t - 0.16, 0.6, 0.3), maxw=W - 180)

    EACH = 1.25
    order = list(range(n, 2, -1))  # 10..3
    def s2(t):
        k = min(len(order) - 1, int(t / EACH)); r = order[k]
        img, d = base(); spot_header(d)
        spotlight(img, d, r, t - k * EACH)
        mini_board(d, set(order[:k + 1]), r)
        return img

    def s2b(t):  # rank 2
        img, d = base(); spot_header(d)
        spotlight(img, d, 2, t)
        mini_board(d, set(order) | {2}, 2)
        return img

    SUS = 0.9
    def s2c(t):  # suspense then rank 1
        img, d = base(); spot_header(d)
        if t < SUS:
            d.rounded_rectangle([60, 290, W - 60, 1070], 40, fill=CARD)
            scaled(img, W / 2, 560, mystery, 150, GOLD, grow(t, 0.7, 0.3))
            if int(t * 6) % 2 == 0: center(d, 760, "? ? ?", 120, DIM)
            mini_board(d, set(order) | {2}, 1)
        else:
            spotlight(img, d, 1, t - SUS, big=True)
            mini_board(d, set(range(1, n + 1)), 1)
        return img

    # ---------- s3: full board ----------
    ROW_TOP, ROW_H, NX, BMAX = 470, 138, 170, 740
    def s3(t):
        img, d = base()
        center(d, 110, S["topic"], 64, GRAY)
        center(d, 190, f"TOP {n}", 150, WHITE)
        center(d, 380, S["basis"], 36, GRAY, bold=False)
        for k, it in enumerate(items):
            r = k + 1; y = ROW_TOP + k * ROW_H; col = rank_col(r)
            d.rounded_rectangle([40, y, W - 40, y + ROW_H - 16], 18,
                                fill=(40, 34, 20) if r == 1 else CARD)
            d.text((62, y + 18), str(r), font=font(64), fill=col)
            vt = VT(it); vf = font(46); vw = d.textlength(vt, font=vf)
            nf = fit(d, it["name"], 50, W - 70 - vw - NX - 30)
            d.text((NX, y + 8), it["name"], font=nf, fill=WHITE)
            bw = max(10, int(BMAX * it["value"] / vmax * ease(t / 0.6)))
            d.rounded_rectangle([NX, y + 80, NX + bw, y + 104], 10, fill=col)
            d.text((W - 70 - vw, y + 14), vt, font=vf, fill=col)
        return img

    # ---------- s4: fact ----------
    def s4(t):
        img, d = base(); center(d, 300, S["fact_title"], 68, GRAY)
        a = ease(t / 0.7); bars = S["fact_bars"]; m = max(b["value"] for b in bars)
        for j, (b, col) in enumerate(zip(bars, [RED, SILVER])):
            y = 620 + j * 400
            d.text((110, y - 95), b["label"], font=fit(d, b["label"], 58, W - 220), fill=WHITE)
            d.rounded_rectangle([110, y, 110 + max(20, int(860 * b["value"] / m * a)), y + 120], 20, fill=col)
            d.text((110, y + 140), b["text"], font=font(76), fill=col)
        if t > 1.0: scaled(img, W / 2, 1530, S["fact_big"], 130, GOLD, pop((t - 1.0) / 0.45))
        return img

    # ---------- s5: cta ----------
    def s5(t):
        img, d = base()
        scaled(img, W / 2, 560, S["cta_top"], 100, WHITE, grow(t, 0.5, 0.4))
        a = ease(t / 0.4); x0 = (W - 660) / 2; y0 = 760 + (1 - a) * 60
        d.rounded_rectangle([x0, y0, x0 + 660, y0 + 150], 75, fill=RED)
        center(d, y0 + 30, S.get("cta_button", "구독하고 받아보기"), 66, WHITE, maxw=600)
        if t > 0.6:
            l1, l2, l3 = S.get("cta_lines", ["차트로 보는 자세한 분석은", "네이버 검색", "'주식의 원리'"])
            center(d, 1080, l1, 54, GRAY, bold=False)
            center(d, 1160, l2, 62, WHITE)
            center(d, 1250, l3, 100, GOLD)
        center(d, 1700, S["source"], 34, GRAY, bold=False)
        center(d, 1750, S.get("disclaimer", "정보 제공 목적이며 투자 권유가 아닙니다"), 34, GRAY, bold=False)
        return img

    scenes = [("s1", s1, 2.6, [(0, "impact"), (0.5, "tick")]),
              ("s2", s2, len(order) * EACH, [(k * EACH, "tick") for k in range(len(order))]),
              ("s2b", s2b, 1.6, [(0, "impact")]),
              ("s2c", s2c, SUS + 2.1, [(0, "tick"), (SUS, "impact")]),
              ("s3", s3, 2.2, [(0, "tick")]),
              ("s4", s4, 3.2, [(1.0, "impact")]),
              ("s5", s5, 3.0, [(0, "tick")])]
    total = sum(s[2] for s in scenes)

    cues, t0, files = [], 0.0, []
    for name, fn, dur, sc in scenes:
        cues += [(t0 + a, k) for a, k in sc]
        tmp = f"{out}/{name}.tmp.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                              "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset",
                              "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for i in range(int(round(dur * FPS))):
            img = fn(i / FPS)
            ImageDraw.Draw(img).rectangle([0, 0, int(W * (t0 + i / FPS) / total), 9], fill=GOLD)
            p.stdin.write(img.tobytes())
        p.stdin.close()
        if p.wait() != 0: sys.exit("encode failed " + name)
        os.replace(tmp, f"{out}/{name}.mp4"); files.append(f"{name}.mp4"); t0 += dur
    with open(f"{out}/list.txt", "w") as f:
        f.writelines(f"file '{x}'\n" for x in files)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i",
                    f"{out}/list.txt", "-c", "copy", f"{out}/video.mp4"], check=True)
    json.dump({"duration": t0, "cues": cues}, open(f"{out}/cues.json", "w"))
    # preview stills for checking: p1 = very first frame, p2 = spotlight, p3 = final board, p4 = fact, p5 = cta
    for name, fn, t in [("p1", s1, 0.0), ("p2", s2, EACH * 2 + 0.8), ("p3", s3, 2.0),
                        ("p4", s4, 3.0), ("p5", s5, 2.8)]:
        fn(t).save(f"{out}/{name}.png")
    print(f"ok duration={t0:.1f}s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
