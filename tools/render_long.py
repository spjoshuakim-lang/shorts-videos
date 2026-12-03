"""Long-form (16:9) narrated 'what if you had invested' video renderer.
usage: python3 render_long.py spec.json voice_dir out_dir
Writes out_dir/video.mp4 (silent 1920x1080 30fps), out_dir/timeline.json, out_dir/chapters.txt,
out_dir/thumbnail.png (1280x720) and preview stills out_dir/q_<line>.png (last frame of each narration line).
Spec: see example_spec_long.json (labels, stocks[{name, emoji, color, prices}], scenes[{id, chapter, stock?, lines[
{k, say, ref, cap, upto?, hl?, show?}]}], source, disclaimer, title).
"""
import json, math, os, random, subprocess, sys, wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FE = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
WHITE, GRAY, DIM, GOLD, RED, MINT = (250, 250, 255), (170, 176, 200), (90, 98, 125), (255, 202, 58), (255, 84, 98), (60, 230, 170)
NAVY = (14, 18, 40)
_fc = {}
def font(size, bold=True):
    k = (size, bold)
    if k not in _fc: _fc[k] = ImageFont.truetype(FB if bold else FR, size, index=1)
    return _fc[k]
def ease(t): t = max(0., min(1., t)); return 1 - (1 - t) ** 3
def pop(t):
    t = max(0., min(1., t)); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

_ec = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _ec:
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=ImageFont.truetype(FE, 109), embedded_color=True, anchor="mm")
        im = im.crop(im.getbbox()); s = size / max(im.size)
        _ec[k] = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    return _ec[k]

def paste_c(img, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01: return
    if scale != 1.0: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if alpha < 1.0:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2))) if img.mode == "RGBA" else img.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)

_tc = {}
def text_im(text, size, fill, maxw=W - 160, bold=True, stroke=0, sfill=(0, 0, 0)):
    k = (text, size, fill, maxw, bold, stroke, sfill)
    if k not in _tc:
        d0 = ImageDraw.Draw(Image.new("RGB", (1, 1)))
        while size > 18 and d0.textlength(text, font=font(size, bold)) > maxw: size -= 2
        f = font(size, bold); bb = d0.textbbox((0, 0), text, font=f, stroke_width=stroke)
        im = Image.new("RGBA", (bb[2] - bb[0] + 24, bb[3] - bb[1] + 24), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((12 - bb[0], 12 - bb[1]), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
        _tc[k] = im
    return _tc[k]
def txt(img, cx, cy, text, size, fill, scale=1.0, alpha=1.0, **kw):
    paste_c(img, text_im(text, size, fill, **kw), cx, cy, scale, alpha)
def txt_l(img, x, cy, text, size, fill, alpha=1.0, **kw):  # left-aligned
    im = text_im(text, size, fill, **kw); paste_c(img, im, x + im.width / 2, cy, 1.0, alpha)

def gradient(top, bot, w=W, h=H):
    g = Image.new("RGB", (1, h))
    for y in range(h): g.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * y / (h - 1)) for i in range(3)))
    return g.resize((w, h))
def make_bg(top, bot, glows, w=W, h=H):
    img = gradient(top, bot, w, h).convert("RGBA")
    for cx, cy, r, col in glows:
        lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (95,))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(r / 2.2)))
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x in range(0, w, 120): d.line([(x, 0), (x, h)], fill=(255, 255, 255, 7))
    for y in range(0, h, 120): d.line([(0, y), (w, y)], fill=(255, 255, 255, 7))
    img.alpha_composite(lay)
    return img
def rbox(img, box, fill, outline=None, r=36, width=3):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=fill, outline=outline, width=width)
    img.alpha_composite(lay)
def pill(img, cx, cy, text, size, bg, fg, padx=34, pady=16):
    im = text_im(text, size, fg); w, h = im.width + padx * 2, im.height + pady
    rbox(img, [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], bg, r=h / 2); paste_c(img, im, cx, cy)
