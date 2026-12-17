"""Vertical (1080x1920) beauty RANKING Shorts renderer — '지금 뜨는 이야기' 화장품 순위 시리즈.
usage: python3 tools/beauty/render_rank.py SPEC.json TIMING.json OUT_DIR [--stills]
Normally called by make_rank.py. Writes OUT_DIR/video_only.mp4 (silent, 30fps) or OUT_DIR/stills/*.jpg, and OUT_DIR/thumb.jpg.

Look: soft pastel gradient background with slowly drifting colour blobs, twinkling sparkles, iris transition between
scenes, gradient + shimmer rank numbers, cards that float up, confetti + crown on the No.1 reveal.

SPEC (see example_spec_rank.json):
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

DRAW = {"hook": d_hook, "item": d_item, "summary": d_summary, "cta": d_cta}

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
    out = [("hook", spec["hook"])]
    n = len(spec["items"])
    for i, it in enumerate(spec["items"]): it = dict(it); it.setdefault("rank", n - i); out.append(("item", it))
    sm = dict(spec["summary"])
    rows = sorted([(it.get("rank", n - i), it.get("short", it.get("name", "")), it.get("maker", "")) for i, it in enumerate(spec["items"])])
    sm.setdefault("rows", rows); out.append(("summary", sm))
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
    ems = [it.get("emoji", "💄") for it in spec["items"]][:6]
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
