"""Vertical (1080x1920) beauty RANKING Shorts renderer — '지금 뜨는 이야기' 화장품 순위 시리즈.
usage: python3 tools/beauty/render_rank.py SPEC.json TIMING.json OUT_DIR [--stills]
Normally called by make_rank.py. Writes OUT_DIR/video_only.mp4 (silent, 30fps) or OUT_DIR/stills/*.jpg, and OUT_DIR/thumb.jpg.

★ 2026-12-23 동수 요청으로 기본 렌더러는 render_comic.py(귀여운 캐릭터 코믹 버전, 템플릿 5종)입니다. make_rank.py 가 spec 에 "style" 이
없으면 코믹으로 그립니다(이 화면은 "style": "classic" 일 때만). 아래 FORMATS·SPEC 항목 키는 코믹 버전에서도 그대로 씁니다.

Look: soft pastel gradient background with slowly drifting colour blobs, twinkling sparkles, iris transition between
scenes, gradient + shimmer rank numbers, cards that float up, confetti + crown on the No.1 reveal.

FORMATS (spec "format", default "rank") — pick a different one each video so the channel doesn't look mass-produced:
  rank      countdown TOP N (items 3~6, countdown order)            -> podium hook, rank cards, ranking board
  vs        A vs B (exactly 2 items, A first)                         -> VS hook, split highlight cards, comparison table
            items[i] adds nothing new (tip = "이런 분께"); summary: {head, table[[항목, A값, B값] x3~5], verdict[A문장, B문장], lines}
  ox        O/X myth quiz (items 3~5): {q (question, <=3 lines), answer "O"|"X", short, emoji, big (one-line answer),
            bullets[<=1], tip, where, lines}. Line 1 asks, line 2 reveals (answer stamp appears with the 2nd line) -> O/X board
  steps     routine / order (items 3~6): {step, emoji, name, short, cat, big, bullets, tip, where, lines} -> timeline layout
  mistakes  common mistakes (items 3~5): {emoji, name (wrong habit), short, big (why it's bad, short), fix (what to do), fix_short,
            bullets[<=1], where, lines}. Line 1 = mistake, line 2 = fix (green box appears with the 2nd line)
  pick      type-by-type pick (items 3~5): {who (e.g. "건성 피부"), ask (default "라면?"), emoji, name, short, cat, big, bullets, tip,
            where, lines} -> question bubble + answer card, who->pick board
  Each non-rank item needs >=2 narration lines (the reveal is tied to line 2).

SPEC (see example_spec_rank.json and example_spec_formats.json):
  title, theme (rose|peach|lilac|mint|cream|sky|berry), brand, disclaimer, seed
  hook:    {tag, l1, big, l3, lines[{say, cap}]}
  items:   COUNTDOWN order (rank N first ... rank 1 last), 3~6 items:
           [{rank, emoji, maker (brand, small), name (product, big), cat (category pill), big (key fact/stat),
             sub (small text under big), bullets[str <=2], tip (one practical tip for this product/category, shown in a 💡 box),
             where (source chip), lines[{say, cap}]}]
  summary: {head, lines[{say, cap}]}   -> ranking board 1..N (rows slide in, medals for 1~3)
  cta:     {top, l1, l2, lines[{say, cap}]}
  thumb:   {tag, l1, big, l3} (optional; default = hook)
Scene order: hook, items (countdown), summary, cta. Captions (cap) appear at the bottom per narration line.
"""
import json, math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FM = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
FE = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
_fc = {}
def font(size, w="B"):
    k = (size, w)
    if k not in _fc: _fc[k] = ImageFont.truetype({"B": FB, "M": FM, "R": FR}[w], size, index=1)
    return _fc[k]