def money_man(v):
    v = int(round(v))
    if v >= 10000:
        e, m = divmod(v, 10000); return f"{e}억 {m:,}만원" if m else f"{e}억원"
    return f"{v:,}만원"

def main(spec_path, vdir, out):
    S = json.load(open(spec_path, encoding="utf-8")); os.makedirs(out, exist_ok=True)
    LB = S["labels"]; ST = S["stocks"]
    for s in ST: s["vals"] = [1000 * p / s["prices"][0] for p in s["prices"]]
    vlen = {}
    for sc in S["scenes"]:
        for l in sc["lines"]:
            with wave.open(f"{vdir}/{l['k']}.wav") as w: vlen[l["k"]] = w.getnframes() / w.getframerate()
    BG = make_bg((16, 18, 48), (6, 8, 22), [(300, 200, 380, (110, 70, 255)), (1650, 900, 420, (40, 140, 255))])
    BGW = make_bg((40, 24, 8), (10, 8, 6), [(1400, 500, 520, (255, 180, 40)), (200, 900, 300, (255, 90, 60))])

    def header(img, chapter):
        pill(img, 60 + text_im(chapter, 36, NAVY).width / 2 + 34, 70, chapter, 36, GOLD + (255,), NAVY)
        txt(img, W - 170, 70, "주식의 원리", 32, GRAY)
    def caption(img, cap, t):
        if cap: txt(img, W / 2, 985, cap, 50, WHITE, alpha=ease(t / 0.15), stroke=7, sfill=(8, 8, 20), maxw=W - 200)

    # ---- chart ----
    def chart(img, series, box, n_show, t_seg, vmax, hl=None, labels_end=False):
        x0, y0, x1, y1 = box; n = len(LB)
        X = lambda i: x0 + 60 + (x1 - x0 - 90) * i / (n - 1)
        Y = lambda v: y1 - 50 - (y1 - y0 - 80) * v / vmax
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for i, lb in enumerate(LB):
            d.text((X(i), y1 - 18), lb, font=font(26, False), fill=GRAY + (255,), anchor="mm")
        # principal line
        yb = Y(1000)
        for xx in range(int(x0 + 40), int(x1), 24): d.line([(xx, yb), (xx + 12, yb)], fill=(255, 255, 255, 90), width=2)
        d.text((x0 + 44, yb - 22), "원금 1,000만원", font=font(24, False), fill=(200, 205, 225, 255), anchor="lm")
        img.alpha_composite(lay)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for s in sorted(series, key=lambda s: -s["vals"][-1]):  # biggest first, smaller lines drawn on top
            pts = [(X(i), Y(v)) for i, v in enumerate(s["vals"])]
            full = int(n_show); frac = n_show - full
            P = pts[:full + 1]
            if frac > 0 and full + 1 < n:
                a, b = pts[full], pts[full + 1]; P = P + [(a[0] + (b[0] - a[0]) * frac, a[1] + (b[1] - a[1]) * frac)]
            col = tuple(s["color"])
            if len(P) >= 2:
                area = P + [(P[-1][0], Y(0)), (P[0][0], Y(0))]
                d.polygon(area, fill=col + (28,))
                d.line(P, fill=col + (255,), width=7, joint="curve")
            for i in range(min(full + 1, n)):
                d.ellipse([pts[i][0] - 7, pts[i][1] - 7, pts[i][0] + 7, pts[i][1] + 7], fill=col + (255,))
        img.alpha_composite(lay)
        if labels_end:  # legend with live values
            k = min(int(n_show + 1e-6), n - 1)
            rbox(img, [x0 + 40, y0 + 30, x0 + 720, y0 + 60 + 90 * len(series)], (10, 12, 30, 200), outline=(255, 255, 255, 40), r=24)
            for j, s in enumerate(sorted(series, key=lambda s: -s["vals"][-1])):
                yy = y0 + 85 + 90 * j; col = tuple(s["color"])
                paste_c(img, emoji(s["emoji"], 56), x0 + 90, yy)
                txt_l(img, x0 + 130, yy, s["name"], 38, WHITE)
                v = money_man(s["vals"][k]); im = text_im(v, 40, col)
                paste_c(img, im, x0 + 700 - im.width / 2, yy)
            txt(img, x0 + 380, y0 + 60 + 90 * len(series) + 30, f"{LB[k]}{'년 말' if LB[k].isdigit() else ''} 기준", 28, GRAY, bold=False)
        if hl is not None and hl <= n_show + 1e-6:
            s = series[0]; px, py = X(hl), Y(s["vals"][hl]); col = tuple(s["color"])
            pul = 1 + 0.15 * math.sin(t_seg * 6)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            r = 18 * pul; d.ellipse([px - r, py - r, px + r, py + r], outline=col + (255,), width=5)
            img.alpha_composite(lay)
            lab = money_man(s["vals"][hl]); im = text_im(lab, 38, NAVY)
            bw, bh = im.width + 40, im.height + 14
            bx = min(max(px, x0 + bw / 2 + 10), x1 - bw / 2 - 10); by = max(py - 60, y0 + 30)
            rbox(img, [bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2], col + (255,), r=bh / 2)
            paste_c(img, im, bx, by)

    # ---- scene painters: f(img, sc, li, lt, st) where li=line index, lt=time in line, st=time in scene ----
    def p_intro(img, sc, li, lt, st):
        txt(img, W / 2, 250, "10년 전 1,000만원", 110, WHITE, scale=0.95 + 0.05 * ease(st / 0.4))
        txt(img, W / 2, 400, "지금은 얼마가 됐을까?", 84, GOLD, stroke=5, sfill=(60, 30, 0))
        for i, s in enumerate(ST):
            a = ease((st - 0.4 - 0.3 * i) / 0.4) if li == 1 or st > 3 else (1 if st > 0 else 0)
            x = W / 2 + (i - 1) * 420; y = 650 + 10 * math.sin(st * 3 + i)
            rbox(img, [x - 180, 540, x + 180, 800], (255, 255, 255, 20), outline=(255, 255, 255, 50))
            paste_c(img, emoji(s["emoji"], 130), x, y - 20)
            txt(img, x, 750, s["name"], 46, WHITE)
    def p_rules(img, sc, li, lt, st):
        txt(img, W / 2, 210, "계산 방법", 80, WHITE)
        items = [("🛒", "매수 시점", "2016년 마지막 거래일"), ("💰", "투자금", "종목마다 1,000만원"),
                 ("📊", "가격 기준", "액면분할 반영 종가"), ("✂️", "제외", "배당·세금·수수료")]
        for i, (e, a, b) in enumerate(items):
            al = ease((st - 0.35 * i) / 0.4) if i < 2 else ease((st - (vlen["b1"] + 0.6) - 0.35 * (i - 2)) / 0.4)
            if al <= 0: continue
            x = 300 + i * 440
            rbox(img, [x - 190, 360, x + 190, 760], (255, 255, 255, int(22 * al)), outline=(255, 255, 255, int(50 * al)))
            paste_c(img, emoji(e, 120), x, 470, alpha=al)
            txt(img, x, 600, a, 40, GRAY, alpha=al); txt(img, x, 670, b, 40, WHITE, alpha=al, maxw=360)
    def p_stock(img, sc, li, lt, st):
        s = ST[sc["stock"]]; L = sc["lines"][li]
        prev = sc["lines"][li - 1]["upto"] if li > 0 else 0
        n_show = prev + (L["upto"] - prev) * ease(lt / 1.2)
        rbox(img, [60, 140, 640, 880], (255, 255, 255, 16), outline=(255, 255, 255, 40))
        paste_c(img, emoji(s["emoji"], 170), 350, 290 + 8 * math.sin(st * 3))
        txt(img, 350, 450, s["name"], 72, WHITE)
        txt(img, 350, 520, f"2016년 말 {s['prices'][0]:,}원", 36, GRAY, bold=False)
        hl = L["hl"]; v = s["vals"][hl]
        txt(img, 350, 610, f"{LB[hl]}{'년 말' if LB[hl].isdigit() else ''} 1,000만원은", 36, GRAY)
        txt(img, 350, 700, money_man(v), 76, tuple(s["color"]), stroke=3, sfill=(0, 0, 0), maxw=540)
        m = v / 1000
        pill(img, 350, 800, f"{m:.1f}배" if m >= 1 else f"{(m - 1) * 100:.0f}%", 44,
             (tuple(s["color"]) if m >= 1 else RED) + (255,), NAVY)
        vmax = max(s["vals"]) * 1.12
        rbox(img, [680, 140, 1860, 880], (0, 0, 0, 70), outline=(255, 255, 255, 30))
        chart(img, [s], (690, 150, 1850, 875), n_show, lt, vmax, hl=hl)
    def p_compare(img, sc, li, lt, st):
        txt(img, W / 2, 175, "같은 1,000만원, 10년 뒤", 64, WHITE)
        n_show = (len(LB) - 1) * ease(st / max(1.0, vlen["f1"] + 0.3))
        vmax = max(max(s["vals"]) for s in ST) * 1.12
        rbox(img, [80, 230, 1840, 880], (0, 0, 0, 70), outline=(255, 255, 255, 30))
        chart(img, ST, (90, 240, 1830, 875), n_show, lt, vmax, labels_end=True)
    def p_lessons(img, sc, li, lt, st):
        txt(img, W / 2, 190, "숫자로 본 3가지", 76, WHITE)
        L = sc["lines"][li]; show = L.get("show", 0)
        cards = [("📉", "중간엔 손실 구간", "현대차 2018년 말", "-19%"),
                 ("⏳", "수익은 최근에 몰렸다", "하이닉스 최근 2년", "약 7.7배"),
                 ("🎯", "종목 선택이 결과를 갈랐다", "같은 10년", "1.9배 ~ 29.9배")]
        for i, (e, a, b, c) in enumerate(cards):
            if i + 1 > show: continue
            al = ease((lt if i + 1 == show else 9) / 0.4)
            x = 360 + i * 600; sc_ = 0.9 + 0.1 * al
            rbox(img, [x - 270, 300, x + 270, 820], (255, 255, 255, 24), outline=GOLD + (int(140 * al),), width=4)
            paste_c(img, emoji(e, 120), x, 410, scale=sc_, alpha=al)
            txt(img, x, 540, a, 40, WHITE, alpha=al, maxw=500)
            txt(img, x, 620, b, 34, GRAY, alpha=al, bold=False)
            txt(img, x, 720, c, 64, GOLD, alpha=al, maxw=500)
    def p_outro(img, sc, li, lt, st):
        paste_c(img, emoji("📈", 150), W / 2 - 560, 300 + 8 * math.sin(st * 4))
        paste_c(img, emoji("💬", 150), W / 2 + 560, 300 - 8 * math.sin(st * 4))
        txt(img, W / 2, 300, "주식의 원리", 110, GOLD, stroke=5, sfill=(60, 30, 0))
        txt(img, W / 2, 450, "네이버 블로그에서 '주식의 원리' 검색", 50, WHITE)
        pill(img, W / 2, 590, "구독 · 좋아요 · 다음 종목 댓글로!", 52, RED + (255,), WHITE, padx=60, pady=34)
        txt(img, W / 2, 790, S["source"], 28, GRAY, bold=False)
        txt(img, W / 2, 835, S["disclaimer"], 28, GRAY, bold=False)
    PAINT = {"intro": p_intro, "rules": p_rules, "compare": p_compare, "lessons": p_lessons, "outro": p_outro}

    PRE, POST, SCENE_GAP = 0.3, 0.45, 0.5
    total = sum(SCENE_GAP + sum(PRE + vlen[l["k"]] + POST for l in sc["lines"]) for sc in S["scenes"])
    tl = {"voices": [], "cues": []}; t0 = 0.0; files = []; chapters = []
    for si, sc in enumerate(S["scenes"]):
        paint = PAINT.get(sc["id"], p_stock); bg = BGW if sc.get("stock") == 2 else BG
        segs = []; tt = SCENE_GAP
        for li, l in enumerate(sc["lines"]):
            segs.append((li, tt, tt + PRE + vlen[l["k"]] + POST)); tl["voices"].append([t0 + tt + PRE, f"{vdir}/{l['k']}.wav"])
            tl["cues"].append([t0 + tt, "tick"]); tt += PRE + vlen[l["k"]] + POST
        if sc["id"] in ("intro",) or sc.get("stock") == 2: tl["cues"].append([t0 + 0.05, "impact"])
        chapters.append((t0, sc["chapter"]))
        dur = tt; nfr = int(round(dur * FPS)); tmp = f"{out}/sc{si}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                              "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for fi in range(nfr):
            st = fi / FPS
            li, a, b = next(((li, a, b) for li, a, b in segs if st < b), segs[-1]) if st >= SCENE_GAP else (0, SCENE_GAP, 0)
            lt = max(0.0, st - a)
            img = bg.copy(); header(img, sc["chapter"]); paint(img, sc, li, lt, st)
            if st >= SCENE_GAP: caption(img, sc["lines"][li]["cap"], lt)
            fade = min(1, st / 0.35)
            img = img.convert("RGB")
            if fade < 1: img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, fade)
            ImageDraw.Draw(img).rectangle([0, 0, int(W * (t0 + st) / total), 7], fill=GOLD)
            p.stdin.write(img.tobytes())
            for li2, a2, b2 in segs:
                if fi == int(round(b2 * FPS)) - 2: img.save(f"{out}/q_{sc['lines'][li2]['k']}.png")
        p.stdin.close()
        if p.wait() != 0: sys.exit("encode failed")
        files.append(f"sc{si}.mp4"); t0 += nfr / FPS
    with open(f"{out}/list.txt", "w") as f: f.writelines(f"file '{x}'\n" for x in files)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt", "-c", "copy",
                    f"{out}/video.mp4"], check=True)
    tl["duration"] = t0; json.dump(tl, open(f"{out}/timeline.json", "w"), ensure_ascii=False)
    with open(f"{out}/chapters.txt", "w", encoding="utf-8") as f:
        for t, c in chapters: f.write(f"{int(t // 60)}:{int(t % 60):02d} {c}\n")
    thumbnail(S, f"{out}/thumbnail.png")
    print(f"ok duration={t0:.1f}s")

