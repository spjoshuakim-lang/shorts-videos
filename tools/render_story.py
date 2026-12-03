"""Narrated 'what if you had invested' Shorts renderer with illustrated scenes.
usage: python3 render_story.py spec.json voice_dir out_dir
Writes out_dir/video.mp4 (silent 1080x1920 30fps), out_dir/timeline.json (scene starts, voice files, sfx cues)
and preview stills out_dir/p1.png ... p8.png (one per scene).

spec keys:
  hook_tag, hook_l1, hook_l2, hook_big, years ["2016","2026"], year_labels ["10년 전","오늘"],
  buy_label ("2016년 말"), invest_man (amount in 만원, e.g. 1000)
  voice: {v1: [spoken text in Hangul words, ASR reference text with digits], ... v8}  (used by tts_best.py)
  stocks: [{name, emoji, p0, p1, p0_text, p1_text}]  (order = reveal order, last one is the big reveal)
  lineup_title, suspense_text, compare_title, compare_note,
  cta_top, cta_lines [3], source, disclaimer
  captions: {v1: "...", ... v8: "..."}  on-screen subtitle per narration line
Scenes / voice files: s1 hook(v1) s2 lineup(v2) s3 stock0(v3) s4 stock1(v4) s5 suspense(v5)
                      s6 big reveal(v6) s7 compare(v7) s8 cta(v8)
"""
import json, math, os, random, subprocess, sys, wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FE = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
_fc = {}
def font(size, bold=True):
    k = (size, bold)
    if k not in _fc: _fc[k] = ImageFont.truetype(FB if bold else FR, size, index=1)
    return _fc[k]

WHITE, GRAY, GOLD, RED, MINT = (250, 250, 255), (175, 180, 205), (255, 202, 58), (255, 84, 98), (60, 230, 170)
NAVY = (14, 18, 40)

def ease(t): t = max(0., min(1., t)); return 1 - (1 - t) ** 3
def pop(t):
    t = max(0., min(1., t)); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

_ec = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _ec:
        f = ImageFont.truetype(FE, 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
        im = im.crop(im.getbbox())
        s = size / max(im.size)
        _ec[k] = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    return _ec[k]

def paste_c(img, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01: return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if alpha < 1.0:
        im = im.copy(); a = im.getchannel("A").point(lambda v: int(v * alpha)); im.putalpha(a)
    img.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)

def fit(d, text, size, maxw, bold=True):
    while size > 20 and d.textlength(text, font=font(size, bold)) > maxw: size -= 2
    return font(size, bold)

_tc = {}
def text_im(text, size, fill, maxw=W - 100, bold=True, stroke=0, sfill=(0, 0, 0)):
    k = (text, size, fill, maxw, bold, stroke, sfill)
    if k not in _tc:
        d0 = ImageDraw.Draw(Image.new("RGB", (1, 1)))
        f = fit(d0, text, size, maxw, bold)
        bb = d0.textbbox((0, 0), text, font=f, stroke_width=stroke)
        im = Image.new("RGBA", (bb[2] - bb[0] + 24, bb[3] - bb[1] + 24), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((12 - bb[0], 12 - bb[1]), text, font=f, fill=fill,
                                stroke_width=stroke, stroke_fill=sfill)
        _tc[k] = im
    return _tc[k]

def txt(img, cx, cy, text, size, fill, scale=1.0, alpha=1.0, **kw):
    paste_c(img, text_im(text, size, fill, **kw), cx, cy, scale, alpha)

def gradient(top, bot):
    g = Image.new("RGB", (1, H))
    for y in range(H):
        t = y / (H - 1)
        g.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    return g.resize((W, H))

def glow(img, cx, cy, r, col, a=110):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (a,))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(r / 2.2)))

def make_bg(top, bot, glows, chart=True, seed=0):
    img = gradient(top, bot).convert("RGBA")
    for g in glows: glow(img, *g)
    if chart:  # faint rising chart line + grid
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for y in range(0, H, 120): d.line([(0, y), (W, y)], fill=(255, 255, 255, 10))
        rnd = random.Random(seed); pts = []; y = 1500
        for x in range(-20, W + 60, 60):
            y -= rnd.uniform(-35, 70); pts.append((x, y))
        d.line(pts, fill=(255, 255, 255, 28), width=8, joint="curve")
        img.alpha_composite(lay)
    return img

def card(img, box, fill=(255, 255, 255, 22), outline=(255, 255, 255, 50), r=44, width=3):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=fill, outline=outline, width=width)
    img.alpha_composite(lay)