# name: bg top, bg bottom, accent, accent2, blob colours (3), ink (main text), soft ink, dark?
THEMES = {
    "rose":  dict(top=(255, 240, 244), bot=(255, 214, 228), acc=(236, 72, 128), acc2=(255, 150, 110),
                  blobs=[(255, 170, 200), (255, 205, 170), (220, 180, 255)], ink=(60, 24, 44), soft=(140, 96, 118), dark=False),
    "peach": dict(top=(255, 246, 236), bot=(255, 220, 200), acc=(242, 104, 72), acc2=(255, 176, 60),
                  blobs=[(255, 190, 150), (255, 225, 140), (255, 170, 190)], ink=(64, 32, 22), soft=(150, 104, 84), dark=False),
    "lilac": dict(top=(246, 240, 255), bot=(224, 212, 255), acc=(134, 84, 230), acc2=(255, 120, 180),
                  blobs=[(200, 170, 255), (255, 185, 225), (170, 205, 255)], ink=(40, 26, 70), soft=(116, 100, 150), dark=False),
    "mint":  dict(top=(236, 252, 246), bot=(204, 240, 228), acc=(16, 160, 132), acc2=(110, 140, 255),
                  blobs=[(150, 235, 205), (180, 210, 255), (255, 230, 170)], ink=(16, 52, 46), soft=(84, 128, 116), dark=False),
    "cream": dict(top=(255, 250, 240), bot=(246, 230, 210), acc=(196, 116, 70), acc2=(226, 108, 140),
                  blobs=[(250, 215, 175), (245, 190, 200), (255, 240, 190)], ink=(62, 40, 26), soft=(146, 116, 92), dark=False),
    "sky":   dict(top=(238, 247, 255), bot=(208, 228, 255), acc=(54, 124, 236), acc2=(255, 120, 160),
                  blobs=[(160, 205, 255), (255, 195, 215), (190, 240, 235)], ink=(20, 36, 70), soft=(92, 112, 150), dark=False),
    "berry": dict(top=(70, 18, 52), bot=(26, 8, 30), acc=(255, 104, 168), acc2=(255, 200, 120),
                  blobs=[(255, 80, 150), (160, 80, 255), (255, 160, 90)], ink=(255, 255, 255), soft=(230, 190, 215), dark=True),
}
WHITE = (255, 255, 255)

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def ease_back(x):
    x = max(0.0, min(1.0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def mix(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))

_cache = {}
def C(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

def fit(txt, size, w, maxw):
    while size > 20 and font(size, w).getlength(txt) > maxw: size -= 2
    return size

def text_img(txt, size, col=WHITE, w="B", stroke=0, scol=(0, 0, 0), maxw=None):
    def mk():
        s = fit(txt, size, w, maxw) if maxw else size
        f = font(s, w); b = f.getbbox(txt, stroke_width=stroke)
        im = Image.new("RGBA", (max(1, b[2] - b[0] + 8), max(1, b[3] - b[1] + 8)), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((4 - b[0], 4 - b[1]), txt, font=f, fill=col, stroke_width=stroke, stroke_fill=scol)
        return im
    return C(("t", txt, size, col, w, stroke, scol, maxw), mk)

def grad_text(txt, size, c1, c2, maxw=None, outline=WHITE, ow=10, shadow=True):
    """Text filled with a vertical c1->c2 gradient, white outline and a soft drop shadow."""
    def mk():
        s = fit(txt, size, "B", maxw) if maxw else size
        f = font(s, "B"); b = f.getbbox(txt, stroke_width=ow); pad = 40
        w, h = b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad
        m_fill = Image.new("L", (w, h), 0); ImageDraw.Draw(m_fill).text((pad - b[0], pad - b[1]), txt, font=f, fill=255)
        m_all = Image.new("L", (w, h), 0); ImageDraw.Draw(m_all).text((pad - b[0], pad - b[1]), txt, font=f, fill=255, stroke_width=ow, stroke_fill=255)
        g = Image.new("RGB", (1, h))
        for y in range(h): g.putpixel((0, y), mix(c1, c2, y / max(1, h - 1)))
        g = g.resize((w, h))
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        if shadow:
            sh = Image.new("RGBA", (w, h), c1 + (0,)); sh.putalpha(m_all.point(lambda v: v * 90 // 255))
            sh = sh.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(sh, (0, 10))
        ol = Image.new("RGBA", (w, h), outline + (255,)); ol.putalpha(m_all); im.alpha_composite(ol)
        fi = g.convert("RGBA"); fi.putalpha(m_fill); im.alpha_composite(fi)
        im._fillmask = m_fill
        return im
    return C(("g", txt, size, c1, c2, maxw, outline, ow, shadow), mk)

def shimmer(im, phase):
    """Diagonal light sweep across a grad_text image (phase 0..1 = left..right)."""
    if phase <= 0 or phase >= 1: return im
    w, h = im.size; band = Image.new("L", (w, h), 0); d = ImageDraw.Draw(band)
    x = -h + (w + 2 * h) * phase
    d.polygon([(x, h), (x + 70, h), (x + 70 + h * 0.5, 0), (x + h * 0.5, 0)], fill=170)
    band = band.filter(ImageFilter.GaussianBlur(8))
    from PIL import ImageChops
    band = ImageChops.multiply(band, im._fillmask)
    out = im.copy(); wl = Image.new("RGBA", (w, h), WHITE + (255,)); wl.putalpha(band); out.alpha_composite(wl)
    return out

def emoji(ch, size):
    def mk():
        f = ImageFont.truetype(FE, 109)
        im = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((90, 90), ch, font=f, embedded_color=True, anchor="mm")
        bb = im.getbbox()
        if not bb: return Image.new("RGBA", (size, size), (0, 0, 0, 0))
        im = im.crop(bb); s = size / max(im.size)
        return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    return C(("e", ch, size), mk)

def paste(cv, im, x, y, alpha=1.0, anchor="mm", scale=1.0, rot=0):
    if alpha <= 0.01 or scale <= 0.01: return
    if abs(scale - 1) > 0.01: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if abs(rot) > 0.3: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if anchor == "mm": x -= im.width // 2; y -= im.height // 2
    elif anchor == "mt": x -= im.width // 2
    elif anchor == "lm": y -= im.height // 2
    m = im.getchannel("A")
    if alpha < 0.99: m = m.point(lambda v: int(v * alpha))
    cv.paste(im, (int(x), int(y)), m)

def rbox(w, h, fill, r=36, outline=None, ow=0, shadow=None, grad=None):
    """Rounded box; shadow=(rgba) soft drop shadow; grad=(c1,c2) horizontal gradient fill."""
    def mk():
        pad = 40 if shadow else 0
        im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        if shadow:
            g = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(g).rounded_rectangle([pad, pad + 14, pad + w, pad + h + 14], r, fill=shadow)
            im.alpha_composite(g.filter(ImageFilter.GaussianBlur(20)))
        if grad:
            m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
            gi = Image.new("RGB", (w, 1))
            for x in range(w): gi.putpixel((x, 0), mix(grad[0], grad[1], x / max(1, w - 1)))
            gi = gi.resize((w, h)).convert("RGBA"); gi.putalpha(m); im.alpha_composite(gi, (pad, pad))
            if outline: ImageDraw.Draw(im).rounded_rectangle([pad, pad, pad + w - 1, pad + h - 1], r, outline=outline, width=ow)
        else:
            ImageDraw.Draw(im).rounded_rectangle([pad, pad, pad + w - 1, pad + h - 1], r, fill=fill, outline=outline, width=ow)
        return im
    return C(("r", w, h, fill, r, outline, ow, shadow, grad), mk)

def wrap(txt, size, w, maxw):
    f = font(size, w); out = []; cur = ""
    for word in txt.split(" "):
        t = (cur + " " + word).strip()
        if f.getlength(t) <= maxw or not cur: cur = t
        else: out.append(cur); cur = word
    if cur: out.append(cur)
    return out

# ---------------- background: gradient + drifting blobs (quarter res) + sparkles ----------------
QW, QH = W // 4, H // 4
class BG:
    def __init__(s, th, seed):
        s.th = th; rnd = random.Random(seed)
        base = Image.new("RGB", (QW, QH)); d = ImageDraw.Draw(base)
        for y in range(QH): d.line([(0, y), (QW, y)], fill=mix(th["top"], th["bot"], y / QH))
        s.base = base.convert("RGBA")
        s.blobs = []
        for i, col in enumerate(th["blobs"]):
            r = rnd.randint(95, 135); im = Image.new("RGBA", (r * 4, r * 4), (0, 0, 0, 0))
            ImageDraw.Draw(im).ellipse([r, r, r * 3, r * 3], fill=col + (150 if not th["dark"] else 120,))
            im = im.filter(ImageFilter.GaussianBlur(r * 0.55))
            s.blobs.append(dict(im=im, cx=rnd.uniform(0.1, 0.9) * QW, cy=(0.15 + 0.33 * i) * QH,
                                ax=rnd.uniform(25, 45), ay=rnd.uniform(25, 50), fx=rnd.uniform(0.07, 0.13), fy=rnd.uniform(0.05, 0.1), ph=rnd.uniform(0, 6.28)))
        s.sp = [dict(x=rnd.uniform(40, W - 40), y=rnd.uniform(160, H - 380), sz=rnd.uniform(7, 16), ph=rnd.uniform(0, 6.28),
                     sp=rnd.uniform(1.2, 2.4), vy=rnd.uniform(6, 18)) for _ in range(22)]
        s.spc = th["acc2"] if th["dark"] else WHITE
    def frame(s, T):
        im = s.base.copy()
        for b in s.blobs:
            x = b["cx"] + b["ax"] * math.sin(T * b["fx"] * 6.28 + b["ph"]); y = b["cy"] + b["ay"] * math.cos(T * b["fy"] * 6.28 + b["ph"])
            im.alpha_composite(b["im"], (int(x - b["im"].width / 2), int(y - b["im"].height / 2)))
        return im.convert("RGB").resize((W, H), Image.BILINEAR)
    def sparkles(s, cv, T):
        d = ImageDraw.Draw(cv, "RGBA")
        for p in s.sp:
            a = 0.5 + 0.5 * math.sin(T * p["sp"] + p["ph"])
            if a < 0.15: continue
            x = p["x"]; y = (p["y"] - T * p["vy"]) % (H - 500) + 160; r = p["sz"] * (0.6 + 0.4 * a)
            col = s.spc + (int(220 * a),)
            d.polygon([(x, y - r * 1.8), (x + r * 0.35, y - r * 0.35), (x + r * 1.8, y), (x + r * 0.35, y + r * 0.35),
                       (x, y + r * 1.8), (x - r * 0.35, y + r * 0.35), (x - r * 1.8, y), (x - r * 0.35, y - r * 0.35)], fill=col)

class Ctx:
    def __init__(s, spec, kind, data, idx, tm, before, total, n_items):
        s.spec, s.kind, s.d, s.idx, s.before, s.total, s.n_items = spec, kind, data, idx, before, total, n_items
        s.dur = tm["dur"]; s.st = [a for a, b in tm["lines"]]; s.en = [b for a, b in tm["lines"]]
        s.caps = [l.get("cap", l["say"]) for l in data["lines"]]
        s.th = THEMES.get(spec.get("theme", "rose"), THEMES["rose"]); s.acc, s.acc2 = s.th["acc"], s.th["acc2"]
        s.ink, s.soft = s.th["ink"], s.th["soft"]

def caption(cv, c, li, lt):
    txt = c.caps[li]; lines = []
    for part in txt.split("\n"): lines += wrap(part, 52, "B", W - 220)
    lines = lines[:2]; k = ease(lt / 0.25)
    if k <= 0.01: return
    ims = [text_img(ln, 52, WHITE, "B", maxw=W - 200) for ln in lines]
    bw = max(i.width for i in ims) + 90; bh = 40 + 74 * len(ims)
    y0 = 1640 + (1 - k) * 24
    paste(cv, rbox(bw, bh, (30, 16, 34, 200), 40), W // 2, y0 + bh // 2 - 20, k)
    for i, im in enumerate(ims): paste(cv, im, W // 2, y0 + 17 + i * 74, k)

def header(cv, c, t):
    d = ImageDraw.Draw(cv, "RGBA")
    brand = c.spec.get("brand", "지금 뜨는 이야기")
    im = text_img(brand, 34, c.ink if not c.th["dark"] else WHITE, "M")
    paste(cv, rbox(im.width + 60, 66, (255, 255, 255, 150) if not c.th["dark"] else (0, 0, 0, 110), 33), W // 2, 125)
    paste(cv, im, W // 2, 125)
    p = (c.before + t) / c.total
    d.rounded_rectangle([70, 62, W - 70, 72], 5, fill=(255, 255, 255, 120) if not c.th["dark"] else (255, 255, 255, 40))
    x2 = 70 + int((W - 140) * p)
    if x2 > 80:
        bar = rbox(x2 - 70, 10, None, 5, grad=(c.acc, c.acc2)); paste(cv, bar, 70, 62, anchor="lt")

def li_at(c, t):
    li = 0
    for i, s in enumerate(c.st):
        if t >= s - 0.05: li = i
    return li

def iris(cv, c, t):
    """Scene-in transition: a soft accent circle blooming out from the centre."""
    if t > 0.45: return
    k = ease(t / 0.45); r = 80 + 1400 * k; a = int(150 * (1 - k))
    d = ImageDraw.Draw(cv, "RGBA"); col = c.acc2 if c.idx % 2 else c.acc
    d.ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], fill=col + (a,))

def confetti(cv, c, t, seed):
    if t > 3.2: return
    rnd = random.Random(seed); d = ImageDraw.Draw(cv, "RGBA")
    cols = [c.acc, c.acc2, (255, 214, 90), (120, 200, 255), (255, 255, 255)]
    for i in range(70):
        x0 = rnd.uniform(0, W); vy = rnd.uniform(380, 720); vx = rnd.uniform(-90, 90); delay = rnd.uniform(0, 0.6)
        tt = t - delay
        if tt < 0: continue
        x = x0 + vx * tt + 30 * math.sin(tt * 5 + i); y = -40 + vy * tt
        if y > H: continue
        a = int(255 * min(1, (3.2 - t) / 0.6)); ang = tt * rnd.uniform(4, 9) + i
        w, h = rnd.uniform(10, 18), rnd.uniform(18, 30); ca, sa = math.cos(ang), math.sin(ang) * 0.5 + 0.5
        pts = [(x + ca * dx * w - math.sin(ang) * dy * h * sa, y + math.sin(ang) * dx * w + ca * dy * h * sa) for dx, dy in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]
        d.polygon(pts, fill=cols[i % len(cols)] + (a,))

# ---------------- scenes ----------------
def d_hook(cv, c, t, li, still=False):
    h = c.d
    k1 = 1 if still else ease(t / 0.35)
    tag = text_img(h.get("tag", ""), 46, WHITE, "B")
    paste(cv, rbox(tag.width + 80, 88, None, 44, grad=(c.acc, c.acc2), shadow=c.acc + (90,)), W // 2, 360, k1, scale=1 if still else max(0.01, ease_back(t / 0.4)))
    paste(cv, tag, W // 2, 358, k1, scale=1 if still else max(0.01, ease_back(t / 0.4)))
    paste(cv, text_img(h.get("l1", ""), 88, c.ink, "B", maxw=W - 120), W // 2, 540 + (0 if still else (1 - k1) * 40), k1)
    kb = 1 if still else ease_back((t - 0.15) / 0.55)
    big = grad_text(h.get("big", ""), 176, c.acc, c.acc2, maxw=W - 60)
    big = shimmer(big, ((t - 0.8) % 2.6) / 1.0 if not still else 0)
    paste(cv, big, W // 2, 730, 1 if still else ease(t / 0.3), scale=max(0.01, kb))
    paste(cv, text_img(h.get("l3", ""), 104, c.ink, "B", maxw=W - 120), W // 2, 920 + (0 if still else (1 - k1) * 40), k1)
    if teaser(cv, c, t, still): return
    # podium teaser: N cards with '?' that flip in
    n = c.n_items; cw = min(150, (W - 160) // max(1, n) - 20); gap = cw + 22; x0 = W // 2 - gap * (n - 1) / 2
    for i in range(n):
        ka = 1 if still else ease_back((t - 0.6 - i * 0.14) / 0.45)
        rank = n - i
        y = 1170 + (0 if rank > 3 else -(4 - rank) * 26)
        bob = 0 if still else 6 * math.sin(t * 3 + i)
        paste(cv, rbox(cw, cw + 40, (255, 255, 255, 235), 30, shadow=c.acc + (60,)), x0 + i * gap, y + bob, ka, scale=max(0.01, ka))
        paste(cv, text_img(f"{rank}위", 38, c.acc, "B"), x0 + i * gap, y - 30 + bob, ka, scale=max(0.01, ka))
        paste(cv, text_img("?", 64, c.soft, "B"), x0 + i * gap, y + 34 + bob, ka, scale=max(0.01, ka))

def d_item(cv, c, t, li, still=False):
    it = c.d; rank = it.get("rank", c.n_items - c.idx + 1); top1 = rank == 1
    k = 1 if still else ease(t / 0.45); dy = 0 if still else (1 - k) * 70
    if top1 and not still: confetti(cv, c, t, 77 + c.idx)
    # rank number (gradient + shimmer), crown for No.1, medal for 2/3
    kr = 1 if still else ease_back((t - 0.05) / 0.5)
    rk = grad_text(f"{rank}위", 210 if top1 else 180, c.acc, c.acc2)
    if not still: rk = shimmer(rk, (t - 0.5) / 0.9)
    paste(cv, rk, W // 2, 330, 1 if still else ease(t / 0.25), scale=max(0.01, kr))
    if top1: paste(cv, emoji("👑", 120), W // 2 - 170, 238, 1 if still else ease((t - 0.3) / 0.3), scale=1 if still else max(0.01, ease_back((t - 0.3) / 0.5)), rot=22 + (0 if still else 6 * math.sin(t * 2.5)))
    elif rank <= 3: paste(cv, emoji("🥈" if rank == 2 else "🥉", 96), W // 2 + 230, 300, 1 if still else ease((t - 0.3) / 0.3))
    # product card
    cw, chh = 920, 500; cy = 500
    paste(cv, rbox(cw, chh, (255, 255, 255, 242), 54, shadow=c.acc + (70,)), W // 2, cy + chh // 2 + dy, k)
    ke = 1 if still else ease_back((t - 0.15) / 0.55)
    bob = 0 if still else 8 * math.sin(t * 2.2)
    paste(cv, rbox(170, 170, None, 85, grad=(mix(c.acc, WHITE, 0.75), mix(c.acc2, WHITE, 0.7))), W // 2, cy + 110 + dy, k)
    paste(cv, emoji(it.get("emoji", "💄"), 120), W // 2, cy + 110 + dy + bob, 1, scale=max(0.01, ke))
    yy = cy + 230
    if it.get("maker"): paste(cv, text_img(it["maker"], 40, (130, 120, 140), "M", maxw=cw - 100), W // 2, yy + dy, k); yy += 60
    nl = wrap(it.get("name", ""), 60, "B", cw - 100)[:2]
    for i, ln in enumerate(nl): paste(cv, text_img(ln, 60, (40, 26, 48), "B", maxw=cw - 90), W // 2, yy + i * 74 + dy, k)
    yy += len(nl) * 74 + 6
    if it.get("cat"):
        cat = text_img(it["cat"], 34, c.acc, "B")
        paste(cv, rbox(cat.width + 50, 58, mix(c.acc, WHITE, 0.86) + (255,), 29), W // 2, yy + dy, k); paste(cv, cat, W // 2, yy + dy, k)
    # highlight pill
    kb = 1 if still else ease_back((t - 0.45) / 0.5)
    yb = cy + chh + 85
    bigim = text_img(it.get("big", ""), 62, WHITE, "B", maxw=860)
    paste(cv, rbox(bigim.width + 90, 112, None, 56, grad=(c.acc, c.acc2), shadow=c.acc + (90,)), W // 2, yb, 1 if still else ease((t - 0.45) / 0.3), scale=max(0.01, kb))
    paste(cv, bigim, W // 2, yb - 2, 1 if still else ease((t - 0.45) / 0.3), scale=max(0.01, kb))
    if it.get("sub"): paste(cv, text_img(it["sub"], 38, c.soft, "M", maxw=W - 160), W // 2, yb + 92, 1 if still else ease((t - 0.6) / 0.4))
    # bullets slide in from the left, one per narration line
    y2 = yb + 165; bl = it.get("bullets", [])[:2]
    for i, b in enumerate(bl):
        st = c.st[min(i, len(c.st) - 1)] + 0.25 * i
        kk = 1 if still else ease((t - st) / 0.4)
        if kk <= 0.01: continue
        y = y2 + i * 88; x = 120 - (0 if still else (1 - kk) * 80)
        paste(cv, rbox(56, 56, None, 28, grad=(c.acc, c.acc2)), x + 28, y, kk)
        paste(cv, text_img("✓", 34, WHITE, "B"), x + 28, y - 2, kk)
        paste(cv, text_img(b, 42, c.ink, "M", maxw=W - 300), x + 80, y, kk, anchor="lm")
    if it.get("tip"):
        kt = 1 if still else ease_back((t - c.st[-1] - 0.1) / 0.5)
        tl = wrap(it["tip"], 38, "B", 760)[:2]; th_ = 44 + 54 * len(tl); ty = y2 + len(bl) * 88 + 10 + th_ // 2
        paste(cv, rbox(900, th_, mix(c.acc2, WHITE, 0.82) + (250,), 32, outline=c.acc2, ow=3), W // 2, ty, min(1, max(0, kt)), scale=max(0.01, kt))
        paste(cv, emoji("💡", 52), W // 2 - 400, ty, min(1, max(0, kt)), scale=max(0.01, kt))
        for i, ln in enumerate(tl):
            paste(cv, text_img(ln, 38, (60, 36, 40), "B", maxw=760), W // 2 - 350, ty - (len(tl) - 1) * 27 + i * 54, min(1, max(0, kt)), anchor="lm")
    if it.get("where"):
        kw = 1 if still else ease((t - c.st[-1]) / 0.4)
        im = text_img("출처 · " + it["where"], 28, c.soft, "M", maxw=W - 200)
        paste(cv, im, W // 2, 462, kw)

def d_summary(cv, c, t, li, still=False):
    rows = c.d.get("rows", [])
    k = 1 if still else ease(t / 0.4)
    head = grad_text(c.d.get("head", "캡처해 두세요!"), 96, c.acc, c.acc2, maxw=W - 100)
    paste(cv, shimmer(head, ((t - 0.5) % 2.4) / 1.0) if not still else head, W // 2, 330, k, scale=1 if still else max(0.01, ease_back(t / 0.5)))
    n = len(rows); rowh = min(170, 1000 // max(1, n)); top = 480
    for i, (rank, name, maker) in enumerate(rows):
        kk = 1 if still else ease((t - 0.3 - i * 0.22) / 0.45)
        if kk <= 0.01: continue
        y = top + i * rowh + rowh // 2; x = W // 2 + (0 if still else (1 - kk) * 300)
        first = rank == 1
        paste(cv, rbox(940, rowh - 26, (255, 255, 255, 245), 40, shadow=c.acc + (50,), outline=c.acc if first else None, ow=5 if first else 0), x, y, kk)
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank)
        if medal: paste(cv, emoji(medal, 74), x - 400, y, kk)
        else: paste(cv, text_img(f"{rank}", 52, c.acc, "B"), x - 400, y, kk)
        paste(cv, text_img(name, 46, (40, 26, 48), "B", maxw=640), x - 330, y - (20 if maker else 0), kk, anchor="lm")
        if maker: paste(cv, text_img(maker, 30, (140, 128, 150), "M", maxw=640), x - 330, y + 30, kk, anchor="lm")

def d_cta(cv, c, t, li, still=False):
    s = c.d; k = 1 if still else ease(t / 0.4)
    paste(cv, text_img(s.get("top", ""), 70, c.ink, "B", maxw=W - 100), W // 2, 400, k)
    hb = 1 if still else (ease_back(t / 0.5) * (1 + 0.06 * math.sin(t * 7)))
    paste(cv, emoji("💖", 230), W // 2, 640, k, scale=max(0.01, hb))
    paste(cv, grad_text(s.get("l1", ""), 78, c.acc, c.acc2, maxw=W - 100, ow=8), W // 2, 870, k)
    paste(cv, text_img(s.get("l2", ""), 50, c.ink, "B", maxw=W - 120), W // 2, 980, k)
    kb = 1 if still else ease((t - 0.6) / 0.4)
    pulse = 1 + (0 if still else 0.04 * math.sin(t * 6))
    paste(cv, rbox(580, 136, (255, 40, 70, 255), 68, shadow=(255, 40, 70, 120)), W // 2, 1190, kb, scale=pulse)
    paste(cv, text_img("구독하기  🔔" if False else "구독하기", 62, WHITE, "B"), W // 2, 1186, kb, scale=pulse)
    disc = c.spec.get("disclaimer", "")
    if disc:
        for i, ln in enumerate(wrap(disc, 28, "R", W - 180)[:3]):
            paste(cv, text_img(ln, 28, c.soft, "R"), W // 2, 1350 + i * 42, kb)

# ---------------- other formats (spec["format"]): rank | vs | ox | steps | mistakes | pick ----------------
FORMATS = ("rank", "vs", "ox", "steps", "mistakes", "pick")
GOOD, BAD = (22, 170, 110), (232, 56, 72)

def fmt(spec): return spec.get("format", "rank") if spec.get("format", "rank") in FORMATS else "rank"

def is_emo(s): return bool(s) and ord(s[0]) > 0x2000 and not (0xAC00 <= ord(s[0]) <= 0xD7A3)

def tipbox(cv, c, t, y, txt, icon="💡", col=None, still=False, start=None):
    """Rounded tip box; appears with the last narration line unless start is given."""
    if not txt: return y
    st = c.st[-1] if start is None else start
    kt = 1 if still else ease_back((t - st - 0.1) / 0.5); a = min(1, max(0, kt))
    col = col or c.acc2
    tl = wrap(txt, 40, "B", 740)[:2]; th_ = 48 + 56 * len(tl); ty = y + th_ // 2
    paste(cv, rbox(900, th_, mix(col, WHITE, 0.84) + (250,), 32, outline=col, ow=4), W // 2, ty, a, scale=max(0.01, kt))
    paste(cv, emoji(icon, 54), W // 2 - 398, ty, a, scale=max(0.01, kt))
    for i, ln in enumerate(tl):
        paste(cv, text_img(ln, 40, (50, 34, 40), "B", maxw=760), W // 2 - 345, ty - (len(tl) - 1) * 28 + i * 56, a, anchor="lm")
    return y + th_

def bullets_at(cv, c, t, y, bl, still=False, x0=120, icon="✓", col=None):
    col = col or c.acc
    for i, b in enumerate(bl[:2]):
        st = c.st[min(i, len(c.st) - 1)] + 0.25 * i; kk = 1 if still else ease((t - st) / 0.4)
        if kk <= 0.01: continue
        yy = y + i * 86; x = x0 - (0 if still else (1 - kk) * 80)
        paste(cv, rbox(56, 56, col + (255,), 28), x + 28, yy, kk); paste(cv, text_img(icon, 34, WHITE, "B"), x + 28, yy - 2, kk)
        paste(cv, text_img(b, 42, c.ink, "M", maxw=W - x0 - 180), x + 80, yy, kk, anchor="lm")
    return y + 86 * len(bl[:2])

def where_chip(cv, c, t, y, it, still=False):
    if it.get("where"):
        kw = 1 if still else ease((t - c.st[-1]) / 0.4)
        paste(cv, text_img("출처 · " + it["where"], 28, c.soft, "M", maxw=W - 200), W // 2, y, kw)

def name_lines(cv, c, txt, y, k, dy=0, size=60, maxw=820, col=(40, 26, 48)):
    nl = wrap(txt, size, "B", maxw)[:2]
    for i, ln in enumerate(nl): paste(cv, text_img(ln, size, col, "B", maxw=maxw + 10), W // 2, y + i * (size + 14) + dy, k)
    return y + len(nl) * (size + 14)

def pill(cv, c, t, y, txt, still=False, start=0.45, grad=None, size=60):
    if not txt: return
    kb = 1 if still else ease_back((t - start) / 0.5); a = 1 if still else ease((t - start) / 0.3)
    im = text_img(txt, size, WHITE, "B", maxw=860); g = grad or (c.acc, c.acc2)
    paste(cv, rbox(im.width + 90, size + 52, None, (size + 52) // 2, grad=g, shadow=g[0] + (90,)), W // 2, y, a, scale=max(0.01, kb))
    paste(cv, im, W // 2, y - 2, a, scale=max(0.01, kb))

# --- hook teasers (the text part of the hook is shared) ---
def teaser(cv, c, t, still):
    f = fmt(c.spec); items = c.spec["items"]; n = len(items)
    if f == "vs":
        for i, (it, x) in enumerate(zip(items[:2], (W // 2 - 250, W // 2 + 250))):
            ka = 1 if still else ease_back((t - 0.5 - i * 0.2) / 0.5); bob = 0 if still else 8 * math.sin(t * 2.6 + i * 2)
            col = c.acc if i == 0 else c.acc2
            paste(cv, rbox(330, 330, (255, 255, 255, 240), 165, outline=col, ow=10, shadow=col + (80,)), x, 1180 + bob, ka, scale=max(0.01, ka))
            paste(cv, emoji(it.get("emoji", "💄"), 170), x, 1180 + bob, ka, scale=max(0.01, ka))
            lab = text_img(it.get("short", it.get("name", ""))[:10], 42, c.ink, "B", maxw=380)
            paste(cv, lab, x, 1395, ka)
        kv = 1 if still else ease_back((t - 0.9) / 0.5)
        paste(cv, grad_text("VS", 150, BAD, (255, 170, 60)), W // 2, 1180, kv, scale=max(0.01, kv) * (1 + (0 if still else 0.05 * math.sin(t * 8))), rot=-8)
    elif f == "ox":
        for i, (sym, col, x) in enumerate((("O", (40, 120, 255), W // 2 - 220), ("X", BAD, W // 2 + 220))):
            ka = 1 if still else ease_back((t - 0.5 - i * 0.25) / 0.5); bob = 0 if still else 14 * math.sin(t * 3 + i * 3)
            paste(cv, rbox(320, 320, (255, 255, 255, 245), 160, shadow=col + (90,)), x, 1200 + bob, ka, scale=max(0.01, ka))
            if sym == "O":
                im = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse([18, 18, 202, 202], outline=col, width=34)
            else:
                im = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.line([30, 30, 190, 190], fill=col, width=38); d.line([190, 30, 30, 190], fill=col, width=38)
            paste(cv, im, x, 1200 + bob, ka, scale=max(0.01, ka))
        paste(cv, text_img(f"총 {n}문제 · 몇 개 맞힐까요?", 46, c.soft, "B"), W // 2, 1440, 1 if still else ease((t - 1.0) / 0.4))
    elif f == "steps":
        gap = min(190, (W - 200) // max(1, n)); x0 = W // 2 - gap * (n - 1) / 2; y = 1200
        d = ImageDraw.Draw(cv, "RGBA"); kl = 1 if still else ease((t - 0.4) / 1.2)
        if n > 1:
            d.rounded_rectangle([x0, y - 6, x0 + (gap * (n - 1)) * kl, y + 6], 6, fill=c.acc + (200,))
        for i, it in enumerate(items):
            ka = 1 if still else ease_back((t - 0.5 - i * 0.18) / 0.45); x = x0 + i * gap
            paste(cv, rbox(130, 130, None, 65, grad=(c.acc, c.acc2), shadow=c.acc + (80,)), x, y, ka, scale=max(0.01, ka))
            paste(cv, text_img(str(it.get("step", i + 1)), 64, WHITE, "B"), x, y - 4, ka, scale=max(0.01, ka))
            paste(cv, emoji(it.get("emoji", "✨"), 76), x, y + 130, ka, scale=max(0.01, ka))
    elif f == "mistakes":
        for i, it in enumerate(items[:6]):
            ka = 1 if still else ease_back((t - 0.5 - i * 0.16) / 0.45)
            x = W // 2 + (i - (min(n, 6) - 1) / 2) * 160; y = 1190 + (0 if still else 6 * math.sin(t * 3 + i))
            paste(cv, rbox(140, 140, (255, 255, 255, 235), 36, shadow=BAD + (60,)), x, y, ka, scale=max(0.01, ka))
            paste(cv, emoji(it.get("emoji", "💄"), 86), x, y, ka, scale=max(0.01, ka))
            paste(cv, emoji("❌", 56), x + 52, y - 52, ka, scale=max(0.01, ka))
        paste(cv, text_img("혹시 나도?", 52, BAD, "B"), W // 2, 1380, 1 if still else ease((t - 1.0) / 0.4))
    elif f == "pick":
        whos = [it.get("who", "") for it in items][:6]; cols = 2; rows_ = (len(whos) + 1) // 2
        for i, w in enumerate(whos):
            ka = 1 if still else ease_back((t - 0.5 - i * 0.15) / 0.45)
            x = W // 2 + (-230 if i % 2 == 0 else 230) if len(whos) > 1 else W // 2; y = 1110 + (i // cols) * 130
            im = text_img(w, 44, c.ink, "B", maxw=380)
            paste(cv, rbox(420, 100, (255, 255, 255, 240), 50, outline=c.acc, ow=4), x, y, ka, scale=max(0.01, ka))
            paste(cv, im, x, y - 2, ka, scale=max(0.01, ka))
        paste(cv, text_img("나는 어디에 해당할까?", 46, c.soft, "B"), W // 2, 1130 + rows_ * 130, 1 if still else ease((t - 1.0) / 0.4))
    else:
        return False
    return True

# --- item scenes ---
def d_vs(cv, c, t, li, still=False):
    it = c.d; items = c.spec["items"]; side = c.idx - 1  # 0 = A, 1 = B
    k = 1 if still else ease(t / 0.45)
    for i, (o, x) in enumerate(zip(items[:2], (W // 2 - 230, W // 2 + 230))):
        on = i == side; col = c.acc if i == 0 else c.acc2
        s = 1.0 if on else 0.72; a = 1.0 if on else 0.55
        paste(cv, rbox(250, 250, (255, 255, 255, 245), 125, outline=col if on else None, ow=10, shadow=col + (90,) if on else None), x, 330, a * k, scale=s)
        paste(cv, emoji(o.get("emoji", "💄"), 130), x, 330 + (0 if still or not on else 8 * math.sin(t * 2.4)), a * k, scale=s)
        paste(cv, text_img("AB"[i], 50, WHITE, "B"), x - 95 * s, 230, a * k)
    paste(cv, grad_text("VS", 84, BAD, (255, 170, 60)), W // 2, 330, k, rot=-8)
    col = c.acc if side == 0 else c.acc2
    dy = 0 if still else (1 - k) * 60; y = 520
    paste(cv, rbox(920, 300, (255, 255, 255, 242), 48, shadow=col + (70,)), W // 2, y + 150 + dy, k)
    if it.get("cat"):
        cat = text_img(it["cat"], 34, col, "B"); paste(cv, rbox(cat.width + 50, 58, mix(col, WHITE, 0.86) + (255,), 29), W // 2, y + 60 + dy, k); paste(cv, cat, W // 2, y + 60 + dy, k)
    name_lines(cv, c, it.get("name", ""), y + 150, k, dy)
    pill(cv, c, t, 920, it.get("big", ""), still, grad=(col, mix(col, WHITE, 0.35)))
    if it.get("sub"): paste(cv, text_img(it["sub"], 38, c.soft, "M", maxw=W - 160), W // 2, 1010, 1 if still else ease((t - 0.6) / 0.4))
    yb = bullets_at(cv, c, t, 1100, it.get("bullets", []), still, col=col)
    tipbox(cv, c, t, yb + 10, it.get("tip", ""), "🙋", col, still)
    where_chip(cv, c, t, 1590, it, still)

def ox_mark(sym, size, col):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = max(8, size // 7)
    if sym == "O": d.ellipse([w, w, size - w, size - w], outline=col, width=w)
    else: d.line([w * 1.4, w * 1.4, size - w * 1.4, size - w * 1.4], fill=col, width=w); d.line([size - w * 1.4, w * 1.4, w * 1.4, size - w * 1.4], fill=col, width=w)
    return im

def d_ox(cv, c, t, li, still=False):
    it = c.d; q = c.idx; k = 1 if still else ease(t / 0.4)
    paste(cv, grad_text(f"Q{q}.", 150, c.acc, c.acc2), W // 2, 300, k, scale=1 if still else max(0.01, ease_back(t / 0.5)))
    # question bubble
    ql = wrap(it.get("q", ""), 58, "B", 800)[:3]; bh = 90 + 76 * len(ql)
    paste(cv, rbox(920, bh, (255, 255, 255, 245), 50, shadow=c.acc + (70,)), W // 2, 440 + bh // 2, k)
    paste(cv, emoji(it.get("emoji", "🤔"), 90), W // 2 + 410, 440, k, rot=12)
    for i, ln in enumerate(ql): paste(cv, text_img(ln, 58, (40, 26, 48), "B", maxw=820), W // 2, 440 + 45 + 38 + i * 76, k)
    yq = 440 + bh + 40
    ans = (it.get("answer", "X") or "X").upper()[0]; col = (40, 120, 255) if ans == "O" else BAD
    rev = c.st[1] if len(c.st) > 1 else c.st[0] + 1.5   # answer appears with the 2nd narration line
    kr = 1 if still else ease_back((t - rev) / 0.45)
    if still or t >= rev - 0.05:
        # answer stamp
        paste(cv, rbox(330, 330, mix(col, WHITE, 0.9) + (255,), 165, outline=col, ow=8), W // 2, yq + 175, min(1, max(0, kr)), scale=max(0.01, kr * (1.0 if still else 1 + 0.25 * max(0, 1 - (t - rev) / 0.3))), rot=-10)
        paste(cv, ox_mark(ans, 240, col), W // 2, yq + 175, min(1, max(0, kr)), scale=max(0.01, kr), rot=-10)
        y = yq + 400
        pill(cv, c, t, y, it.get("big", ""), still, start=rev + 0.3, grad=(col, mix(col, WHITE, 0.35)), size=54)
        yb = bullets_at(cv, c, t, y + 110, it.get("bullets", [])[:1], still, col=col)
        tipbox(cv, c, t, yb + 6, it.get("tip", ""), "💡", c.acc2, still)
    else:
        # O / X buttons pulsing while viewer guesses
        for i, (sym, cc, x) in enumerate((("O", (40, 120, 255), W // 2 - 200), ("X", BAD, W // 2 + 200))):
            p = 1 + 0.06 * math.sin(t * 6 + i * 3)
            paste(cv, rbox(260, 260, (255, 255, 255, 240), 130, shadow=cc + (80,)), x, yq + 170, k, scale=p)
            paste(cv, ox_mark(sym, 180, cc), x, yq + 170, k, scale=p)
        rem = max(0, rev - t); paste(cv, text_img(f"정답은? {math.ceil(rem)}" if rem > 0.2 else "정답은?", 52, c.soft, "B"), W // 2, yq + 400, k)
    where_chip(cv, c, t, 1590, it, still)

def d_step(cv, c, t, li, still=False):
    it = c.d; n = c.n_items; cur = c.idx; k = 1 if still else ease(t / 0.4)
    # left timeline
    d = ImageDraw.Draw(cv, "RGBA"); gy = min(150, 1000 // max(1, n)); y0 = 330
    d.rounded_rectangle([104, y0, 116, y0 + gy * (n - 1)], 6, fill=(255, 255, 255, 140))
    d.rounded_rectangle([104, y0, 116, y0 + gy * (cur - 1) * (1 if still else ease(t / 0.6)) + 1], 6, fill=c.acc + (230,))
    for i in range(n):
        on = i + 1 == cur; done = i + 1 < cur; yy = y0 + i * gy
        sz = 90 if on else 60
        paste(cv, rbox(sz, sz, None if (on or done) else (255, 255, 255, 220), sz // 2, grad=(c.acc, c.acc2) if (on or done) else None), 110, yy, 1, scale=1 + (0 if still or not on else 0.06 * math.sin(t * 5)))
        paste(cv, text_img(str(i + 1), 44 if on else 32, WHITE if (on or done) else c.soft, "B"), 110, yy - 2)
    # right card
    x = 610; dy = 0 if still else (1 - k) * 60
    paste(cv, text_img(f"STEP {it.get('step', cur)}", 60, c.acc, "B"), x, 300 + dy, k)
    nb = len(it.get("bullets", [])[:2]); ntl = len(wrap(it.get("tip", ""), 38, "B", 620)[:3]) if it.get("tip") else 0
    ch = 390 + 80 * len(wrap(it.get("name", ""), 64, "B", 680)[:2]) + (100 if it.get("big") else 0) + 74 * nb + (70 + 54 * ntl if ntl else 0)
    paste(cv, rbox(780, ch, (255, 255, 255, 240), 50, shadow=c.acc + (60,)), x, 420 + ch // 2 + dy, k)
    ke = 1 if still else ease_back((t - 0.15) / 0.55)
    paste(cv, emoji(it.get("emoji", "✨"), 170), x, 560 + dy + (0 if still else 8 * math.sin(t * 2.2)), 1, scale=max(0.01, ke))
    nl = wrap(it.get("name", ""), 64, "B", 680)[:2]
    for i, ln in enumerate(nl): paste(cv, text_img(ln, 64, (40, 26, 48), "B", maxw=690), x, 730 + i * 80 + dy, k)
    yy = 730 + len(nl) * 80 + 20
    if it.get("big"):
        kb = 1 if still else ease_back((t - 0.45) / 0.5); im = text_img(it["big"], 48, WHITE, "B", maxw=640)
        paste(cv, rbox(im.width + 70, 96, None, 48, grad=(c.acc, c.acc2)), x, yy, 1 if still else ease((t - 0.45) / 0.3), scale=max(0.01, kb)); paste(cv, im, x, yy - 2, 1 if still else ease((t - 0.45) / 0.3), scale=max(0.01, kb))
        yy += 100
    for i, b in enumerate(it.get("bullets", [])[:2]):
        st = c.st[min(i, len(c.st) - 1)] + 0.25 * i; kk = 1 if still else ease((t - st) / 0.4)
        paste(cv, text_img("• " + b, 40, c.ink, "M", maxw=660), x - 320, yy + i * 74, kk, anchor="lm")
    yy += 74 * len(it.get("bullets", [])[:2]) + 30
    if it.get("tip"):
        kt = 1 if still else ease_back((t - c.st[-1] - 0.1) / 0.5); a = min(1, max(0, kt))
        tl = wrap("💡 " + it["tip"], 38, "B", 620)[:3]; th_ = 40 + 54 * len(tl)
        paste(cv, rbox(700, th_, mix(c.acc2, WHITE, 0.84) + (250,), 30, outline=c.acc2, ow=3), x, yy + th_ // 2, a, scale=max(0.01, kt))
        for i, ln in enumerate(tl): paste(cv, text_img(ln.replace("💡 ", ""), 38, (50, 34, 40), "B", maxw=640), x, yy + 20 + 27 + i * 54, a)
    where_chip(cv, c, t, 1590, it, still)

def d_mistake(cv, c, t, li, still=False):
    it = c.d; k = 1 if still else ease(t / 0.4); dy = 0 if still else (1 - k) * 60
    tag = text_img(f"실수 {c.idx}", 54, WHITE, "B")
    paste(cv, rbox(tag.width + 80, 96, BAD + (255,), 48, shadow=BAD + (90,)), W // 2, 300, k, scale=1 if still else max(0.01, ease_back(t / 0.45)), rot=-3)
    paste(cv, tag, W // 2, 298, k, scale=1 if still else max(0.01, ease_back(t / 0.45)), rot=-3)
    # wrong habit card
    paste(cv, rbox(920, 420, (255, 255, 255, 242), 48, outline=BAD, ow=5, shadow=BAD + (60,)), W // 2, 430 + 210 + dy, k)
    paste(cv, emoji(it.get("emoji", "💄"), 140), W // 2, 540 + dy, k)
    kx = 1 if still else ease_back((t - 0.4) / 0.4)
    paste(cv, emoji("🚫", 120), W // 2 + 110, 500 + dy, min(1, max(0, kx)), scale=max(0.01, kx), rot=10)
    name_lines(cv, c, it.get("name", ""), 690, k, dy, size=56, col=(90, 20, 30))
    if it.get("big"): paste(cv, text_img(it["big"], 40, BAD, "B", maxw=840), W // 2, 810 + dy, k)
    # fix appears with the 2nd line
    rev = c.st[1] if len(c.st) > 1 else c.st[0] + 1.5
    kf = 1 if still else ease_back((t - rev) / 0.5); a = min(1, max(0, kf))
    if still or t >= rev - 0.05:
        paste(cv, emoji("⬇️", 80), W // 2, 920, a)
        fix = it.get("fix", it.get("tip", ""))
        fl = wrap(fix, 50, "B", 780)[:2]; fh = 110 + 64 * len(fl)
        paste(cv, rbox(920, fh, mix(GOOD, WHITE, 0.86) + (255,), 48, outline=GOOD, ow=5, shadow=GOOD + (60,)), W // 2, 1010 + fh // 2, a, scale=max(0.01, kf))
        ok = text_img("이렇게 하세요", 40, GOOD, "B"); paste(cv, emoji("✅", 44), W // 2 - ok.width // 2 - 30, 1050, a); paste(cv, ok, W // 2 + 22, 1050, a)
        for i, ln in enumerate(fl): paste(cv, text_img(ln, 50, (20, 60, 40), "B", maxw=820), W // 2, 1110 + i * 64, a)
        yb = 1010 + fh + 30
        bullets_at(cv, c, t, yb + 20, it.get("bullets", [])[:1], still, col=GOOD)
    where_chip(cv, c, t, 1590, it, still)

def d_pick(cv, c, t, li, still=False):
    it = c.d; k = 1 if still else ease(t / 0.4)
    # question bubble "<who>라면?"
    q = text_img(it.get("who", "") + (it.get("ask", "라면?")), 70, WHITE, "B", maxw=860)
    kq = 1 if still else ease_back(t / 0.45)
    paste(cv, rbox(q.width + 100, 140, None, 70, grad=(c.acc, c.acc2), shadow=c.acc + (90,)), W // 2, 340, k, scale=max(0.01, kq))
    paste(cv, q, W // 2, 336, k, scale=max(0.01, kq))
    d = ImageDraw.Draw(cv, "RGBA"); a = 1 if still else ease((t - 0.3) / 0.4)
    d.polygon([(W // 2 - 30, 408), (W // 2 + 30, 408), (W // 2, 450)], fill=mix(c.acc, c.acc2, 0.5) + (int(255 * k),))
    # answer card
    ka = 1 if still else ease_back((t - 0.35) / 0.55); dy = 0 if still else (1 - min(1, max(0, ka))) * 80
    paste(cv, rbox(920, 470, (255, 255, 255, 245), 54, shadow=c.acc + (70,)), W // 2, 500 + 235 + dy, a)
    paste(cv, emoji(it.get("emoji", "💄"), 150), W // 2, 620 + dy + (0 if still else 8 * math.sin(t * 2.2)), a, scale=max(0.01, ka))
    if it.get("cat"):
        cat = text_img(it["cat"], 34, c.acc, "B"); paste(cv, rbox(cat.width + 50, 58, mix(c.acc, WHITE, 0.86) + (255,), 29), W // 2, 745 + dy, a); paste(cv, cat, W // 2, 745 + dy, a)
    name_lines(cv, c, it.get("name", ""), 835, a, dy, size=62)
    pill(cv, c, t, 1060, it.get("big", ""), still, start=0.7)
    yb = bullets_at(cv, c, t, 1170, it.get("bullets", []), still)
    tipbox(cv, c, t, yb + 10, it.get("tip", ""), "💡", None, still)
    where_chip(cv, c, t, 1590, it, still)

def d_table(cv, c, t, li, still=False):
    """vs summary: comparison table + verdict."""
    s = c.d; items = c.spec["items"]; k = 1 if still else ease(t / 0.4)
    head = grad_text(s.get("head", "한눈에 비교"), 92, c.acc, c.acc2, maxw=W - 100)
    paste(cv, head, W // 2, 300, k, scale=1 if still else max(0.01, ease_back(t / 0.5)))
    cols = (W // 2 - 300, W // 2 + 30, W // 2 + 330)
    for i, it in enumerate(items[:2]):
        paste(cv, emoji(it.get("emoji", "💄"), 80), cols[i + 1], 440, k)
        paste(cv, text_img(it.get("short", it.get("name", "")), 34, c.ink, "B", maxw=280), cols[i + 1], 515, k)
    rows = s.get("table", [])[:5]
    for r, row in enumerate(rows):
        kk = 1 if still else ease((t - 0.3 - r * 0.2) / 0.4); y = 620 + r * 120
        paste(cv, rbox(960, 100, (255, 255, 255, 235), 30), W // 2, y, kk)
        paste(cv, text_img(row[0], 38, c.soft, "B", maxw=260), cols[0], y, kk)
        for j in (1, 2):
            v = row[j] if j < len(row) else ""
            paste(cv, text_img(v, 38, c.acc if j == 1 else c.acc2, "B", maxw=280) if not is_emo(v) else emoji(v, 50), cols[j], y, kk)
    yv = 640 + len(rows) * 120
    for i, v in enumerate(s.get("verdict", [])[:2]):
        kk = 1 if still else ease_back((t - 1.2 - i * 0.3) / 0.5); col = c.acc if i == 0 else c.acc2
        vl = wrap(v, 42, "B", 800)[:2]; vh = 40 + 54 * len(vl)
        paste(cv, rbox(940, vh, mix(col, WHITE, 0.85) + (255,), 32, outline=col, ow=4), W // 2, yv + vh // 2, min(1, max(0, kk)), scale=max(0.01, kk))
        for j, ln in enumerate(vl): paste(cv, text_img(ln, 42, (40, 26, 48), "B", maxw=820), W // 2, yv + 20 + 27 + j * 54, min(1, max(0, kk)))
        yv += vh + 20

def d_board(cv, c, t, li, still=False):
    """generic summary for ox / steps / mistakes / pick: rows (badge, main, sub)."""
    rows = c.d.get("rows", []); f = fmt(c.spec); k = 1 if still else ease(t / 0.4)
    head = grad_text(c.d.get("head", "캡처해 두세요!"), 92, c.acc, c.acc2, maxw=W - 100)
    paste(cv, shimmer(head, ((t - 0.5) % 2.4) / 1.0) if not still else head, W // 2, 320, k, scale=1 if still else max(0.01, ease_back(t / 0.5)))
    n = len(rows); rowh = min(170, 1080 // max(1, n)); top = 450
    for i, (badge, main, sub) in enumerate(rows):
        kk = 1 if still else ease((t - 0.3 - i * 0.2) / 0.45)
        if kk <= 0.01: continue
        y = top + i * rowh + rowh // 2; x = W // 2 - (0 if still else (1 - kk) * 300)
        paste(cv, rbox(960, rowh - 24, (255, 255, 255, 245), 36, shadow=c.acc + (40,)), x, y, kk)
        if f == "pick":
            bim = text_img(badge, 36, WHITE, "B", maxw=300); paste(cv, rbox(330, 70, None, 35, grad=(c.acc, c.acc2)), x - 290, y, kk); paste(cv, bim, x - 290, y - 2, kk)
            paste(cv, text_img(main, 42, (40, 26, 48), "B", maxw=560), x - 100, y - (18 if sub else 0), kk, anchor="lm")
            if sub: paste(cv, text_img(sub, 28, (140, 128, 150), "M", maxw=560), x - 100, y + 28, kk, anchor="lm")
            continue
        if badge in ("O", "X"):
            paste(cv, ox_mark(badge, 80, (40, 120, 255) if badge == "O" else BAD), x - 400, y, kk)
        elif is_emo(badge): paste(cv, emoji(badge, 70), x - 400, y, kk)
        else:
            paste(cv, rbox(80, 80, None, 40, grad=(c.acc, c.acc2)), x - 400, y, kk); paste(cv, text_img(badge, 44, WHITE, "B"), x - 400, y - 2, kk)
        paste(cv, text_img(main, 44, (40, 26, 48), "B", maxw=740), x - 330, y - (20 if sub else 0), kk, anchor="lm")
        if sub: paste(cv, text_img(sub, 30, GOOD if f == "mistakes" else (140, 128, 150), "M", maxw=740), x - 330, y + 30, kk, anchor="lm")

DRAW = {"hook": d_hook, "item": d_item, "summary": d_summary, "cta": d_cta,
        "vs": d_vs, "ox": d_ox, "step": d_step, "mistake": d_mistake, "pick": d_pick, "table": d_table, "board": d_board}

def frame(c, t, bg, still=False):
    T = c.before + t
    cv = bg.frame(T); bg.sparkles(cv, T)
    if not still: iris(cv, c, t)
    li = li_at(c, t)
    header(cv, c, t)
    DRAW[c.kind](cv, c, t, li, still)
    s, e = c.st[li], c.en[li]
    if still or (s - 0.05 <= t <= e + 0.4): caption(cv, c, li, (t - s) if not still else 1)
    return cv

def scenes(spec):
    f = fmt(spec); out = [("hook", spec["hook"])]
    n = len(spec["items"]); kind = {"rank": "item", "vs": "vs", "ox": "ox", "steps": "step", "mistakes": "mistake", "pick": "pick"}[f]
    for i, it in enumerate(spec["items"]):
        it = dict(it)
        if f == "rank": it.setdefault("rank", n - i)
        out.append((kind, it))
    sm = dict(spec["summary"]); its = spec["items"]
    if f == "rank":
        rows = sorted([(it.get("rank", n - i), it.get("short", it.get("name", "")), it.get("maker", "")) for i, it in enumerate(its)])
        sm.setdefault("rows", rows); out.append(("summary", sm))
    elif f == "vs":
        out.append(("table", sm))
    else:
        if f == "ox": rows = [((it.get("answer", "X") or "X").upper()[0], it.get("short", it.get("q", "")), it.get("big", "")) for it in its]
        elif f == "steps": rows = [(str(it.get("step", i + 1)), it.get("short", it.get("name", "")), it.get("cat", "")) for i, it in enumerate(its)]
        elif f == "mistakes": rows = [("❌", it.get("short", it.get("name", "")), "→ " + it.get("fix_short", it.get("fix", ""))) for it in its]
        else: rows = [(it.get("who", ""), it.get("short", it.get("name", "")), it.get("cat", "")) for it in its]
        sm.setdefault("rows", rows); out.append(("board", sm))
    out.append(("cta", spec["cta"]))
    return out

def contexts(spec, timing):
    sc = scenes(spec); total = sum(timing[str(i)]["dur"] for i in range(len(sc))); res = []; before = 0; n = len(spec["items"])
    for i, (kind, data) in enumerate(sc):
        res.append(Ctx(spec, kind, data, i, timing[str(i)], before, total, n)); before += timing[str(i)]["dur"]
    return res

def thumb(spec, out):
    th = THEMES.get(spec.get("theme", "rose"), THEMES["rose"]); bg = BG(th, spec.get("seed", 1))
    cv = bg.frame(3.0); bg.sparkles(cv, 3.0)
    tb = dict(spec["hook"]); tb.update(spec.get("thumb", {}))
    c = Ctx(spec, "hook", dict(tb, lines=[{"say": "x"}]), 0, {"dur": 1, "lines": [[0, 1]]}, 0, 1, len(spec["items"]))
    d_hook(cv, c, 1, 0, still=True)
    ems = [it.get("emoji", "💄") for it in spec["items"]][:6] if fmt(spec) == "rank" else []
    for i, e in enumerate(ems):
        x = W // 2 + (i - (len(ems) - 1) / 2) * 150; paste(cv, emoji(e, 110), x, 1480)
    cv.convert("RGB").save(out, quality=90)

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8")); timing = json.load(open(sys.argv[2])); out = sys.argv[3]
    stills = "--stills" in sys.argv
    ctxs = contexts(spec, timing); bg = BG(ctxs[0].th, spec.get("seed", 1))
    thumb(spec, f"{out}/thumb.jpg")
    if stills:
        os.makedirs(f"{out}/stills", exist_ok=True)
        for c in ctxs:
            frame(c, c.dur - 0.2, bg).save(f"{out}/stills/{c.idx:02d}_{c.kind}.jpg", quality=85)
            if c.kind == "item": frame(c, c.st[0] + 0.6, bg).save(f"{out}/stills/{c.idx:02d}_{c.kind}_a.jpg", quality=85)
        print("stills ok"); sys.exit(0)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", f"{out}/video_only.mp4"], stdin=subprocess.PIPE)
    for c in ctxs:
        n = int(round(c.dur * FPS))
        for i in range(n): p.stdin.write(frame(c, i / FPS, bg).tobytes())
        print("scene", c.idx, c.kind, "done", flush=True)
    p.stdin.close()
    if p.wait(): sys.exit("ffmpeg failed")