def thumbnail(S, path):
    w, h = 1280, 720
    img = make_bg((30, 16, 60), (8, 6, 20), [(1000, 360, 360, (255, 180, 40)), (200, 600, 260, (110, 70, 255))], w, h)
    big = S["stocks"][-1]; m = big["prices"][-1] / big["prices"][0]
    def t_l(x, cy, text, size, fill, stroke=0):
        im = text_im(text, size, fill, maxw=760, stroke=stroke, sfill=(0, 0, 0)); img.alpha_composite(im, (int(x), int(cy - im.height / 2)))
    t_l(50, 130, "10년 전", 96, WHITE, 6)
    t_l(50, 260, "1,000만원", 120, WHITE, 6)
    t_l(50, 420, "→ 3억?!", 150, GOLD, 8)
    t_l(56, 580, "삼성전자 · SK하이닉스 · 현대차", 44, (220, 225, 245), 4)
    paste_c(img, emoji(big["emoji"], 300), 1040, 300)
    im = text_im(f"{big['name']} 약 {m:.1f}배", 50, NAVY); bw, bh = im.width + 50, im.height + 20
    cx = min(1040, w - 30 - bw / 2)
    rbox(img, [cx - bw / 2, 520 - bh / 2, cx + bw / 2, 520 + bh / 2], GOLD + (255,), r=bh / 2); paste_c(img, im, cx, 520)
    img.convert("RGB").save(path)

if __name__ == "__main__":
    main(*sys.argv[1:4])