def pill(img, cx, cy, text, size, bg, fg, padx=40, pady=18):
    im = text_im(text, size, fg)
    w, h = im.width + padx * 2, im.height + pady
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], h / 2, fill=bg)
    img.alpha_composite(lay); paste_c(img, im, cx, cy)

def money_man(v):  # v in 만원 -> "2억 9,911만원" / "5,577만원"
    v = int(round(v))
    if v >= 10000:
        e, m = divmod(v, 10000)
        return f"{e}억 {m:,}만원" if m else f"{e}억원"
    return f"{v:,}만원"

def caption(img, text, t):
    if not text: return
    a = ease(t / 0.15)
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        txt(img, W / 2, 1490 + i * 78 - (len(lines) - 1) * 39, ln, 56, WHITE, alpha=a,
            stroke=7, sfill=(10, 10, 25), maxw=W - 120)

def main(spec_path, vdir, out):
    S = json.load(open(spec_path, encoding="utf-8")); os.makedirs(out, exist_ok=True)
    ST = S["stocks"]; inv = S["invest_man"]; CAP = S["captions"]
    val = lambda s: inv * s["p1"] / s["p0"]
    mult = lambda s: s["p1"] / s["p0"]
    vlen = {}
    for k in ["v1", "v2", "v3", "v4", "v5", "v6", "v7", "v8"]:
        with wave.open(f"{vdir}/{k}.wav") as w: vlen[k] = w.getnframes() / w.getframerate()

    BG1 = make_bg((22, 16, 58), (8, 10, 28), [(240, 380, 300, (120, 70, 255)), (900, 1250, 340, (255, 170, 40))], seed=1)
    BG2 = make_bg((10, 26, 52), (6, 10, 24), [(880, 300, 280, (40, 140, 255)), (150, 1300, 300, (60, 230, 170))], seed=2)
    BGR = make_bg((44, 24, 6), (12, 8, 4), [(540, 760, 460, (255, 190, 40)), (180, 1500, 260, (255, 90, 60))], seed=3)
    BGS = make_bg((6, 6, 14), (2, 2, 6), [(540, 760, 260, (90, 90, 140))], chart=False)

    # ---- s1 hook (full content at frame 0) ----
    def s1(t):
        img = BG1.copy()
        pill(img, W / 2, 230, S["hook_tag"], 46, GOLD + (255,), NAVY)
        y0, y1 = S["years"]
        # calendar chips
        for i, (yr, x) in enumerate([(y0, 300), (y1, 780)]):
            card(img, [x - 150, 330, x + 150, 520], fill=(255, 255, 255, 235), outline=(255, 255, 255, 0), r=30)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).rounded_rectangle([x - 150, 330, x + 150, 392], 30, fill=RED + (255,))
            ImageDraw.Draw(lay).rectangle([x - 150, 362, x + 150, 392], fill=RED + (255,))
            img.alpha_composite(lay)
            txt(img, x, 362, S.get("year_labels", ["그때", "오늘"])[i], 30, WHITE)
            txt(img, x, 458, yr, 78, NAVY)
        arrow_x = 540 + 14 * math.sin(t * 6)
        paste_c(img, emoji("➡️", 90), arrow_x, 425)
        txt(img, W / 2, 650, S["hook_l1"], 96, WHITE, scale=0.92 + 0.08 * ease(t / 0.3))
        # money stack illustration
        bob = 10 * math.sin(t * 4)
        paste_c(img, emoji("💰", 300), W / 2 - 170, 900 + bob)
        paste_c(img, emoji("💸", 210), W / 2 + 190, 930 - bob)
        txt(img, W / 2, 1150, S["hook_l2"], 74, GRAY)
        s = 1 + 0.06 * math.sin(t * 7)
        txt(img, W / 2, 1290, S["hook_big"], 130, GOLD, scale=s, stroke=6, sfill=(60, 30, 0))
        caption(img, CAP["v1"], t + 1)
        return img

    # ---- s2 lineup ----
    def s2(t):
        img = BG2.copy()
        txt(img, W / 2, 200, S["lineup_title"], 72, WHITE)
        txt(img, W / 2, 285, f"{S.get('buy_label', S['years'][0] + '년 말')} · 각 {inv:,}만원씩 매수", 42, GRAY, bold=False)
        for i, s in enumerate(ST):
            a = ease((t - 0.35 * i) / 0.35); y = 470 + i * 300 + (1 - a) * 80
            if a <= 0: continue
            card(img, [70, y - 120, W - 70, y + 120])
            paste_c(img, emoji(s["emoji"], 150), 200, y, alpha=a)
            txt(img, 300 + text_im(s["name"], 70, WHITE).width / 2, y - 40, s["name"], 70, WHITE, alpha=a)
            line = f"매수가 {s['p0_text']}"
            txt(img, 300 + text_im(line, 44, GRAY, bold=False).width / 2, y + 48, line, 44, GRAY, alpha=a, bold=False)
            txt(img, W - 160, y, "?", 120, GOLD, alpha=a)
        caption(img, CAP["v2"], t)
        return img

    # ---- reveal card used by s3/s4/s6 ----
    def reveal(img, s, t, big=False, rank_label=""):
        v = val(s); m = mult(s)
        col = (GOLD if big else MINT) if v >= inv else RED
        done_at = 0.3 + (1.6 if big else 1.2)
        if big and t >= done_at and val(s) >= inv:  # confetti, drawn behind everything else
            k = t - done_at
            for j in range(16):
                rnd = random.Random(j); x = rnd.choice([rnd.uniform(40, 230), rnd.uniform(W - 230, W - 40)])
                y = -60 + (k * rnd.uniform(450, 800) + rnd.uniform(0, 1500)) % 1650
                if 820 < y < 1350: continue  # keep the amount card clear
                paste_c(img, emoji(rnd.choice(["🎉", "✨", "💵", "🚀"]), rnd.randint(60, 95)), x, y)
        if rank_label: pill(img, W / 2, 190, rank_label, 44, (255, 255, 255, 40), WHITE)
        sc = pop(t / 0.45)
        paste_c(img, emoji(s["emoji"], 300 if big else 250), W / 2, 450 + 8 * math.sin(t * 5), scale=sc)
        txt(img, W / 2, 680, s["name"], 104, WHITE, scale=sc)
        txt(img, W / 2, 790, f"{s['p0_text']}  →  {s['p1_text']}", 50, GRAY, bold=False)
        card(img, [70, 870, W - 70, 1300], fill=(0, 0, 0, 90), outline=col + (160,), width=5)
        txt(img, W / 2, 950, f"{inv:,}만원이 지금은", 50, GRAY)
        p = ease((t - 0.3) / (1.6 if big else 1.2))
        cur = inv + (v - inv) * p
        txt(img, W / 2, 1080, money_man(cur), 132 if big else 118, col, stroke=4, sfill=(0, 0, 0))
        if p >= 1:
            pill(img, W / 2, 1220, f"약 {m:.1f}배" if m >= 1 else f"{(m - 1) * 100:.0f}%", 60, col + (255,), NAVY if m >= 1 else WHITE)

    def s3(t):
        img = BG2.copy(); reveal(img, ST[0], t, rank_label="첫 번째"); caption(img, CAP["v3"], t); return img
    def s4(t):
        img = BG2.copy(); reveal(img, ST[1], t, rank_label="두 번째"); caption(img, CAP["v4"], t); return img

    def s5(t):
        img = BGS.copy()
        txt(img, W / 2, 330, S["suspense_text"], 96, WHITE, scale=0.9 + 0.1 * ease(t / 0.3))
        sil = emoji(ST[2]["emoji"], 360).copy()
        sil.putalpha(sil.getchannel("A").point(lambda v: int(v * 0.25)))
        paste_c(img, sil, W / 2, 760, scale=1 + 0.04 * math.sin(t * 10))
        txt(img, W / 2, 1080, "? ? ?", 150, GOLD if int(t * 6) % 2 else (120, 100, 40))
        caption(img, CAP["v5"], t)
        return img

    def s6(t):
        img = BGR.copy(); reveal(img, ST[2], t, big=True, rank_label="마지막"); caption(img, CAP["v6"], t); return img

    def s7(t):
        img = BG1.copy()
        txt(img, W / 2, 210, S["compare_title"], 76, WHITE)
        txt(img, W / 2, 300, S["compare_note"], 40, GRAY, bold=False)
        vmax = max(val(s) for s in ST)
        order = sorted(ST, key=val, reverse=True)
        xb = 230 + int(700 * inv / vmax)  # principal marker
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for yy in range(420, 480 + 290 * len(ST) - 120, 26): d.line([(xb, yy), (xb, yy + 13)], fill=(255, 255, 255, 140), width=3)
        img.alpha_composite(lay)
        txt(img, xb, 400, f"원금 {inv:,}만원", 30, GRAY, bold=False)
        for i, s in enumerate(order):
            y = 480 + i * 290; v = val(s); col = (GOLD if i == 0 else (MINT if i == 1 else (150, 170, 255))) if v >= inv else RED
            paste_c(img, emoji(s["emoji"], 110), 140, y + 40)
            txt(img, 230 + text_im(s["name"], 56, WHITE).width / 2, y, s["name"], 56, WHITE)
            bw = max(30, int(700 * v / vmax * ease((t - 0.15 * i) / 0.8)))
            card(img, [230, y + 50, 230 + bw, y + 120], fill=col + (255,), outline=(0, 0, 0, 0), r=24)
            lab = money_man(v)
            txt(img, 230 + text_im(lab, 50, col).width / 2, y + 170, lab, 50, col)
        caption(img, CAP["v7"], t)
        return img

    def s8(t):
        img = BG2.copy()
        txt(img, W / 2, 330, S["cta_top"], 96, WHITE, scale=0.9 + 0.1 * ease(t / 0.4))
        paste_c(img, emoji("💬", 170), W / 2 - 120, 540 + 8 * math.sin(t * 5))
        paste_c(img, emoji("👇", 150), W / 2 + 120, 560 + 12 * math.sin(t * 6))
        a = ease((t - 0.3) / 0.4)
        pill(img, W / 2, 760 + (1 - a) * 40, "구독하고 매일 순위 받기", 62, RED + (255,), WHITE, padx=60, pady=40)
        l1, l2, l3 = S["cta_lines"]
        txt(img, W / 2, 940, l1, 48, GRAY, bold=False)
        txt(img, W / 2, 1020, l2, 56, WHITE)
        txt(img, W / 2, 1120, l3, 96, GOLD)
        txt(img, W / 2, 1720, S["source"], 32, GRAY, bold=False)
        txt(img, W / 2, 1770, S["disclaimer"], 32, GRAY, bold=False)
        caption(img, CAP["v8"], t)
        return img

    plan = [("s1", s1, "v1", 0.15, 0.35), ("s2", s2, "v2", 0.1, 0.3), ("s3", s3, "v3", 0.2, 0.35),
            ("s4", s4, "v4", 0.2, 0.35), ("s5", s5, "v5", 0.1, 0.45), ("s6", s6, "v6", 0.25, 0.9),
            ("s7", s7, "v7", 0.15, 0.6), ("s8", s8, "v8", 0.15, 0.7)]
    sfx_map = {"s1": [(0, "impact")], "s2": [(0, "tick"), (0.35, "tick"), (0.7, "tick")], "s3": [(0, "tick")],
               "s4": [(0, "tick")], "s5": [(0, "tick")], "s6": [(0, "impact")], "s7": [(0, "tick")], "s8": [(0, "tick")]}
    total = sum(vlen[v] + a + b for _, _, v, a, b in plan)
    tl = {"voices": [], "cues": []}; t0 = 0.0; files = []
    for name, fn, v, pre, post in plan:
        dur = vlen[v] + pre + post
        tl["voices"].append([t0 + pre, f"{vdir}/{v}.wav"])
        tl["cues"] += [[t0 + a, k] for a, k in sfx_map[name]]
        tmp = f"{out}/{name}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                              f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                              "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        nfr = int(round(dur * FPS))
        for i in range(nfr):
            img = fn(i / FPS).convert("RGB")
            ImageDraw.Draw(img).rectangle([0, 0, int(W * (t0 + i / FPS) / total), 10], fill=GOLD)
            p.stdin.write(img.tobytes())
        p.stdin.close()
        if p.wait() != 0: sys.exit("encode failed " + name)
        files.append(f"{name}.mp4")
        fn(dur - 0.05).convert("RGB").save(f"{out}/p{len(files)}.png")
        t0 += nfr / FPS
    with open(f"{out}/list.txt", "w") as f: f.writelines(f"file '{x}'\n" for x in files)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt",
                    "-c", "copy", f"{out}/video.mp4"], check=True)
    tl["duration"] = t0
    json.dump(tl, open(f"{out}/timeline.json", "w"), ensure_ascii=False)
    s1(0).convert("RGB").save(f"{out}/p0.png")
    print(f"ok duration={t0:.1f}s")

if __name__ == "__main__":
    main(*sys.argv[1:4])
