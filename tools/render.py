"""Ranking Shorts renderer.  usage: python3 render.py spec.json out_dir
Writes out_dir/video.mp4 (silent, 1080x1920, 30fps) and out_dir/cues.json (sound cue times).
Spec keys (see example_spec.json):
  topic, basis, value_fmt ("{v:,.1f}조" style), items [{name, value}] rank1 first (10 items, values > 0),
  hook_top, hook_lines [2 lines], hook_big, fact_title, fact_bars [{label, value, text}] (2 bars),
  fact_big, cta_top, source, disclaimer
Optional (for English or other languages): reveal_text, cta_button, cta_lines [3 lines]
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

BG, CARD = (10, 16, 30), (22, 31, 52)
WHITE, GRAY = (245, 247, 250), (140, 150, 170)
RED, GOLD, SILVER = (255, 77, 79), (255, 196, 61), (200, 210, 225)

def ease(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def pop(t):
    t = max(0.0, min(1.0, t)); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

def fit(d, text, size, maxw, bold=True):
    while size > 20 and d.textlength(text, font=font(size, bold)) > maxw:
        size -= 2
    return font(size, bold)

def center(d, y, text, size, fill, bold=True, maxw=W - 80):
    f = fit(d, text, size, maxw, bold)
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)

def scaled(img, cx, cy, text, size, fill, s, maxw=W - 80):
    if s <= 0.01: return
    d0 = ImageDraw.Draw(img); f = fit(d0, text, size, maxw)
    w = int(d0.textlength(text, font=f)) + 20; h = f.size + 40
    tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((10, 5), text, font=f, fill=fill)
    nw, nh = max(1, int(w * s)), max(1, int(h * s))
    tmp = tmp.resize((nw, nh), Image.LANCZOS)
    img.paste(tmp, (int(cx - nw / 2), int(cy - nh / 2)), tmp)

def base():
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    for x in range(0, W, 90): d.line([(x, 0), (x, H)], fill=(16, 24, 42))
    for y in range(0, H, 90): d.line([(0, y), (W, y)], fill=(16, 24, 42))
    return img, d

def main(spec_path, out):
    S = json.load(open(spec_path, encoding="utf-8"))
    os.makedirs(out, exist_ok=True)
    items = S["items"][:10]
    n = len(items)
    vmax = max(i["value"] for i in items)
    fmt = S["value_fmt"]
    ROW_TOP, ROW_H, NX, BMAX = 520, 118, 170, 760

    def header(d):
        center(d, 150, S["topic"], 64, GRAY)
        center(d, 230, f"TOP {n}", 150, WHITE)
        center(d, 420, S["basis"], 38, GRAY, bold=False)

    def row(d, rank, it, prog, hl):
        a = ease(prog)
        if a <= 0: return
        y = ROW_TOP + (rank - 1) * ROW_H; off = int((1 - a) * 300)
        col = GOLD if rank == 1 else SILVER if rank == 2 else RED
        d.rounded_rectangle([40 + off, y, W - 40 + off, y + ROW_H - 16], 18,
                            fill=(40, 34, 20) if hl and rank == 1 else CARD)
        d.text((62 + off, y + 14), str(rank), font=font(60), fill=col)
        vt = fmt.format(v=it["value"])
        vf = font(40); vw = d.textlength(vt, font=vf)
        nf = fit(d, it["name"], 44, W - 70 - vw - NX - 30)
        d.text((NX + off, y + 6), it["name"], font=nf, fill=WHITE)
        bw = max(8, int(BMAX * it["value"] / vmax * ease((prog - 0.2) / 0.8)))
        d.rounded_rectangle([NX + off, y + 66, NX + bw + off, y + 88], 8, fill=col)
        d.text((W - 70 - vw + off, y + 12), vt, font=vf, fill=col)

    def board(t, rts, dur, hl=False):
        img, d = base(); header(d)
        for k, it in enumerate(items):
            if rts[k] is not None: row(d, k + 1, it, (t - rts[k]) / dur, hl)
        return img

    cues, t0 = [], 0.0
    def s1(t):
        img, d = base()
        center(d, 380, S["hook_top"], 66, GRAY)
        scaled(img, W / 2, 720, S["hook_lines"][0], 84, WHITE, pop(t / 0.5))
        if t > 0.7: scaled(img, W / 2, 880, S["hook_lines"][1], 64, GRAY, pop((t - 0.7) / 0.4))
        if t > 1.3: scaled(img, W / 2, 1110, S["hook_big"], 230, RED, pop((t - 1.3) / 0.5))
        if t > 2.2: center(d, 1420, S.get("reveal_text", f"{n}위부터 공개합니다"), 56, GOLD)
        return img
    EACH = 1.4
    def s2(t):
        rts = [None] * n
        for k, r in enumerate(range(n, 2, -1)): rts[r - 1] = k * EACH
        return board(t, rts, 0.6)
    def s3(t):
        rts = [-10] * n; rts[1] = 0.3; rts[0] = 2.3
        return board(t, rts, 0.9, True)
    def s4(t):
        img, d = base(); center(d, 300, S["fact_title"], 64, GRAY)
        a = ease(t / 0.8); bars = S["fact_bars"]; m = max(b["value"] for b in bars)
        for j, (b, col) in enumerate(zip(bars, [RED, SILVER])):
            y = 620 + j * 400
            d.text((110, y - 90), b["label"], font=font(54), fill=WHITE)
            d.rounded_rectangle([110, y, 110 + int(860 * b["value"] / m * a), y + 120], 20, fill=col)
            d.text((110, y + 140), b["text"], font=font(70), fill=col)
        if t > 1.2: scaled(img, W / 2, 1530, S["fact_big"], 120, GOLD, pop((t - 1.2) / 0.5))
        return img
    def s5(t):
        img, d = base()
        scaled(img, W / 2, 560, S["cta_top"], 96, WHITE, pop(t / 0.5))
        if t > 0.5:
            a = ease((t - 0.5) / 0.4); x0 = (W - 640) / 2; y0 = 760 + (1 - a) * 60
            d.rounded_rectangle([x0, y0, x0 + 640, y0 + 150], 75, fill=RED)
            center(d, y0 + 30, S.get("cta_button", "구독하고 받아보기"), 66, WHITE, maxw=600)
        if t > 1.1:
            l1, l2, l3 = S.get("cta_lines", ["차트로 보는 자세한 분석은", "네이버 검색", "'주식의 원리'"])
            center(d, 1080, l1, 52, GRAY, bold=False)
            center(d, 1160, l2, 60, WHITE)
            center(d, 1250, l3, 96, GOLD)
        center(d, 1700, S["source"], 34, GRAY, bold=False)
        center(d, 1750, S.get("disclaimer", "정보 제공 목적이며 투자 권유가 아닙니다"), 34, GRAY, bold=False)
        return img

    scenes = [("s1", s1, 3.4, [(0, "tick"), (0.7, "tick"), (1.3, "impact")]),
              ("s2", s2, (n - 2) * EACH + 0.4, [(k * EACH, "tick") for k in range(n - 2)]),
              ("s3", s3, 5.2, [(0.3, "impact"), (2.3, "impact")]),
              ("s4", s4, 3.6, [(1.2, "impact")]),
              ("s5", s5, 4.0, [(0, "tick"), (0.5, "tick")])]
    files = []
    for name, fn, dur, sc in scenes:
        cues += [(t0 + a, k) for a, k in sc]
        tmp = f"{out}/{name}.tmp.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                              "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset",
                              "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for i in range(int(round(dur * FPS))): p.stdin.write(fn(i / FPS).tobytes())
        p.stdin.close()
        if p.wait() != 0: sys.exit("encode failed " + name)
        os.replace(tmp, f"{out}/{name}.mp4"); files.append(f"{name}.mp4"); t0 += dur
    with open(f"{out}/list.txt", "w") as f:
        f.writelines(f"file '{x}'\n" for x in files)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i",
                    f"{out}/list.txt", "-c", "copy", f"{out}/video.mp4"], check=True)
    json.dump({"duration": t0, "cues": cues}, open(f"{out}/cues.json", "w"))
    # preview stills for checking
    for name, fn, t in [("p1", s1, 2.8), ("p3", s3, 5.0), ("p5", s5, 3.5)]:
        fn(t).save(f"{out}/{name}.png")
    print(f"ok duration={t0:.1f}s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
