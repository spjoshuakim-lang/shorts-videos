"""COMIC version of the beauty Shorts renderer — cute original characters talk the tips through ('지금 뜨는 이야기' 코믹 쇼츠).
usage: python3 tools/beauty/render_comic.py SPEC.json TIMING.json OUT_DIR [--stills]
Normally called by make_rank.py when spec "style" is "comic". Same scene list as render_rank.py (hook, items, summary, cta),
same formats (rank | vs | ox | steps | mistakes | pick) and item keys — see render_rank.py docstring + example_spec_comic.json.

Extra spec keys
  style     "comic"
  template  manhwa (만화 컷) | chat (단톡방) | classroom (칠판 수업) | quizshow (퀴즈쇼 무대) | diary (다이어리 꾸미기)
            -> completely different backgrounds, layouts, fonts, bubbles and transitions. Pick one not used recently.
  cast      {"host": {"char", "name", "color", "acc"}, "guest": {...}}   (chars.py: jar drop lipstick tube puff bottle soap)
            host = explains (verified facts), guest = asks / makes the mistake / reacts. acc: glasses | bow | bowtie | headband
  swap      true -> host stands on the left
  voice / rate / pitch      host voice;   voice2 / rate2 / pitch2   guest voice (make_rank.py makes both with tts_cloud.py)
  every line: {say, cap, by: "host"|"guest", face: <expr of speaker>, react: <expr of listener>, fx: "헉!"}
            cap is shown in the speaker's speech bubble. expr: normal happy shock worry think proud sparkle wink dizzy angry love
  item "reveal": index of the line that reveals the answer (default 1; ox / mistakes / pick answers appear with it)
Writes OUT_DIR/video_only.mp4 (or OUT_DIR/stills/*.jpg), OUT_DIR/thumb.jpg and OUT_DIR/sfx.json (sound-effect cues for make_rank.py).
"""
import datetime, json, math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from render_rank import scenes, THEMES, ease, ease_back, mix, emoji, fmt, ox_mark, li_at, confetti
import chars

W, H, FPS = 1080, 1920, 30
WHITE, BLACK = (255, 255, 255), (28, 20, 30)
GOOD, BAD, BLUE = (22, 170, 110), (232, 56, 72), (40, 120, 255)
FDIR = os.path.join(TOOLS, "assets", "fonts")
FILES = {"jua": "Jua-Regular.ttf", "bhs": "BlackHanSans-Regular.ttf", "dohyeon": "DoHyeon-Regular.ttf", "gaegu": "Gaegu-Bold.ttf", "yeonsung": "YeonSung-Regular.ttf"}
NOTO = {"noto": "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "notom": "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc",
        "notok": "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"}
TEMPLATES = ("manhwa", "chat", "classroom", "quizshow", "diary")

# ------------------------------------------------------------------ text with per-glyph font fallback
_fonts, _cov = {}, {}
FMUL = {"gaegu": 1.2, "yeonsung": 1.08}
def F(fid, size):
    k = (fid, size)
    if k not in _fonts:
        if fid in FILES and os.path.exists(os.path.join(FDIR, FILES[fid])): _fonts[k] = ImageFont.truetype(os.path.join(FDIR, FILES[fid]), int(size * FMUL.get(fid, 1)))
        else: _fonts[k] = ImageFont.truetype(NOTO.get(fid, NOTO["noto"]), size, index=1)
    return _fonts[k]

def covers(fid, ch):
    if fid not in FILES or not os.path.exists(os.path.join(FDIR, FILES[fid])): return True
    if fid not in _cov:
        try:
            from fontTools.ttLib import TTFont
            _cov[fid] = set(TTFont(os.path.join(FDIR, FILES[fid]), lazy=True).getBestCmap())
        except Exception:
            f = F(fid, 40); nd = f.getmask("\U0010FFFF").tobytes(); _cov[fid] = ("pil", f, nd, {})
    cv = _cov[fid]
    if isinstance(cv, set): return ord(ch) in cv
    _, f, nd, memo = cv
    if ch not in memo: memo[ch] = f.getmask(ch).tobytes() != nd or ch == " "
    return memo[ch]

TEXT_SYM = set("✓✔✕✗✘★☆♥♡→←↑↓·•※○●◎△▲▽▼□■◇◆♪♬～~")
def is_emoji(ch):
    o = ord(ch)
    if ch in TEXT_SYM: return False
    return o >= 0x1F000 or 0x2600 <= o <= 0x27BF or o in (0x2B50, 0x2B55, 0x203C, 0x2049, 0x2B06, 0x2B07, 0x2B05, 0x27A1, 0x23F0, 0x231B, 0x23F3)

def runs(txt, fid):
    out = []
    i = 0
    while i < len(txt):
        ch = txt[i]
        if is_emoji(ch):
            out.append(("emoji", ch)); i += 1
            while i < len(txt) and ord(txt[i]) in (0xFE0F, 0x200D, 0x20E3): i += 1
            continue
        if ord(ch) == 0xFE0F: i += 1; continue
        k = fid if covers(fid, ch) else "noto"
        if out and out[-1][0] == k: out[-1] = (k, out[-1][1] + ch)
        else: out.append((k, ch))
        i += 1
    return out

def tw(txt, size, fid):
    w = 0
    for k, s in runs(txt, fid):
        w += size * 1.05 * len(s) if k == "emoji" else F(k, size if k == fid else int(size * 0.9)).getlength(s)
    return w

def fitsize(txt, size, fid, maxw, minsize=22):
    while size > minsize and tw(txt, size, fid) > maxw: size -= 2
    return size

_tc = {}
def tx(txt, size, fid="jua", col=WHITE, layers=(), maxw=None, chalk=False):
    """text image; layers = [(stroke_width, colour), ...] drawn under the fill (outer first)."""
    key = (txt, size, fid, col, tuple(layers), maxw, chalk)
    if key in _tc: return _tc[key]
    if maxw: size = fitsize(txt, size, fid, maxw)
    f0 = F(fid, size); asc, desc = f0.getmetrics(); pad = (max([s for s, _ in layers]) if layers else 0) + 6
    rs = runs(txt, fid); widths = []
    for k, s in rs: widths.append(size * 1.05 * len(s) if k == "emoji" else F(k, size if k == fid else int(size * 0.9)).getlength(s))
    im = Image.new("RGBA", (int(sum(widths) + 2 * pad + 4), int(asc + desc + 2 * pad)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    base = pad + asc
    for layer in list(layers) + [(0, col)]:
        x = pad
        for (k, s), wdt in zip(rs, widths):
            if k != "emoji":
                d.text((x, base), s, font=F(k, size if k == fid else int(size * 0.9)), fill=layer[1] + ((255,) if len(layer[1]) == 3 else ()),
                       anchor="ls", stroke_width=layer[0], stroke_fill=layer[1])
            x += wdt
    x = pad
    for (k, s), wdt in zip(rs, widths):
        if k == "emoji":
            e = emoji(s, int(size * 0.92)); im.alpha_composite(e, (int(x + (wdt - e.width) / 2), max(0, int(base - size * 0.78))))
        x += wdt
    if chalk: im = chalkify(im)
    if len(_tc) > 4000: _tc.clear()
    _tc[key] = im
    return im

def gtx(txt, size, fid, c1, c2, layers=((12, WHITE),), maxw=None, shadow=None, glow=None):
    """gradient-filled display text with outline layers, optional soft shadow colour or neon glow colour"""
    key = ("g", txt, size, fid, c1, c2, tuple(layers), maxw, shadow, glow)
    if key in _tc: return _tc[key]
    if maxw: size = fitsize(txt, size, fid, maxw)
    base = tx(txt, size, fid, WHITE, layers)
    fill = tx(txt, size, fid, WHITE)                       # fill only (same anchor / pad differs -> recentre)
    m = Image.new("L", base.size, 0); off = ((base.width - fill.width) // 2, (base.height - fill.height) // 2)
    m.paste(fill.getchannel("A"), off)
    g = Image.new("RGB", (1, base.height))
    for y in range(base.height): g.putpixel((0, y), mix(c1, c2, y / max(1, base.height - 1)))
    g = g.resize(base.size).convert("RGBA"); g.putalpha(m)
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    if layers:
        outl = tx(txt, size, fid, layers[-1][1], layers); lay.alpha_composite(outl)
    lay.alpha_composite(g)
    pad = 40; out = Image.new("RGBA", (base.width + 2 * pad, base.height + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", lay.size, shadow[:3] + (0,)); sh.putalpha(lay.getchannel("A").point(lambda v: v * shadow[3] // 255 if len(shadow) > 3 else v // 3))
        out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), (pad, pad + 12))
    if glow:
        gl = Image.new("RGBA", lay.size, glow + (0,)); gl.putalpha(lay.getchannel("A"))
        big = Image.new("RGBA", out.size, (0, 0, 0, 0)); big.alpha_composite(gl, (pad, pad)); big = big.filter(ImageFilter.GaussianBlur(16))
        out.alpha_composite(big); out.alpha_composite(big)
    out.alpha_composite(lay, (pad, pad))
    out.info["vh"] = int(base.height * 0.86)
    _tc[key] = out
    return out

def wrap(txt, size, fid, maxw):
    out = []
    for para in str(txt).split("\n"):
        cur = ""
        for word in para.split(" "):
            t = (cur + " " + word).strip()
            if tw(t, size, fid) <= maxw or not cur: cur = t
            else: out.append(cur); cur = word
        if cur: out.append(cur)
    return out

_noise = None
def chalkify(im):
    global _noise
    if _noise is None:
        rnd = random.Random(5); n = Image.effect_noise((512, 512), 90).point(lambda v: 255 if v > 150 else (150 + v // 2 if v > 60 else 110))
        _noise = n.filter(ImageFilter.GaussianBlur(0.6))
    a = im.getchannel("A"); nz = Image.new("L", im.size)
    for y in range(0, im.height, 512):
        for x in range(0, im.width, 512): nz.paste(_noise, (x, y))
    im = im.copy(); im.putalpha(ImageChops.multiply(a, nz)); return im

# ------------------------------------------------------------------ drawing helpers
_bc = {}
def C(key, fn):
    if key not in _bc:
        if len(_bc) > 3000: _bc.clear()
        _bc[key] = fn()
    return _bc[key]

def paste(cv, im, x, y, alpha=1.0, anchor="mm", scale=1.0, rot=0.0, sx=None, sy=None):
    if alpha <= 0.01 or scale <= 0.01: return
    if sx or sy or abs(scale - 1) > 0.01:
        fx, fy = (sx or 1) * scale, (sy or 1) * scale
        im = im.resize((max(1, int(im.width * fx)), max(1, int(im.height * fy))), Image.BILINEAR)
    if abs(rot) > 0.3: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if anchor == "mm": x -= im.width / 2; y -= im.height / 2
    elif anchor == "mt": x -= im.width / 2
    elif anchor == "mb": x -= im.width / 2; y -= im.height
    elif anchor == "lm": y -= im.height / 2
    elif anchor == "rm": x -= im.width; y -= im.height / 2
    if alpha < 0.99:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    cv.alpha_composite(im, (int(x), int(y))) if (0 <= int(x) and 0 <= int(y) and int(x) + im.width <= cv.width and int(y) + im.height <= cv.height) else _clip_paste(cv, im, int(x), int(y))

def _clip_paste(cv, im, x, y):
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(cv.width, x + im.width), min(cv.height, y + im.height)
    if x1 <= x0 or y1 <= y0: return
    cv.alpha_composite(im.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))

def vh(im): return im.info.get("vh", im.height)

def box(w, h, fill, r=30, ol=None, ow=0, shadow=None, hard=None, grad=None, dash=None):
    """rounded box image. shadow=(r,g,b,a) soft; hard=(dx,dy,(r,g,b)) comic offset shadow; grad=(c1,c2) horizontal"""
    def mk():
        pad = 44 if (shadow or hard) else 4
        im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if shadow:
            g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle([pad, pad + 14, pad + w, pad + h + 14], r, fill=shadow)
            im.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
        if hard:
            dx, dy, col = hard; d.rounded_rectangle([pad + dx, pad + dy, pad + w + dx, pad + h + dy], r, fill=col + (255,))
        if grad:
            m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
            gi = Image.new("RGB", (w, 1))
            for x in range(w): gi.putpixel((x, 0), mix(grad[0], grad[1], x / max(1, w - 1)))
            gi = gi.resize((w, h)).convert("RGBA"); gi.putalpha(m); im.alpha_composite(gi, (pad, pad))
            if ol and ow: d.rounded_rectangle([pad, pad, pad + w - 1, pad + h - 1], r, outline=ol, width=ow)
        else:
            d.rounded_rectangle([pad, pad, pad + w - 1, pad + h - 1], r, fill=fill, outline=None if dash else ol, width=0 if dash else ow)
        if dash and ol:
            per = 2 * (w + h); n = int(per / dash); pts = []
            for i in range(n):
                if i % 2: continue
                for j in (i, i + 1):
                    s_ = j * dash
                    if s_ < w: pts.append((pad + s_, pad))
                    elif s_ < w + h: pts.append((pad + w, pad + s_ - w))
                    elif s_ < 2 * w + h: pts.append((pad + w - (s_ - w - h), pad + h))
                    else: pts.append((pad, pad + h - (s_ - 2 * w - h)))
                if len(pts) >= 2: d.line(pts[-2:], fill=ol, width=ow)
        im.info["vh"] = h + (hard[1] if hard else 0)
        return im
    return C(("box", w, h, fill, r, ol, ow, shadow, hard, grad, dash), mk)

def burst(r, col, ol=BLACK, ow=6, n=14, seed=1):
    def mk():
        rnd = random.Random(seed); s = int(r * 2.4); im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s / 2
        pts = []
        for i in range(n * 2):
            a = math.pi * i / n; rr = r * (1.0 if i % 2 == 0 else 0.62) * rnd.uniform(0.9, 1.08)
            pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
        if ol: d.polygon(pts, fill=ol); pts2 = [(c + (x - c) * (1 - ow / r), c + (y - c) * (1 - ow / r)) for x, y in pts]; d.polygon(pts2, fill=col)
        else: d.polygon(pts, fill=col)
        return im
    return C(("burst", r, col, ol, ow, n, seed), mk)

def star_pts(x, y, r):
    return [(x + (r if i % 2 == 0 else r * 0.42) * math.cos(-math.pi / 2 + i * math.pi / 5), y + (r if i % 2 == 0 else r * 0.42) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]

def wobble_line(d, pts, col, w, seed=0, amp=2.5):
    rnd = random.Random(seed); out = []
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 14))
        for k in range(n): t = k / n; out.append((x0 + (x1 - x0) * t + rnd.uniform(-amp, amp), y0 + (y1 - y0) * t + rnd.uniform(-amp, amp)))
    out.append(pts[-1]); d.line(out, fill=col, width=w, joint="curve")

def kst_date():
    n = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9); return f"{n.month}월 {n.day}일"

# ------------------------------------------------------------------ templates
class Tpl:
    name = "base"; style = "soft"
    card = (50, 180, 1030, 1075)
    stage = {"left": (250, 1650, 340), "right": (830, 1650, 340)}
    bubble_y = 1275            # bubble bottom
    fT, fB, fD = "jua", "jua", "jua"
    char_ol = None; sticker = 0
    def __init__(s, spec, th):
        s.spec, s.th = spec, th; s.acc, s.acc2 = th["acc"], th["acc2"]; s.ink = (40, 26, 48); s.soft = (120, 100, 124)
        s.cardfill = (255, 255, 255); s.seed = spec.get("seed", 1); s._base = None; s.bink = None
    # ---- background
    def make_base(s):
        im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
        for y in range(H): d.line([(0, y), (W, y)], fill=mix(s.th["top"], s.th["bot"], y / H))
        return im.convert("RGBA")
    def bg(s, T, c):
        if s._base is None: s._base = s.make_base()
        return s._base.copy()
    def header(s, cv, c, t, dark=False):
        brand = s.spec.get("brand", "지금 뜨는 이야기")
        im = tx(brand, 34, "jua", WHITE if dark else s.ink)
        paste(cv, box(im.width + 56, 62, (0, 0, 0, 110) if dark else (255, 255, 255, 190), 31), W // 2, 118)
        paste(cv, im, W // 2, 116)
        p = (c.before + t) / c.total; d = ImageDraw.Draw(cv, "RGBA")
        d.rounded_rectangle([70, 52, W - 70, 62], 5, fill=(255, 255, 255, 60 if dark else 150))
        x2 = 70 + int((W - 140) * p)
        if x2 > 80: paste(cv, box(x2 - 70, 10, None, 5, grad=(s.acc, s.acc2)), 70 - 4, 52 - 4, anchor="lt")
    def panel(s, cv, c, t): pass
    def front(s, cv, c, t): pass
    def floor_shadow(s, cv, x, y, w):
        if not hasattr(s, "_fsh"): s._fsh = {}
        k = int(w)
        if k not in s._fsh:
            im = Image.new("RGBA", (k + 60, 70), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse([30, 20, k + 30, 50], fill=(40, 20, 40, 70))
            s._fsh[k] = im.filter(ImageFilter.GaussianBlur(7))
        paste(cv, s._fsh[k], x, y, anchor="mm")
    def enter(s, c, t):
        """content entrance: returns (dx, dy, alpha, scale)"""
        k = ease(t / 0.4); return (0, (1 - k) * 50, k, 1.0)
    def overlay(s, cv, c, t): pass
    # ---- speech bubble
    def bubble(s, cv, c, role, x_char, text, k, name=None):
        size = 50; lines = wrap(text, size, s.fB, 560)[:2]
        ims = [tx(ln, size, s.fB, s.bink or s.ink, maxw=600) for ln in lines]
        bw = max(i.width for i in ims) + 76; bh = 44 + 64 * len(ims)
        bx = min(max(x_char + (150 if x_char < W / 2 else -150), bw / 2 + 36), W - bw / 2 - 36)
        by = s.bubble_y - bh / 2
        tail = (x_char + (40 if x_char < W / 2 else -40), s.bubble_y + 46)
        s.draw_bubble(cv, bx, by, bw, bh, tail, ims, k, name)
    def draw_bubble(s, cv, bx, by, bw, bh, tail, ims, k, name):
        sc = 0.6 + 0.4 * ease_back(k) if k < 1 else 1
        L0, T0 = int(min(bx - bw / 2, tail[0]) - 30), int(by - bh / 2 - 50); L1, T1 = int(max(bx + bw / 2, tail[0]) + 30), int(max(by + bh / 2, tail[1]) + 20)
        lay = Image.new("RGBA", (L1 - L0, T1 - T0), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        bx -= L0; by -= T0; tail = (tail[0] - L0, tail[1] - T0)
        ol, ow, fill = s.bubble_ol(); x0, y0, x1, y1 = bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2
        tb = (min(max(tail[0], x0 + 60), x1 - 60), y1 - 4)
        poly = [(tb[0] - 26, tb[1]), (tb[0] + 26, tb[1]), tail]
        if ol: d.rounded_rectangle([x0 - ow, y0 - ow, x1 + ow, y1 + ow], 44 + ow, fill=ol); d.polygon([(px + (0 if i == 2 else (-ow if i == 0 else ow)), py + (ow if i == 2 else 0)) for i, (px, py) in enumerate(poly)], fill=ol)
        d.rounded_rectangle([x0, y0, x1, y1], 44, fill=fill); d.polygon(poly, fill=fill)
        for i, im in enumerate(ims): lay.alpha_composite(im, (int(bx - im.width / 2), int(y0 + 22 + i * 64 + (64 - im.height) / 2 - 2)))
        if name:
            nm = tx(name, 30, "jua", WHITE); nb = box(nm.width + 34, 46, s.acc + (255,), 23)
            lay.alpha_composite(nb, (int(x0 + 20 - 4), int(y0 - 30 - 4))); lay.alpha_composite(nm, (int(x0 + 37), int(y0 - 30 + (46 - nm.height) / 2)))
        if sc < 0.999:
            cx_, cy_ = tail; lay = lay.transform(lay.size, Image.AFFINE, (1 / sc, 0, cx_ - cx_ / sc, 0, 1 / sc, cy_ - cy_ / sc), Image.BILINEAR)
        if k < 1:
            a = lay.getchannel("A").point(lambda v: int(v * min(1, k * 1.6))); lay.putalpha(a)
        _clip_paste(cv, lay, L0, T0)
    def bubble_ol(s): return (s.ink, 5, (255, 255, 255, 255))

class Manhwa(Tpl):
    name = "manhwa"; style = "comic"; fT, fB, fD = "jua", "jua", "bhs"
    card = (64, 196, 1016, 1052)
    stage = {"left": (250, 1640, 330), "right": (830, 1640, 330)}
    bubble_y = 1268
    def __init__(s, spec, th):
        super().__init__(spec, th); s.ink = BLACK; s.soft = (90, 80, 90); s.char_ol = (30, 22, 32)
    def make_base(s):
        im = Image.new("RGBA", (W, H), (255, 250, 240, 255)); d = ImageDraw.Draw(im, "RGBA")
        tone = mix(s.acc, WHITE, 0.55)
        for y in range(0, H, 22):                                             # halftone fading towards the centre
            for x in range(0, W, 22):
                ox = 11 if (y // 22) % 2 else 0; dd = math.hypot((x + ox - W / 2) / W, (y - H / 2) / H)
                r = max(0, (dd - 0.28) * 16)
                if r > 0.6: d.ellipse([x + ox - r, y - r, x + ox + r, y + r], fill=tone + (255,))
        # panel 1 (card) and panel 2 (stage)
        x0, y0, x1, y1 = s.card
        d.rectangle([x0 - 14 + 10, y0 - 14 + 10, x1 + 14 + 10, y1 + 14 + 10], fill=(30, 22, 32, 255))
        d.rectangle([x0 - 14, y0 - 14, x1 + 14, y1 + 14], fill=(30, 22, 32, 255)); d.rectangle([x0 - 5, y0 - 5, x1 + 5, y1 + 5], fill=(255, 255, 255, 255))
        sy0, sy1 = 1084, 1690
        d.rectangle([x0 - 14 + 10, sy0 + 10, x1 + 14 + 10, sy1 + 10], fill=(30, 22, 32, 255))
        d.rectangle([x0 - 14, sy0, x1 + 14, sy1], fill=(30, 22, 32, 255)); d.rectangle([x0 - 5, sy0 + 9, x1 + 5, sy1 - 9], fill=mix(s.acc2, WHITE, 0.86) + (255,))
        t2 = mix(s.acc2, WHITE, 0.62)
        for y in range(sy0 + 20, sy1 - 10, 18):
            for x in range(x0 + 4, x1, 18):
                ox = 9 if ((y - sy0) // 18) % 2 else 0; k = (y - sy0) / (sy1 - sy0); r = 1.2 + 4.2 * k
                d.ellipse([x + ox - r, y - r, x + ox + r, y + r], fill=t2 + (255,))
        d.rectangle([x0 - 5, 1600, x1 + 5, sy1 - 9], fill=mix(s.acc2, WHITE, 0.5) + (255,))                    # floor strip
        d.line([x0 - 5, 1600, x1 + 5, 1600], fill=(30, 22, 32, 255), width=5)
        s.stage_box = (x0 - 5, sy0 + 9, x1 + 5, sy1 - 9)
        return im
    def bg(s, T, c):
        cv = super().bg(T, c)
        # speed lines in the stage panel around reveal / hook
        rv = c.rev if c.kind not in ("hook",) else 0.15
        dt = c.t - rv
        if 0 <= dt < 1.1:
            d = ImageDraw.Draw(cv, "RGBA"); x0, y0, x1, y1 = s.stage_box; cx, cy = W / 2, (y0 + y1) / 2
            rnd = random.Random(int(c.t * 10)); a = int(150 * (1 - dt / 1.1))
            for i in range(46):
                ang = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(260, 330); r1 = 900
                p0 = (cx + r0 * math.cos(ang), cy + r0 * math.sin(ang) * 0.6); p1 = (cx + r1 * math.cos(ang), cy + r1 * math.sin(ang) * 0.6)
                d.line([p0, p1], fill=(30, 22, 32, a), width=rnd.choice((2, 3, 4)))
            cv.paste(s._base.crop((0, 0, W, y0)), (0, 0))
            cv.paste(s._base.crop((0, y1, W, H)), (0, y1)); cv.paste(s._base.crop((0, y0, x0, y1)), (0, y0)); cv.paste(s._base.crop((x1, y0, W, y1)), (x1, y0))
        return cv
    def header(s, cv, c, t):
        brand = s.spec.get("brand", "지금 뜨는 이야기"); im = tx(brand, 34, "jua", BLACK)
        paste(cv, box(im.width + 56, 62, (255, 255, 255, 255), 31, ol=BLACK, ow=4), W // 2, 112); paste(cv, im, W // 2, 110)
        p = (c.before + t) / c.total; d = ImageDraw.Draw(cv, "RGBA")
        d.rounded_rectangle([70, 44, W - 70, 60], 8, fill=WHITE + (255,), outline=BLACK, width=3)
        x2 = 72 + int((W - 144) * p)
        if x2 > 84: d.rounded_rectangle([72, 46, x2, 58], 6, fill=s.acc + (255,))
    def enter(s, c, t):
        k = ease(t / 0.3); return (0, 0, k, 1.06 - 0.06 * ease_back(t / 0.35) if t < 0.35 else 1.0)
    def overlay(s, cv, c, t):
        if t < 0.18:
            d = ImageDraw.Draw(cv, "RGBA"); x0, y0, x1, y1 = s.card; d.rectangle([x0 - 5, y0 - 5, x1 + 5, y1 + 5], fill=(255, 255, 255, int(255 * (1 - t / 0.18))))
    def bubble_ol(s): return (BLACK, 5, (255, 255, 255, 255))

class Classroom(Tpl):
    name = "classroom"; style = "chalk"; fT, fB, fD = "jua", "jua", "jua"
    card = (80, 214, 1000, 1070)
    stage = {"left": (240, 1630, 310), "right": (840, 1700, 380)}
    bubble_y = 1290
    def __init__(s, spec, th):
        super().__init__(spec, th); s.ink = (246, 246, 236); s.soft = (200, 214, 200); s.bink = (40, 26, 48)
        sw = bool(spec.get("swap"))     # the student (guest) sits behind the desk
        g, h_ = ("right", "left") if sw else ("left", "right")
        s.stage = {g: ((840 if sw else 240), 1630, 310), h_: ((240 if sw else 840), 1700, 380)}
        s.chalk = [(255, 236, 140), (255, 176, 196), (170, 220, 255), (190, 245, 190)]
        s.board = (36, 74, 58)
    def make_base(s):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im, "RGBA")
        for y in range(H): d.line([(0, y), (W, y)], fill=mix((252, 240, 222), (240, 222, 196), y / H) + (255,))
        # floor
        for y in range(1560, H): d.line([(0, y), (W, y)], fill=mix((214, 168, 120), (168, 122, 82), (y - 1560) / (H - 1560)) + (255,))
        for x in range(-200, W + 200, 150): d.line([(x, 1560), (x - 140, H)], fill=(150, 108, 72, 120), width=3)
        d.rectangle([0, 1552, W, 1562], fill=(140, 96, 60, 255))
        # board with wooden frame
        bx0, by0, bx1, by1 = 40, 168, 1040, 1112
        d.rounded_rectangle([bx0 - 22, by0 - 22, bx1 + 22, by1 + 22], 18, fill=(150, 100, 60, 255))
        d.rounded_rectangle([bx0 - 22, by0 - 22, bx1 + 22, by1 + 22], 18, outline=(110, 70, 40, 255), width=4)
        bd = Image.new("RGBA", (bx1 - bx0, by1 - by0), s.board + (255,)); sm = Image.new("RGBA", bd.size, (0, 0, 0, 0)); bdd = ImageDraw.Draw(sm); rnd = random.Random(s.seed)
        for i in range(26):                                                    # eraser smudges
            x, y = rnd.uniform(0, bx1 - bx0), rnd.uniform(0, by1 - by0); r = rnd.uniform(60, 180)
            bdd.ellipse([x - r, y - r * 0.5, x + r, y + r * 0.5], fill=(255, 255, 255, rnd.randint(6, 14)))
        bd.alpha_composite(sm.filter(ImageFilter.GaussianBlur(18))); im.alpha_composite(bd, (bx0, by0))
        d.rectangle([bx0 - 30, by1 + 16, bx1 + 30, by1 + 40], fill=(126, 84, 50, 255))   # chalk tray
        for i, col in enumerate([(250, 250, 240), (255, 236, 140), (255, 176, 196)]):
            d.rounded_rectangle([760 + i * 62, by1 + 4, 808 + i * 62, by1 + 18], 6, fill=col + (255,))
        d.rounded_rectangle([150, by1 - 2, 270, by1 + 18], 6, fill=(70, 70, 90, 255)); d.rectangle([150, by1 - 2, 270, by1 + 4], fill=(220, 200, 170, 255))
        dt = tx(kst_date() + " · 오늘의 꿀팁", 34, "jua", (230, 236, 226), chalk=True); im.alpha_composite(dt, (bx1 - dt.width - 26, by0 + 12))
        return im
    def header(s, cv, c, t):
        p = (c.before + t) / c.total; d = ImageDraw.Draw(cv, "RGBA")
        d.rounded_rectangle([70, 40, W - 70, 52], 6, fill=(150, 100, 60, 200)); x2 = 70 + int((W - 140) * p)
        if x2 > 80: d.rounded_rectangle([70, 40, x2, 52], 6, fill=s.acc + (255,))
        brand = s.spec.get("brand", "지금 뜨는 이야기"); im = tx(brand, 30, "jua", (240, 236, 226), chalk=True)
        cv.alpha_composite(im, (60, 182))
    def front(s, cv, c, t):
        # student's desk in front of the left character
        x = s.stage[c.side_role_inv["guest"]][0]
        dk = C(("desk",), lambda: s._desk())
        paste(cv, dk, x, 1560, anchor="mt")
        # teacher's pointer (from the right character's hand toward the board)
    def _desk(s):
        im = Image.new("RGBA", (420, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, 420, 44], 12, fill=(196, 140, 88), outline=(120, 80, 46), width=5)
        d.rectangle([40, 40, 380, 230], fill=(176, 122, 74)); d.rectangle([40, 40, 380, 230], outline=(120, 80, 46), width=5)
        d.line([40, 120, 380, 120], fill=(120, 80, 46), width=4)
        return im
    def enter(s, c, t):
        k = ease((t - 0.12) / 0.35); return (0, 0, k, 1.0)
    def overlay(s, cv, c, t):
        if t < 0.5:                                                           # eraser wipe (chalk dust band)
            k = t / 0.5; x = -200 + (W + 400) * k; d = ImageDraw.Draw(cv, "RGBA")
            d.rectangle([40, 168, max(40, min(1040, x - 120)), 1112], fill=s.board + (int(160 * (1 - k)),))
            band = C(("dust",), lambda: Image.new("RGBA", (160, 944), (235, 240, 230, 70)).filter(ImageFilter.GaussianBlur(20)))
            paste(cv, band, x, 168, anchor="mt", alpha=1 - k)
    def pos(s, side): return s.stage[side]
    def bubble_ol(s): return (s.acc, 5, (255, 255, 255, 255))

class Quizshow(Tpl):
    name = "quizshow"; style = "neon"; fT, fB, fD = "dohyeon", "jua", "bhs"
    card = (76, 206, 1004, 1046)
    stage = {"left": (250, 1668, 370), "right": (830, 1668, 370)}
    bubble_y = 1250
    def __init__(s, spec, th):
        super().__init__(spec, th); s.ink = WHITE; s.soft = (200, 196, 230); s.bink = (40, 26, 48)
        s.acc = mix(th["acc"], WHITE, 0.15); s.acc2 = mix(th["acc2"], WHITE, 0.1)
    def make_base(s):
        im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im, "RGBA")
        for y in range(H): d.line([(0, y), (W, y)], fill=mix((40, 16, 70), (12, 8, 30), y / H) + (255,))
        # stage floor
        for y in range(1500, H): d.line([(0, y), (W, y)], fill=mix((70, 30, 110), (24, 10, 50), (y - 1500) / (H - 1500)) + (255,))
        d.ellipse([-200, 1460, W + 200, 1640], fill=(110, 60, 170, 120))
        # curtains
        for side in (0, 1):
            for i in range(6):
                x = (i * 26) if side == 0 else (W - 26 - i * 26); col = mix((170, 30, 70), (90, 10, 40), (i % 2) * 0.5)
                d.rectangle([x, 0, x + 26, 1500], fill=col + (255,))
        # screen frame
        x0, y0, x1, y1 = s.card
        d.rounded_rectangle([x0 - 30, y0 - 30, x1 + 30, y1 + 30], 40, fill=(60, 30, 90, 255), outline=(255, 210, 120, 255), width=6)
        sc = Image.new("RGBA", (x1 - x0, y1 - y0)); sd = ImageDraw.Draw(sc)
        for y in range(y1 - y0): sd.line([(0, y), (x1 - x0, y)], fill=mix((26, 20, 70), (60, 20, 90), y / (y1 - y0)) + (255,))
        for gx in range(0, x1 - x0, 60): sd.line([(gx, 0), (gx, y1 - y0)], fill=(255, 255, 255, 14), width=1)
        for gy in range(0, y1 - y0, 60): sd.line([(0, gy), (x1 - x0, gy)], fill=(255, 255, 255, 14), width=1)
        m = Image.new("L", sc.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, sc.width - 1, sc.height - 1], 26, fill=255)
        im.paste(sc, (x0, y0), m)
        s.bulbs = []
        per = 2 * ((x1 - x0) + (y1 - y0) + 120); n = 46
        for i in range(n):
            p = per * i / n; L1 = (x1 - x0) + 60; L2 = (y1 - y0) + 60
            if p < L1: pt = (x0 - 30 + p, y0 - 30)
            elif p < L1 + L2: pt = (x1 + 30, y0 - 30 + p - L1)
            elif p < 2 * L1 + L2: pt = (x1 + 30 - (p - L1 - L2), y1 + 30)
            else: pt = (x0 - 30, y1 + 30 - (p - 2 * L1 - L2))
            s.bulbs.append(pt)
        return im
    def bg(s, T, c):
        cv = super().bg(T, c); d = ImageDraw.Draw(cv, "RGBA")
        for i, pt in enumerate(s.bulbs):
            on = (i + int(T * 6)) % 3 == 0; col = (255, 236, 150, 255) if on else (150, 110, 70, 255)
            d.ellipse([pt[0] - 9, pt[1] - 9, pt[0] + 9, pt[1] + 9], fill=col)
        # spotlights
        lay = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for j, (sx, ph) in enumerate(((0.18, 0), (0.82, 2.1))):
            ang = 0.25 * math.sin(T * 0.7 + ph); tx_ = W / 4 * (sx + ang * (1 if j else -1)); ld.polygon([(W / 4 * sx, 0), (tx_ - 60, H / 4 * 0.85), (tx_ + 60, H / 4 * 0.85)], fill=(255, 240, 200, 26))
        cv.alpha_composite(lay.resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(10)))
        return cv
    def header(s, cv, c, t): Tpl.header(s, cv, c, t, dark=True)
    def front(s, cv, c, t):
        for side, (x, fy, h) in s.stage.items():
            role = c.side_role[side]; pod = C(("pod", role, side), lambda r=role: s._podium(r))
            paste(cv, pod, x, 1612, anchor="mt")
            if role == "guest":
                on = c.speaking == "guest" and int(t * 8) % 2 == 0
                d = ImageDraw.Draw(cv, "RGBA"); d.ellipse([x + 120, 1590, x + 168, 1620], fill=(255, 80, 90, 255) if on else (150, 60, 80, 255), outline=(255, 220, 140, 255), width=3)
    def _podium(s, role):
        im = Image.new("RGBA", (400, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        col = s.acc if role == "host" else s.acc2
        d.polygon([(10, 0), (390, 0), (360, 320), (40, 320)], fill=mix(col, (30, 10, 50), 0.35), outline=(255, 220, 140), width=6)
        d.rectangle([10, 0, 390, 30], fill=mix(col, WHITE, 0.2)); d.rectangle([10, 0, 390, 30], outline=(255, 220, 140), width=5)
        nm = s.spec["_cast"][role]["name"]; t_ = tx(nm, 44, "dohyeon", WHITE, ((6, (40, 10, 60)),), maxw=300)
        im.alpha_composite(t_, (200 - t_.width // 2, 92 - t_.height // 2))
        return im
    def enter(s, c, t):
        k = ease(t / 0.3); fl = 1 if t > 0.3 else (0.4 + 0.6 * (int(t * 30) % 2)); return (0, 0, k * fl, 1.0)
    def overlay(s, cv, c, t):
        if c.kind not in ("hook",) and 0 <= t - c.rev < 0.25 and c.rev > 0.2:
            a = int(110 * (1 - (t - c.rev) / 0.25)); ImageDraw.Draw(cv, "RGBA").rectangle([0, 0, W, H], fill=(255, 255, 255, a))
    def bubble_ol(s): return (s.acc2, 6, (255, 255, 255, 255))

class Diary(Tpl):
    name = "diary"; style = "note"; fT, fB, fD = "jua", "gaegu", "jua"
    card = (84, 214, 996, 1056)
    stage = {"left": (250, 1650, 330), "right": (830, 1650, 330)}
    bubble_y = 1280; sticker = 9
    def __init__(s, spec, th):
        super().__init__(spec, th); s.ink = (74, 52, 56); s.soft = (140, 116, 116)
        s.paper = mix(th["acc"], WHITE, 0.9)
    def make_base(s):
        im = Image.new("RGBA", (W, H), (255, 252, 244, 255)); d = ImageDraw.Draw(im, "RGBA")
        for y in range(0, H, 46): d.line([(0, y), (W, y)], fill=(176, 206, 236, 110), width=2)
        for x in range(0, W, 46): d.line([(x, 0), (x, H)], fill=(176, 206, 236, 60), width=1)
        for i in range(9):                                                     # binder rings
            x = 90 + i * 113; d.ellipse([x - 16, 14, x + 16, 46], fill=(220, 214, 210, 255)); d.rounded_rectangle([x - 6, -10, x + 6, 32], 6, fill=(170, 170, 180, 255))
        rnd = random.Random(s.seed); cols = [s.acc, s.acc2, (120, 190, 255), (255, 200, 80)]
        for i in range(16):                                                    # doodles
            x, y = rnd.choice([rnd.uniform(20, 70), rnd.uniform(1010, 1060)]), rnd.uniform(240, 1600)
            if i % 4 == 0: x, y = rnd.uniform(80, 1000), rnd.uniform(1090, 1150)
            col = rnd.choice(cols) + (200,); k = i % 3
            if k == 0: d.polygon(star_pts(x, y, rnd.uniform(14, 22)), outline=col, width=4)
            elif k == 1:
                r = rnd.uniform(10, 16); d.ellipse([x - r, y - r, x, y], outline=col, width=4); d.ellipse([x, y - r, x + r, y], outline=col, width=4)
            else: wobble_line(d, [(x - 20, y), (x - 7, y - 12), (x + 7, y + 12), (x + 20, y)], col, 4, seed=i)
        # the note paper (card) with tape
        x0, y0, x1, y1 = s.card
        note = Image.new("RGBA", (x1 - x0 + 80, y1 - y0 + 80), (0, 0, 0, 0)); nd = ImageDraw.Draw(note)
        nd.rectangle([40, 52, x1 - x0 + 40, y1 - y0 + 52], fill=(120, 90, 90, 50)); note = note.filter(ImageFilter.GaussianBlur(10)); nd = ImageDraw.Draw(note)
        nd.rectangle([40, 40, x1 - x0 + 40, y1 - y0 + 40], fill=s.paper + (255,))
        for yy in range(130, y1 - y0, 56): nd.line([(70, yy), (x1 - x0 + 10, yy)], fill=mix(s.acc, WHITE, 0.72) + (255,), width=2)
        note = note.rotate(-1.2, Image.BICUBIC, expand=False); im.alpha_composite(note, (x0 - 40, y0 - 40))
        for (tx_, ty_, rot) in ((x0 + 110, y0 - 6, 8), (x1 - 110, y0 - 6, -10)):
            tape = Image.new("RGBA", (190, 54), mix(s.acc2, WHITE, 0.45) + (190,)); td = ImageDraw.Draw(tape)
            for k in range(0, 190, 22): td.line([(k, 0), (k + 12, 54)], fill=(255, 255, 255, 90), width=8)
            tape = tape.rotate(rot, Image.BICUBIC, expand=True); im.alpha_composite(tape, (int(tx_ - tape.width / 2), int(ty_ - tape.height / 2)))
        return im
    def header(s, cv, c, t):
        p = (c.before + t) / c.total; d = ImageDraw.Draw(cv, "RGBA")
        d.rounded_rectangle([70, 70, W - 70, 84], 7, fill=(220, 210, 210, 160)); x2 = 70 + int((W - 140) * p)
        if x2 > 80: d.rounded_rectangle([70, 70, x2, 84], 7, fill=s.acc + (255,))
        brand = s.spec.get("brand", "지금 뜨는 이야기"); im = tx(brand, 36, "gaegu", s.ink)
        paste(cv, im, W // 2, 128)
    def enter(s, c, t):
        k = ease_back(t / 0.45); return (0, 0, min(1, t / 0.25), max(0.01, 0.9 + 0.1 * k) if t < 0.45 else 1.0)
    def draw_bubble(s, cv, bx, by, bw, bh, tail, ims, k, name):
        Tpl.draw_bubble(s, cv, bx, by, bw, bh, tail, ims, k, name)
    def bubble_ol(s): return (s.acc, 5, (255, 255, 255, 255))

class Chat(Tpl):
    name = "chat"; style = "soft"; fT, fB, fD = "jua", "notom", "jua"
    card = (130, 200, 990, 1500)
    def __init__(s, spec, th):
        super().__init__(spec, th); s.ink = (40, 30, 44); s.soft = (130, 120, 136)
    def make_base(s):
        im = super().make_base(); d = ImageDraw.Draw(im, "RGBA"); rnd = random.Random(s.seed)
        for i in range(70):
            x, y, r = rnd.uniform(0, W), rnd.uniform(200, 1700), rnd.uniform(3, 7); d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 90))
        # top bar
        d.rectangle([0, 0, W, 196], fill=(255, 255, 255, 236)); d.line([(0, 196), (W, 196)], fill=(0, 0, 0, 30), width=2)
        d.line([(58, 112), (80, 90)], fill=s.ink + (255,), width=6); d.line([(58, 112), (80, 134)], fill=s.ink + (255,), width=6)
        cast = s.spec["_cast"]; a1 = chars.avatar(cast["host"]["char"], 74, cast["host"].get("color"), "happy", cast["host"].get("acc"))
        a2 = chars.avatar(cast["guest"]["char"], 74, cast["guest"].get("color"), "normal", cast["guest"].get("acc"))
        im.alpha_composite(a1, (110, 70)); im.alpha_composite(a2, (156, 70))
        title = s.spec.get("chat_title", "화장품 꿀팁방"); t1 = tx(title, 46, "jua", s.ink); im.alpha_composite(t1, (250, 74))
        t2 = tx("2", 38, "jua", s.soft); im.alpha_composite(t2, (250 + t1.width + 6, 80))
        for i in range(3): d.ellipse([W - 80, 86 + i * 16, W - 70, 96 + i * 16], fill=s.ink + (255,))
        # input bar
        d.rectangle([0, 1598, W, H], fill=(255, 255, 255, 236)); d.rounded_rectangle([110, 1624, 890, 1704], 40, fill=(240, 238, 244, 255))
        ph = tx("메시지 입력", 38, "notom", (170, 164, 176)); im.alpha_composite(ph, (150, 1644))
        d.ellipse([912, 1626, 992, 1706], fill=s.acc + (255,)); d.polygon([(938, 1650), (972, 1666), (938, 1682)], fill=(255, 255, 255, 255))
        d.ellipse([28, 1630, 92, 1694], outline=s.soft + (255,), width=5); d.line([(60, 1646), (60, 1678)], fill=s.soft + (255,), width=5); d.line([(44, 1662), (76, 1662)], fill=s.soft + (255,), width=5)
        return im
    def header(s, cv, c, t):
        p = (c.before + t) / c.total; d = ImageDraw.Draw(cv, "RGBA"); d.rectangle([0, 192, W, 198], fill=(0, 0, 0, 20))
        d.rectangle([0, 192, int(W * p), 198], fill=s.acc + (255,))
        brand = s.spec.get("brand", "지금 뜨는 이야기"); im = tx(brand, 28, "jua", s.soft); cv.alpha_composite(im, (252, 132))

def make_tpl(spec, th):
    return {"manhwa": Manhwa, "chat": Chat, "classroom": Classroom, "quizshow": Quizshow, "diary": Diary}.get(spec.get("template", "manhwa"), Manhwa)(spec, th)

# ------------------------------------------------------------------ skin primitives (style-aware)
def pill_img(tp, txt, size, col=None, col2=None, fg=None, maxw=860, fid=None):
    return C(("pillimg", txt, size, col, col2, fg, maxw, fid, tp.name, tp.acc, tp.acc2), lambda: _pill_img(tp, txt, size, col, col2, fg, maxw, fid))

def _pill_img(tp, txt, size, col=None, col2=None, fg=None, maxw=860, fid=None):
    col = col or tp.acc; col2 = col2 or tp.acc2; fid = fid or tp.fT
    st = tp.style
    if st == "comic":
        t = tx(txt, size, fid, WHITE, ((5, BLACK),), maxw=maxw); return _pill_wrap(t, ("comic", col), size)
    if st == "chalk":
        t = tx(txt, size, fid, fg or tp.chalk[0], maxw=maxw, chalk=True); return _pill_wrap(t, ("chalk", col), size)
    if st == "neon":
        t = tx(txt, size, fid, WHITE, maxw=maxw); return _pill_wrap(t, ("neon", col, col2), size)
    if st == "note":
        t = tx(txt, size, fid, fg or tp.ink, maxw=maxw); return _pill_wrap(t, ("note", col), size)
    t = tx(txt, size, fid, WHITE, maxw=maxw); return _pill_wrap(t, ("soft", col, col2), size)

def _pill_wrap(t, kind, size):
    if True:
        h = size + 48; w = t.width + 80; st = kind[0]
        if st == "comic": b = box(w, h, kind[1] + (255,), h // 2, ol=BLACK, ow=5, hard=(7, 7, BLACK))
        elif st == "chalk":
            b = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
            d.rounded_rectangle([10, 10, w + 10, h + 10], h // 2, fill=kind[1] + (60,)); wobble_line(d, [(14, h + 4), (w + 4, h + 6)], kind[1] + (255,), 6, seed=len(str(t.size)))
            b = chalkify(b)
        elif st == "neon":
            b = box(w, h, None, h // 2, grad=(kind[1], kind[2]))
            gl = Image.new("RGBA", (b.width + 60, b.height + 60), (0, 0, 0, 0)); gl.alpha_composite(b, (30, 30))
            glow = gl.filter(ImageFilter.GaussianBlur(14)); glow.alpha_composite(gl); b = glow
        elif st == "note":
            b = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(b); rnd = random.Random(w)
            pts = [(10 + rnd.uniform(-4, 4), 18 + rnd.uniform(-3, 3)), (w + 10, 14), (w + 6 + rnd.uniform(-4, 4), h + 4), (12, h + 8)]
            d.polygon(pts, fill=mix(kind[1], WHITE, 0.55) + (230,))
        else: b = box(w, h, None, h // 2, grad=(kind[1], kind[2]), shadow=kind[1] + (90,))
        out = b.copy(); out.alpha_composite(t, ((out.width - t.width) // 2, (out.height - t.height) // 2 - 2))
        out.info["vh"] = h + (7 if st == "comic" else 4); return out

def disc_img(tp, em, size, col=None):
    col = col or tp.acc
    def mk():
        s_ = size; st = tp.style; im = Image.new("RGBA", (s_ + 30, s_ + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if st == "comic": d.ellipse([15 + 6, 15 + 6, 15 + s_ + 6, 15 + s_ + 6], fill=BLACK); d.ellipse([15, 15, 15 + s_, 15 + s_], fill=mix(col, WHITE, 0.72), outline=BLACK, width=5)
        elif st == "chalk": im2 = Image.new("RGBA", im.size, (0, 0, 0, 0)); wobble_line(ImageDraw.Draw(im2), [(15 + s_ / 2 + s_ / 2 * math.cos(a / 20 * 2 * math.pi), 15 + s_ / 2 + s_ / 2 * math.sin(a / 20 * 2 * math.pi)) for a in range(21)], (240, 240, 230, 255), 5, seed=3); im.alpha_composite(chalkify(im2))
        elif st == "neon": d.ellipse([15, 15, 15 + s_, 15 + s_], fill=(30, 20, 70, 255), outline=col, width=6)
        elif st == "note": wobble_line(d, [(15 + s_ / 2 + s_ / 2 * math.cos(a / 24 * 2 * math.pi), 15 + s_ / 2 + s_ / 2 * math.sin(a / 24 * 2 * math.pi)) for a in range(25)], col + (255,), 5, seed=7)
        else: d.ellipse([15, 15, 15 + s_, 15 + s_], fill=mix(col, WHITE, 0.78))
        e = emoji(em, int(s_ * 0.66)); im.alpha_composite(e, ((im.width - e.width) // 2, (im.height - e.height) // 2))
        return im
    return C(("disc", em, size, col, tp.style), mk)

def tipbox_img(tp, txt, icon, w, col=None, size=40):
    col = col or tp.acc2
    def mk():
        fid = tp.fB if tp.style != "chat" else "noto"
        lines = wrap(txt, size, fid, w - 150)[:3]; h = 40 + int(size * 1.36) * len(lines); st = tp.style
        if st == "comic": b = box(w, h, (255, 247, 200, 255), 26, ol=BLACK, ow=5, hard=(7, 7, BLACK))
        elif st == "chalk": b = box(w, h, (255, 255, 255, 18), 26, ol=(240, 240, 230, 220), ow=4, dash=18)
        elif st == "neon": b = box(w, h, (20, 14, 50, 230), 26, ol=col, ow=5)
        elif st == "note": b = box(w, h, (255, 246, 176, 255), 8, shadow=(120, 90, 60, 60))
        else: b = box(w, h, mix(col, WHITE, 0.84) + (250,), 30, ol=col, ow=4)
        out = b.copy(); pad = (out.width - w) // 2; padv = (out.height - h) // 2
        e = emoji(icon, int(size * 1.2)); out.alpha_composite(e, (pad + 26, padv + (h - e.height) // 2))
        ink = tp.chalk[2] if st == "chalk" else (WHITE if st == "neon" else (60, 40, 44))
        for i, ln in enumerate(lines):
            t = tx(ln, size, fid, ink, chalk=(st == "chalk")); out.alpha_composite(t, (pad + 104, padv + 20 + i * int(size * 1.36) + (int(size * 1.36) - t.height) // 2))
        out.info["vh"] = h + (7 if st == "comic" else 0); return out
    return C(("tip", txt, icon, w, col, size, tp.style, tp.name), mk)

def textcol(tp, k="ink"):
    if tp.style == "chalk": return {"ink": tp.ink, "soft": tp.soft, "hi": tp.chalk[0], "hi2": tp.chalk[1]}[k]
    if tp.style == "neon": return {"ink": WHITE, "soft": tp.soft, "hi": (255, 236, 150), "hi2": tp.acc2}[k]
    return {"ink": tp.ink, "soft": tp.soft, "hi": tp.acc, "hi2": tp.acc2}[k]

def display_img(tp, txt, size, maxw, c1=None, c2=None):
    c1 = c1 or tp.acc; c2 = c2 or tp.acc2; st = tp.style
    if st == "comic": return gtx(txt, size, tp.fD, c1, mix(c2, c1, 0.3), layers=((22, BLACK), (12, WHITE)), maxw=maxw)
    if st == "chalk": return tx(txt, size, tp.fD, tp.chalk[0], maxw=maxw, chalk=True)
    if st == "neon": return gtx(txt, size, tp.fD, WHITE, mix(c2, WHITE, 0.5), layers=((6, c1),), maxw=maxw, glow=c1)
    if st == "note":
        t = tx(txt, size, tp.fD, tp.ink, maxw=maxw)
        def mk():
            im = Image.new("RGBA", (t.width + 40, t.height + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle([10, t.height * 0.5, t.width + 30, t.height * 0.95], 12, fill=mix(c2, WHITE, 0.35) + (190,)); im.alpha_composite(t, (20, 8)); return im
        return C(("disp_note", txt, size, maxw, c2), mk)
    return gtx(txt, size, tp.fD, c1, c2, layers=((12, WHITE),), maxw=maxw, shadow=c1 + (110,))

def label(tp, txt, size, k="ink", maxw=900, fid=None):
    fid = fid or tp.fT
    if tp.style == "comic" and k == "ink": return tx(txt, size, fid, BLACK, maxw=maxw)
    return tx(txt, size, fid, textcol(tp, k), maxw=maxw, chalk=(tp.style == "chalk"))

# ------------------------------------------------------------------ content elements (vertical flows)
class El:
    def __init__(s, h, fn, on=0.0): s.h, s.fn, s.on = h, fn, on

def a_in(t, on, dur=0.4): return max(0.0, min(1.0, (t - on) / dur))

def elems_item(tp, c, w):
    it = c.d; f = fmt(c.spec); rv = c.rev; E = []; idx = c.idx; n = c.n_items
    def badge(txt, col=None, size=52):
        im = pill_img(tp, txt, size, col=col)
        E.append(El(vh(im), lambda cv, x, y, t: paste(cv, im, x, y + vh(im) / 2, a_in(t, 0, 0.3), scale=max(0.01, ease_back(a_in(t, 0, 0.45))))))
    def text_lines(txt, size, k="ink", on=0.0, maxl=3, fid=None):
        ls = wrap(txt, size, fid or tp.fT, w - 80)[:maxl]; ims = [label(tp, l, size, k, maxw=w - 60, fid=fid) for l in ls]; lh = int(size * 1.3)
        def fn(cv, x, y, t):
            a = ease(a_in(t, on))
            for i, im in enumerate(ims): paste(cv, im, x, y + i * lh + lh / 2 + (1 - a) * 20, a)
        E.append(El(lh * len(ims), fn, on))
    def hero(em, name, cat=None, maker=None, on=0.0, col=None):
        ds = 150; tw_ = w - ds - 110; nl = wrap(name, 60, tp.fT, tw_)[:2]
        ims = [label(tp, l, 60, maxw=tw_ + 20) for l in nl]
        mk = label(tp, maker, 36, "soft", maxw=tw_) if maker else None
        ct = pill_img(tp, cat, 32, col=col or tp.acc2) if cat else None
        th = (mk.height + 4 if mk else 0) + 74 * len(ims) + ((vh(ct) + 10) if ct else 0); hh = max(ds + 24, th)
        def fn(cv, x, y, t):
            a = ease(a_in(t, on)); kk = ease_back(a_in(t, on + 0.05, 0.5)); x0 = x - w / 2 + 40
            bob = 6 * math.sin(t * 2.4)
            paste(cv, disc_img(tp, em, ds, col), x0 + ds / 2 + 10, y + hh / 2 + bob, a, scale=max(0.01, kk))
            tx0 = x0 + ds + 50; yy = y + (hh - th) / 2
            if mk: paste(cv, mk, tx0, yy + mk.height / 2, a, anchor="lm"); yy += mk.height + 4
            for im in ims: paste(cv, im, tx0, yy + 37 + (1 - a) * 16, a, anchor="lm"); yy += 74
            if ct: paste(cv, ct, tx0 - (ct.width - ct.width) - 8, yy + 10 + vh(ct) / 2, a, anchor="lm")
        E.append(El(hh, fn, on))
    def big(txt, on, col=None, col2=None, size=54):
        if not txt: return
        im = pill_img(tp, txt, size, col=col, col2=col2, maxw=w - 140)
        E.append(El(vh(im), lambda cv, x, y, t: paste(cv, im, x, y + vh(im) / 2, a_in(t, on, 0.3), scale=max(0.01, ease_back(a_in(t, on, 0.5)))), on))
    def bullets(bl, on, col=None, icon="✓"):
        col = col or tp.acc
        for i, b in enumerate(bl[:2]):
            st = on + 0.25 * i
            t_ = label(tp, b, 42, maxw=w - 200, fid=tp.fB)
            def fn(cv, x, y, t, t_=t_, st=st):
                a = ease(a_in(t, st)); x0 = x - w / 2 + 70 - (1 - a) * 60
                if tp.style == "chalk": ck = tx("✓", 50, "noto", tp.chalk[3], chalk=True); paste(cv, ck, x0 + 28, y + 33, a)
                elif tp.style == "note": ck = tx("✓", 54, "noto", col); paste(cv, ck, x0 + 28, y + 31, a)
                else:
                    paste(cv, box(54, 54, col + (255,), 27, ol=BLACK if tp.style == "comic" else None, ow=4 if tp.style == "comic" else 0), x0 + 28, y + 33, a)
                    paste(cv, tx("✓", 34, "noto", WHITE), x0 + 28, y + 31, a)
                paste(cv, t_, x0 + 78, y + 33, a, anchor="lm")
            E.append(El(66, fn, st))
    def tip(txt, icon="💡", on=None, col=None):
        if not txt: return
        on = c.st[-1] if on is None else on; im = tipbox_img(tp, txt, icon, w - 70, col)
        E.append(El(vh(im), lambda cv, x, y, t: paste(cv, im, x, y + vh(im) / 2, ease(a_in(t, on + 0.1, 0.3)), scale=max(0.01, ease_back(a_in(t, on + 0.1, 0.5)))), on))
    if f == "rank":
        rank = it.get("rank", n - idx + 1)
        medal = {1: (255, 196, 40), 2: (190, 196, 210), 3: (226, 150, 90)}.get(rank)
        badge(f"{rank}위", col=medal); hero(it.get("emoji", "💄"), it.get("name", ""), it.get("cat"), it.get("maker"), on=0.15)
        big(it.get("big", ""), 0.45); bullets(it.get("bullets", []), c.st[0] + 0.6); tip(it.get("tip", ""))
    elif f == "vs":
        side = idx - 1; items = c.spec["items"]
        def vsbar(cv, x, y, t):
            for i, (o, xx) in enumerate(zip(items[:2], (x - 210, x + 210))):
                on_ = i == side; s_ = 1.0 if on_ else 0.7; a = 1.0 if on_ else 0.45
                paste(cv, disc_img(tp, o.get("emoji", "💄"), 120, tp.acc if i == 0 else tp.acc2), xx, y + 70, a, scale=s_)
                paste(cv, label(tp, "AB"[i] + " · " + o.get("short", o.get("name", ""))[:8], 34, "ink" if on_ else "soft"), xx, y + 150, a)
            paste(cv, gtx("VS", 70, "bhs", BAD, (255, 170, 60), layers=((10, WHITE),)), x, y + 74, 1, rot=-8)
        E.append(El(176, vsbar))
        hero(it.get("emoji", "💄"), it.get("name", ""), it.get("cat"), on=0.1, col=tp.acc if side == 0 else tp.acc2)
        big(it.get("big", ""), rv, col=tp.acc if side == 0 else tp.acc2, col2=mix(tp.acc if side == 0 else tp.acc2, WHITE, 0.3))
        bullets(it.get("bullets", []), rv + 0.3); tip(it.get("tip", ""), "🙋")
    elif f == "ox":
        badge(f"Q{idx}."); text_lines(it.get("q", ""), 58, "ink", 0.1)
        ans = (it.get("answer", "X") or "X").upper()[0]; col = BLUE if ans == "O" else BAD
        bigtxt = it.get("big", ""); bl = wrap(bigtxt, 50, tp.fT, w - 360)[:2]; bims = [label(tp, l, 50, "hi" if tp.style != "comic" else "ink", maxw=w - 340) for l in bl]
        def oxrow(cv, x, y, t):
            if t >= rv - 0.05:
                k = ease_back(a_in(t, rv, 0.45)); a = min(1, max(0, k))
                stp = C(("stamp", ans, tp.style), lambda: _stamp(tp, ans, col))
                paste(cv, stp, x - w / 2 + 170, y + 115, a, scale=max(0.01, k * (1 + 0.3 * max(0, 1 - a_in(t, rv, 0.3)))), rot=-10)
                for i, im in enumerate(bims): paste(cv, im, x - w / 2 + 330, y + 115 - (len(bims) - 1) * 33 + i * 66, ease(a_in(t, rv + 0.25)), anchor="lm")
            else:
                for i, (sym, cc, xx) in enumerate((("O", BLUE, x - 200), ("X", BAD, x + 200))):
                    p = 1 + 0.07 * math.sin(t * 6 + i * 3)
                    paste(cv, C(("oxbtn", sym, tp.style), lambda sym=sym, cc=cc: _oxbtn(tp, sym, cc)), xx, y + 100, ease(a_in(t, 0.3)), scale=p)
                rem = max(0, rv - t); q = label(tp, str(math.ceil(rem)) if rem > 0.2 else "?", 76, "hi2")
                paste(cv, q, x, y + 100, ease(a_in(t, 0.3)), scale=1 + 0.1 * (1 - (rem % 1)))
                paste(cv, label(tp, "정답은?", 40, "soft"), x, y + 208, ease(a_in(t, 0.3)))
        E.append(El(230, oxrow)); bullets(it.get("bullets", [])[:1], rv + 0.5, col=col); tip(it.get("tip", ""), "💡", on=max(rv + 0.6, c.st[-1]))
    elif f == "steps":
        cur = idx
        def stepbar(cv, x, y, t):
            gap = min(150, (w - 160) / max(1, n - 1)) if n > 1 else 0; x0 = x - gap * (n - 1) / 2; d = ImageDraw.Draw(cv, "RGBA")
            lc = (240, 240, 230, 200) if tp.style == "chalk" else (BLACK + (255,) if tp.style == "comic" else tp.soft + (120,))
            if n > 1: d.line([(x0, y + 44), (x0 + gap * (n - 1), y + 44)], fill=lc, width=5)
            for i in range(n):
                on_ = i + 1 == cur; done = i + 1 < cur
                im = pill_img(tp, f"{i + 1}", 40 if on_ else 30, col=tp.acc if (on_ or done) else mix(tp.acc, WHITE, 0.6))
                paste(cv, im, x0 + i * gap, y + 44, 1, scale=(1.15 + 0.05 * math.sin(t * 5)) if on_ else 0.85)
        E.append(El(96, stepbar))
        badge(f"STEP {it.get('step', cur)}", size=46)
        hero(it.get("emoji", "✨"), it.get("name", ""), it.get("cat"), on=0.15)
        big(it.get("big", ""), rv); bullets(it.get("bullets", []), rv + 0.3); tip(it.get("tip", ""))
    elif f == "mistakes":
        badge(f"실수 {idx}", col=BAD)
        def wrong(cv, x, y, t, nm=wrap(it.get("name", ""), 56, tp.fT, w - 300)[:2]):
            a = ease(a_in(t, 0.1)); x0 = x - w / 2 + 40
            paste(cv, disc_img(tp, it.get("emoji", "💄"), 150, BAD), x0 + 85, y + 95, a)
            kx = ease_back(a_in(t, 0.5, 0.4)); paste(cv, emoji("🚫", 84), x0 + 140, y + 40, min(1, max(0, kx)), scale=max(0.01, kx), rot=12)
            for i, l in enumerate(nm): paste(cv, label(tp, l, 56, maxw=w - 280), x0 + 200, y + 60 + i * 70 - (len(nm) - 1) * 10, a, anchor="lm")
            if it.get("big"): paste(cv, tx(it["big"], 40, tp.fB, (255, 150, 160) if tp.style in ("chalk", "neon") else BAD, maxw=w - 300, chalk=tp.style == "chalk"), x0 + 200, y + 70 + len(nm) * 70 - (len(nm) - 1) * 10, a, anchor="lm")
        E.append(El(200, wrong))
        fix = it.get("fix", it.get("tip", "")); fim = C(("fix", fix, tp.name, w), lambda: _fixbox(tp, fix, w - 70))
        E.append(El(vh(fim), lambda cv, x, y, t: paste(cv, fim, x, y + vh(fim) / 2, min(1, a_in(t, rv, 0.25)), scale=max(0.01, ease_back(a_in(t, rv, 0.5)))) if t >= rv - 0.05 else None, rv))
        bullets(it.get("bullets", [])[:1], rv + 0.4, col=GOOD)
    else:  # pick
        q = it.get("who", "") + it.get("ask", "라면?"); badge(q, size=58)
        hi = len(E); hero(it.get("emoji", "💄"), it.get("name", ""), it.get("cat"), on=rv)
        big(it.get("big", ""), rv + 0.35); bullets(it.get("bullets", []), rv + 0.55); tip(it.get("tip", ""))
        rest = sum(e.h for e in E[hi:]) + 22 * (len(E) - hi - 1); real = E[hi].fn
        def mystery(cv, x, y, t, real=real, rest=rest):
            if t < rv - 0.02:
                a = ease(a_in(t, 0.25)); cy = y + rest / 2 - 40; bob = 10 * math.sin(t * 3)
                paste(cv, disc_img(tp, "❓", 230), x, cy + bob, a, scale=1 + 0.04 * math.sin(t * 5), rot=6 * math.sin(t * 2))
                dots = "." * (1 + int(t * 3) % 3)
                paste(cv, label(tp, "어떤 걸 고를까" + dots, 54, "soft"), x, cy + 190, a)
            else: real(cv, x, y, t)
        E[hi].fn = mystery
    return E

def _stamp(tp, ans, col):
    s_ = 230; im = Image.new("RGBA", (s_ + 20, s_ + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fill = (30, 20, 60, 255) if tp.style == "neon" else ((255, 255, 255, 30) if tp.style == "chalk" else mix(col, WHITE, 0.9) + (255,))
    d.ellipse([10, 10, 10 + s_, 10 + s_], fill=fill, outline=col if tp.style != "comic" else BLACK, width=8)
    m = ox_mark(ans, 170, col); im.alpha_composite(m, ((im.width - m.width) // 2, (im.height - m.height) // 2)); return im

def _oxbtn(tp, sym, cc):
    s_ = 190; im = Image.new("RGBA", (s_ + 30, s_ + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if tp.style == "comic": d.ellipse([22, 22, 22 + s_, 22 + s_], fill=BLACK)
    d.ellipse([15, 15, 15 + s_, 15 + s_], fill=(30, 20, 60, 255) if tp.style == "neon" else ((255, 255, 255, 30) if tp.style == "chalk" else (255, 255, 255, 255)),
              outline=BLACK if tp.style == "comic" else cc, width=6)
    m = ox_mark(sym, 120, cc); im.alpha_composite(m, ((im.width - m.width) // 2, (im.height - m.height) // 2)); return im

def _fixbox(tp, fix, w):
    fl = wrap(fix, 48, tp.fT, w - 80)[:2]; h = 96 + 62 * len(fl); st = tp.style
    if st == "comic": b = box(w, h, mix(GOOD, WHITE, 0.82) + (255,), 30, ol=BLACK, ow=5, hard=(7, 7, BLACK))
    elif st == "chalk": b = box(w, h, (190, 245, 190, 40), 30, ol=(190, 245, 190, 230), ow=5, dash=20)
    elif st == "neon": b = box(w, h, (14, 60, 50, 235), 30, ol=(90, 240, 180), ow=6)
    elif st == "note": b = box(w, h, (214, 246, 222, 255), 10, shadow=(80, 120, 90, 60))
    else: b = box(w, h, mix(GOOD, WHITE, 0.86) + (255,), 36, ol=GOOD, ow=5, shadow=GOOD + (60,))
    out = b.copy(); px, py = (out.width - w) // 2, (out.height - h) // 2
    ink = (190, 245, 190) if st == "chalk" else ((160, 255, 210) if st == "neon" else (20, 90, 56))
    hd = tx("✅ 이렇게 하세요", 38, tp.fT, ink, chalk=st == "chalk"); out.alpha_composite(hd, (px + (w - hd.width) // 2, py + 18))
    for i, l in enumerate(fl):
        t = tx(l, 48, tp.fT, WHITE if st == "neon" else (ink if st == "chalk" else (20, 60, 40)), chalk=st == "chalk"); out.alpha_composite(t, (px + (w - t.width) // 2, py + 76 + i * 62))
    out.info["vh"] = h + (7 if st == "comic" else 0); return out

def teaser_el(tp, c, w):
    f = fmt(c.spec); items = c.spec["items"]; n = len(items)
    def fn(cv, x, y, t):
        if f == "vs":
            for i, (it, xx) in enumerate(zip(items[:2], (x - 230, x + 230))):
                k = ease_back(a_in(t, 0.5 + i * 0.2, 0.5)); bob = 8 * math.sin(t * 2.6 + i * 2)
                paste(cv, disc_img(tp, it.get("emoji", "💄"), 180, tp.acc if i == 0 else tp.acc2), xx, y + 110 + bob, min(1, max(0, k)), scale=max(0.01, k))
                paste(cv, label(tp, it.get("short", it.get("name", ""))[:10], 40), xx, y + 232, min(1, max(0, k)))
            kv = ease_back(a_in(t, 0.9, 0.5)); paste(cv, gtx("VS", 120, "bhs", BAD, (255, 170, 60), layers=((12, WHITE),)), x, y + 110, min(1, max(0, kv)), scale=max(0.01, kv), rot=-8)
        elif f == "ox":
            for i, (sym, cc, xx) in enumerate((("O", BLUE, x - 200), ("X", BAD, x + 200))):
                k = ease_back(a_in(t, 0.5 + i * 0.25, 0.5)); bob = 12 * math.sin(t * 3 + i * 3)
                paste(cv, C(("oxbtn", sym, tp.style), lambda sym=sym, cc=cc: _oxbtn(tp, sym, cc)), xx, y + 110 + bob, min(1, max(0, k)), scale=max(0.01, k))
            paste(cv, label(tp, f"총 {n}문제 · 몇 개 맞힐까요?", 42, "soft"), x, y + 250, ease(a_in(t, 1.0)))
        elif f == "steps":
            gap = min(170, (w - 160) / max(1, n - 1)) if n > 1 else 0; x0 = x - gap * (n - 1) / 2
            for i, it in enumerate(items):
                k = ease_back(a_in(t, 0.5 + i * 0.16, 0.45)); xx = x0 + i * gap
                paste(cv, pill_img(tp, str(i + 1), 44), xx, y + 60, min(1, max(0, k)), scale=max(0.01, k))
                paste(cv, emoji(it.get("emoji", "✨"), 74), xx, y + 170, min(1, max(0, k)), scale=max(0.01, k))
        elif f == "mistakes":
            m = min(n, 5)
            for i, it in enumerate(items[:5]):
                k = ease_back(a_in(t, 0.5 + i * 0.15, 0.45)); xx = x + (i - (m - 1) / 2) * 170
                paste(cv, disc_img(tp, it.get("emoji", "💄"), 130, BAD), xx, y + 100 + 6 * math.sin(t * 3 + i), min(1, max(0, k)), scale=max(0.01, k))
                paste(cv, emoji("❌", 54), xx + 52, y + 46, min(1, max(0, k)), scale=max(0.01, k))
            paste(cv, label(tp, "혹시 나도?", 50, "hi2"), x, y + 240, ease(a_in(t, 1.0)))
        elif f == "pick":
            whos = [it.get("who", "") for it in items][:6]
            for i, wh in enumerate(whos):
                k = ease_back(a_in(t, 0.5 + i * 0.13, 0.45)); xx = x + (-215 if i % 2 == 0 else 215) if len(whos) > 1 else x; yy = y + 40 + (i // 2) * 92
                paste(cv, pill_img(tp, wh, 38, col=tp.acc if i % 2 == 0 else tp.acc2, maxw=360), xx, yy, min(1, max(0, k)), scale=max(0.01, k))
        else:
            cw = min(140, (w - 160) // max(1, n) - 20); gap = cw + 24; x0 = x - gap * (n - 1) / 2
            for i in range(n):
                k = ease_back(a_in(t, 0.5 + i * 0.14, 0.45)); rank = n - i; yy = y + 110 + (0 if rank > 3 else -(4 - rank) * 22) + 6 * math.sin(t * 3 + i)
                paste(cv, pill_img(tp, f"{rank}위", 34, col=tp.acc if rank > 1 else (255, 196, 40)), xx_ := x0 + i * gap, yy - 50, min(1, max(0, k)), scale=max(0.01, k))
                paste(cv, label(tp, "?", 70, "soft"), xx_, yy + 30, min(1, max(0, k)), scale=max(0.01, k))
    hgt = {"vs": 270, "ox": 280, "steps": 220, "mistakes": 270}.get(f, 0)
    if f == "pick": hgt = 60 + ((min(6, n) + 1) // 2) * 92
    if f == "rank": hgt = 220
    return El(hgt, fn)

def elems_hook(tp, c, w):
    h = c.d; E = []
    if h.get("tag"):
        im = pill_img(tp, h["tag"], 44)
        E.append(El(vh(im), lambda cv, x, y, t: paste(cv, im, x, y + vh(im) / 2, ease(a_in(t, 0, 0.3)), scale=max(0.01, ease_back(a_in(t, 0, 0.4))))))
    if h.get("l1"):
        im1 = label(tp, h["l1"], 78, maxw=w - 80); E.append(El(100, lambda cv, x, y, t: paste(cv, im1, x, y + 50 + (1 - ease(a_in(t, 0.05))) * 30, ease(a_in(t, 0.05)))))
    big = display_img(tp, h.get("big", ""), 150, w - 60)
    E.append(El(vh(big), lambda cv, x, y, t: paste(cv, big, x, y + vh(big) / 2, ease(a_in(t, 0.15, 0.3)), scale=max(0.01, ease_back(a_in(t, 0.15, 0.55))))))
    if h.get("l3"):
        im3 = label(tp, h["l3"], 84, maxw=w - 80); E.append(El(110, lambda cv, x, y, t: paste(cv, im3, x, y + 55 + (1 - ease(a_in(t, 0.25))) * 30, ease(a_in(t, 0.25)))))
    E.append(teaser_el(tp, c, w))
    return E

def elems_board(tp, c, w):
    rows = c.d.get("rows", []); f = fmt(c.spec); E = []
    head = display_img(tp, c.d.get("head", "캡처해 두세요!"), 92, w - 80)
    E.append(El(vh(head), lambda cv, x, y, t: paste(cv, head, x, y + vh(head) / 2, ease(a_in(t, 0)), scale=max(0.01, ease_back(a_in(t, 0, 0.5))))))
    n = len(rows); rh = min(128, int(620 / max(1, n)))
    for i, row in enumerate(rows):
        badge, main, sub = (list(row) + ["", "", ""])[:3]
        if isinstance(badge, int): badge = {1: "🥇", 2: "🥈", 3: "🥉"}.get(badge, f"{badge}위")
        badge, main, sub = str(badge), str(main), str(sub or "")
        def fn(cv, x, y, t, i=i, badge=badge, main=main, sub=sub):
            a = ease(a_in(t, 0.3 + i * 0.2, 0.45)); xx = x + (1 - a) * 260
            st = tp.style
            if st == "comic": rb = box(w - 60, rh - 18, (255, 255, 255, 255), 24, ol=BLACK, ow=4, hard=(5, 5, BLACK))
            elif st == "chalk": rb = box(w - 60, rh - 18, (255, 255, 255, 14), 24, ol=(240, 240, 230, 150), ow=3, dash=16)
            elif st == "neon": rb = box(w - 60, rh - 18, (20, 14, 50, 220), 24, ol=tp.acc, ow=3)
            elif st == "note": rb = box(w - 60, rh - 18, (255, 255, 255, 170), 10)
            else: rb = box(w - 60, rh - 18, (255, 255, 255, 245), 30, shadow=tp.acc + (40,))
            paste(cv, rb, xx, y + rh / 2, a)
            lx = xx - (w - 60) / 2 + 30
            if f == "pick":
                b = pill_img(tp, badge, 32, maxw=270); paste(cv, b, lx + 150, y + rh / 2, a)
                tx0 = lx + 320
            elif badge in ("O", "X"): paste(cv, ox_mark(badge, 66, BLUE if badge == "O" else BAD), lx + 50, y + rh / 2, a); tx0 = lx + 110
            elif is_emoji(badge[:1] if badge else "a"): paste(cv, emoji(badge, 60), lx + 50, y + rh / 2, a); tx0 = lx + 110
            else: paste(cv, pill_img(tp, badge, 34, col=tp.acc), lx + 50, y + rh / 2, a); tx0 = lx + 120
            mw = xx + (w - 60) / 2 - tx0 - 24
            paste(cv, label(tp, main, 44, maxw=mw), tx0, y + rh / 2 - (20 if sub else 0), a, anchor="lm")
            if sub: paste(cv, tx(sub, 30, tp.fB, (130, 220, 160) if (f == "mistakes" and tp.style in ("chalk", "neon")) else (GOOD if f == "mistakes" else textcol(tp, "soft")), maxw=mw, chalk=tp.style == "chalk"), tx0, y + rh / 2 + 28, a, anchor="lm")
        E.append(El(rh, fn))
    return E

def elems_table(tp, c, w):
    s = c.d; items = c.spec["items"]; E = []
    head = display_img(tp, s.get("head", "한눈에 비교"), 88, w - 80)
    E.append(El(vh(head), lambda cv, x, y, t: paste(cv, head, x, y + vh(head) / 2, ease(a_in(t, 0)), scale=max(0.01, ease_back(a_in(t, 0, 0.5))))))
    cols = (-w * 0.3, w * 0.04, w * 0.33)
    def hdr(cv, x, y, t):
        a = ease(a_in(t, 0.1))
        for i, it in enumerate(items[:2]):
            paste(cv, emoji(it.get("emoji", "💄"), 74), x + cols[i + 1], y + 44, a); paste(cv, label(tp, it.get("short", it.get("name", "")), 34, maxw=260), x + cols[i + 1], y + 110, a)
    E.append(El(140, hdr))
    for r, row in enumerate(s.get("table", [])[:5]):
        def fn(cv, x, y, t, r=r, row=row):
            a = ease(a_in(t, 0.3 + r * 0.2))
            rb = box(w - 50, 84, (255, 255, 255, 30 if tp.style in ("chalk", "neon") else 235), 22, ol=BLACK if tp.style == "comic" else None, ow=3 if tp.style == "comic" else 0)
            paste(cv, rb, x, y + 46, a)
            paste(cv, label(tp, row[0], 36, "soft", maxw=220), x + cols[0], y + 46, a)
            for j in (1, 2):
                v = row[j] if j < len(row) else ""
                paste(cv, tx(v, 36, tp.fT, (tp.acc if j == 1 else tp.acc2) if tp.style not in ("chalk",) else tp.chalk[j - 1], maxw=280, chalk=tp.style == "chalk") if not is_emoji(v[:1] if v else "a") else emoji(v, 46), x + cols[j], y + 46, a)
        E.append(El(96, fn))
    for i, v in enumerate(s.get("verdict", [])[:2]):
        col = tp.acc if i == 0 else tp.acc2; im = tipbox_img(tp, v, "👉", w - 60, col, size=38)
        E.append(El(vh(im), lambda cv, x, y, t, im=im, i=i: paste(cv, im, x, y + vh(im) / 2, ease(a_in(t, 1.2 + i * 0.3)), scale=max(0.01, ease_back(a_in(t, 1.2 + i * 0.3, 0.5))))))
    return E

def elems_cta(tp, c, w):
    s = c.d; E = []
    t1 = label(tp, s.get("top", ""), 66, maxw=w - 60); E.append(El(90, lambda cv, x, y, t: paste(cv, t1, x, y + 45, ease(a_in(t, 0)))))
    l1 = display_img(tp, s.get("l1", "댓글로 알려 주세요!"), 84, w - 60)
    E.append(El(vh(l1), lambda cv, x, y, t: paste(cv, l1, x, y + vh(l1) / 2, ease(a_in(t, 0.15)), scale=max(0.01, ease_back(a_in(t, 0.15, 0.5))))))
    l2 = label(tp, s.get("l2", ""), 50, maxw=w - 80); E.append(El(70, lambda cv, x, y, t: paste(cv, l2, x, y + 35, ease(a_in(t, 0.3)))))
    def sub(cv, x, y, t):
        a = ease(a_in(t, 0.6)); p = 1 + 0.04 * math.sin(t * 6)
        b = box(560, 130, (255, 40, 70, 255), 65, ol=BLACK if tp.style == "comic" else None, ow=5 if tp.style == "comic" else 0, hard=(7, 7, BLACK) if tp.style == "comic" else None, shadow=None if tp.style == "comic" else (255, 40, 70, 110))
        paste(cv, b, x, y + 70, a, scale=p); paste(cv, tx("구독하기", 62, "jua", WHITE), x, y + 66, a, scale=p)
        paste(cv, emoji("🔔", 70), x + 250, y + 28, a, rot=15 * math.sin(t * 8))
    E.append(El(150, sub))
    disc = c.spec.get("disclaimer", "")
    if disc:
        ls = wrap(disc, 27, "notom", w - 100)[:3]; ims = [tx(l, 27, "notom", textcol(tp, "soft")) for l in ls]
        E.append(El(40 * len(ims), lambda cv, x, y, t: [paste(cv, im, x, y + 20 + i * 40, ease(a_in(t, 0.6))) for i, im in enumerate(ims)]))
    return E

def elements(tp, c, w):
    if c.kind == "hook": return elems_hook(tp, c, w)
    if c.kind == "board" or c.kind == "summary": return elems_board(tp, c, w)
    if c.kind == "table": return elems_table(tp, c, w)
    if c.kind == "cta": return elems_cta(tp, c, w)
    return elems_item(tp, c, w)

def flow_height(E, gap=22): return sum(e.h for e in E) + gap * max(0, len(E) - 1)

def draw_flow(cv, E, x, y, t, gap=22):
    for e in E: e.fn(cv, x, y, t); y += e.h + gap

def where_chip(cv, tp, c, t, x1, y1):
    it = c.d
    if c.kind not in ("item", "vs", "ox", "step", "mistake", "pick") or not it.get("where"): return
    a = ease(a_in(t, c.st[-1]))
    im = tx("출처 · " + it["where"], 26, "notom", textcol(tp, "soft"), maxw=700)
    paste(cv, im, x1 - 24, y1 - 26, a, anchor="rm")

# ------------------------------------------------------------------ characters
REACT_EMOJI = {"shock": "💦", "happy": "✨", "sparkle": "✨", "love": "💕", "think": "❓", "worry": "💦", "angry": "💢", "dizzy": "💫", "proud": "✨", "wink": "✨"}

class Ctx:
    def __init__(s, spec, kind, data, idx, tm, before, total, n_items, env):
        s.spec, s.kind, s.d, s.idx, s.before, s.total, s.n_items, s.env = spec, kind, data, idx, before, total, n_items, env
        s.dur = tm["dur"]; s.st = [a for a, b in tm["lines"]]; s.en = [b for a, b in tm["lines"]]
        s.lines = data["lines"]; s.caps = [l.get("cap", l["say"]) for l in s.lines]
        ri = data.get("reveal", 1) if kind not in ("hook", "summary", "board", "table", "cta") else 0
        ri = min(ri, len(s.st) - 1); s.rev_line = ri
        f = fmt(spec)
        if kind == "item" or (f in ("vs", "steps") and ri == 0): s.rev = s.st[0] + 0.2
        else: s.rev = s.st[ri] if kind not in ("hook", "summary", "board", "table", "cta") else 0.0
        s.t = 0; s.speaking = None
        sw = bool(spec.get("swap")); s.side_role = {"left": "host" if sw else "guest", "right": "guest" if sw else "host"}

def has_dialog(spec):
    if "_dialog" not in spec:
        spec["_dialog"] = any(l.get("by") for _, d in scenes(spec) for l in d["lines"])
    return spec["_dialog"]

def speaker_of(c, li):
    l = c.lines[li]
    if l.get("by") in ("host", "guest"): return l["by"]
    if not has_dialog(c.spec): return "host"          # narration-only spec: the host talks, the guest reacts
    f = fmt(c.spec)
    if c.kind == "hook": return "guest" if (len(c.lines) > 1 and li == 0) else "host"
    if c.kind in ("summary", "board", "table", "cta"): return "host"
    if f in ("mistakes", "pick") and li == 0: return "guest"
    return "host"

class _L:
    def __init__(s, spec, kind, data): s.spec, s.kind, s.lines = spec, kind, data["lines"]

def line_speakers(spec):
    """{'<scene 2 digits>_<line 2 digits>': 'host'|'guest'} — used by make_rank.py to pick the voice per line"""
    out = {}
    for i, (kind, d) in enumerate(scenes(spec)):
        for j in range(len(d["lines"])): out[f"{i:02d}_{j:02d}"] = speaker_of(_L(spec, kind, d), j)
    return out

def default_faces(c, li, role, after_reveal):
    """(expr, pose) defaults per format / moment"""
    f = fmt(c.spec); it = c.d; spk = speaker_of(c, li)
    if c.kind == "hook": return ("wink", "wave") if role == "host" else ("think", "think")
    if c.kind in ("summary", "board", "table"): return ("happy", "up") if role == "guest" else ("proud", "point")
    if c.kind == "cta": return ("happy", "wave")
    if role == "host":
        if spk == "host": return ("proud" if after_reveal else "normal", "point")
        return ("shock", "down") if f == "mistakes" else ("think", "down")
    # guest
    if not after_reveal:
        if f == "mistakes": return ("happy", "wave") if spk == "guest" else ("think", "down")
        if f == "pick": return ("worry", "think")
        return ("think", "think")
    if f == "ox": return ("sparkle", "up") if (it.get("answer", "X") or "X").upper()[0] == "O" else ("shock", "down")
    if f == "mistakes": return ("shock", "down")
    if f == "rank" and it.get("rank") == 1: return ("love", "up")
    return ("sparkle", "up") if f in ("pick", "vs") else ("happy", "down")

def char_state(c, t, role):
    li = li_at(c, t); spk = speaker_of(c, li); after = t >= c.rev - 0.02 and c.kind not in ("hook",)
    expr, pose = default_faces(c, li, role, after)
    l = c.lines[li]
    if spk == role and l.get("face"): expr = l["face"]
    if spk != role and l.get("react"): expr = l["react"]
    speaking = spk == role and (c.st[li] - 0.05 <= t <= c.en[li] + 0.05)
    mouth = None
    if speaking:
        T = c.before + t; e = c.env(T); mouth = 2 if e > 0.45 else (1 if e > 0.14 else 0)
    return expr, pose, speaking, mouth

def draw_chars(cv, tp, c, t, big=None):
    cast = c.spec["_cast"]; T = c.before + t; c.speaking = speaker_of(c, li_at(c, t)) if c.st[li_at(c, t)] - 0.05 <= t <= c.en[li_at(c, t)] + 0.05 else None
    out = {}
    for side in ("left", "right"):
        role = c.side_role[side]; x, fy, h = tp.stage[side]
        if big: x, fy, h = big[side]
        cf = cast[role]; expr, pose, speaking, mouth = char_state(c, t, role)
        ph = 1.3 if role == "host" else 0.0
        blink = ((T + ph) % 3.6) < 0.13
        flip = side == "right"
        sp = chars.sprite(cf["char"], h, expr, mouth, blink, pose, cf.get("color"), cf.get("acc"), tp.char_ol, flip, tp.sticker)
        dy = 3 * math.sin(T * 3.8 + ph); rot = 0; sx = sy = 1.0; dx = 0
        if speaking: dy -= 10 * abs(math.sin(t * 6.6 + ph)); rot = 2.2 * math.sin(t * 3.3 + ph)
        # reveal reaction jump (listener) / hook pop-in
        dt = t - c.rev
        if c.kind not in ("hook", "cta") and not speaking and 0 <= dt < 0.75 and expr in ("shock", "sparkle", "happy", "love"):
            if dt < 0.45: dy -= 70 * math.sin(math.pi * dt / 0.45)
            else: q = math.sin(math.pi * (dt - 0.45) / 0.3); sy = 1 - 0.08 * q; sx = 1 + 0.07 * q
            if expr == "shock" and dt < 0.5: dx = 5 * math.sin(t * 70)
        scale = 1.0
        if c.kind == "hook" and c.idx == 0: scale = max(0.01, ease_back(a_in(t, 0.05 + (0.15 if role == "host" else 0), 0.5)))
        if not tp.sticker and tp.name not in ("quizshow",): tp.floor_shadow(cv, x, fy - 4, sp.width * 0.8 * scale)
        paste(cv, sp, x + dx, fy + dy, 1 if scale > 0.05 else 0, anchor="mb", scale=scale, rot=rot * (1 if side == "left" else -1), sx=sx, sy=sy)
        # reaction emoji near the head
        em = REACT_EMOJI.get(expr)
        if em and not speaking and c.kind not in ("cta",) and scale > 0.9:
            fxp = x + (sp.width * 0.42 if side == "left" else -sp.width * 0.42); fyp = fy - h + 30 + dy - 10 * abs(math.sin(T * 4))
            paste(cv, emoji(em, 70), fxp, fyp, 0.95, rot=12 * math.sin(T * 3))
        if c.kind == "cta" and scale > 0.9: paste(cv, emoji("👋", 64), x + (sp.width * 0.5 if side == "left" else -sp.width * 0.5), fy - h * 0.75, 1, rot=25 * math.sin(T * 7))
        out[role] = (x, fy - h + dy)
    return out

def fx_text(cv, tp, txt, x, y, dt, col=None):
    if dt < 0 or dt > 1.3: return
    k = ease_back(min(1, dt / 0.35)); a = 1 if dt < 1.0 else 1 - (dt - 1.0) / 0.3
    col = col or (255, 214, 64)
    bu = burst(130, col, BLACK if tp.style == "comic" else WHITE, 7, seed=len(txt))
    paste(cv, bu, x, y, a * 0.95, scale=max(0.01, k), rot=8 * math.sin(dt * 6))
    im = gtx(txt, 74, "bhs", (255, 80, 110), (255, 150, 60), layers=((14, BLACK), (8, WHITE)), maxw=300)
    paste(cv, im, x, y, a, scale=max(0.01, k), rot=-8 + 4 * math.sin(dt * 8))

def reveal_fx(c):
    """default onomatopoeia at the reveal moment"""
    f = fmt(c.spec); it = c.d
    if c.kind == "ox": return ("딩동댕!", (120, 220, 255)) if (it.get("answer", "X") or "X").upper()[0] == "O" else ("땡!", (255, 120, 120))
    if c.kind == "mistake": return ("이렇게!", (140, 240, 170))
    if c.kind == "pick": return ("짠!", (255, 214, 64))
    if c.kind == "item" and it.get("rank") == 1: return ("1위!", (255, 214, 64))
    return None

# ------------------------------------------------------------------ chat template flow
def chat_frame(cv, tp, c, t):
    """messages: (t_on, side, kind, payload); kind = text | card | sticker | sys"""
    cast = c.spec["_cast"]; msgs = []
    if c.kind == "hook": sys_txt = c.spec["hook"].get("tag", "오늘의 주제")
    elif c.kind in ("board", "summary", "table"): sys_txt = "📌 한눈에 정리"
    elif c.kind == "cta": sys_txt = "💬 오늘 이야기 끝!"
    else:
        f = fmt(c.spec); it = c.d
        sys_txt = {"rank": f"{it.get('rank', '')}위", "vs": "AB"[min(1, c.idx - 1)] + " 이야기", "ox": f"Q{c.idx}", "steps": f"STEP {it.get('step', c.idx)}",
                   "mistakes": f"실수 {c.idx}", "pick": it.get("who", "")}[f]
    msgs.append((0.0, "c", "sys", sys_txt))
    for li, cap in enumerate(c.caps):
        msgs.append((c.st[li], c.side_role_inv[speaker_of(c, li)], "text", (cap, speaker_of(c, li))))
    host_side = c.side_role_inv["host"]; guest_side = c.side_role_inv["guest"]
    card_on = c.rev if c.kind not in ("hook", "cta", "board", "summary", "table") else 0.25
    msgs.append((card_on + 0.05, host_side, "card", None))
    if c.kind not in ("hook", "cta"):
        expr, _, _, _ = char_state(c, max(c.rev + 0.5, c.dur - 0.3), "guest")
        msgs.append((min(c.dur - 0.6, c.rev + 1.1), guest_side, "sticker", expr))
    msgs.sort(key=lambda m: m[0])
    cw = 760; E = elements(tp, c, cw); ch = flow_height(E) + 70
    heights = []
    for (on, side, kind, pl) in msgs:
        if kind == "sys": heights.append(86)
        elif kind == "text":
            ls = wrap(pl[0], 46, "notom", 600)[:3]; heights.append(60 + 62 * len(ls) + 44)
        elif kind == "card": heights.append(ch + 50)
        else: heights.append(290)
    top, bottom = 220, 1570
    total = sum(hh * ease(a_in(t, on, 0.3)) for (on, *_), hh in zip(msgs, heights))
    off = max(0, total - (bottom - top)); y = top - off
    for (on, side, kind, pl), hh in zip(msgs, heights):
        k = ease(a_in(t, on, 0.3))
        if k <= 0: continue
        if y + hh < 150: y += hh * k; continue
        a = min(1, k * 1.5)
        if kind == "sys":
            im = tx(pl, 32, "jua", WHITE); paste(cv, box(im.width + 50, 54, (0, 0, 0, 60), 27), W / 2, y + 40, a); paste(cv, im, W / 2, y + 38, a)
        elif kind == "text":
            cap, role = pl; cf = cast[role]; mine = side == "right"
            ls = wrap(cap, 46, "notom", 600)[:3]; ims = [tx(l, 46, "notom", WHITE if mine else tp.ink) for l in ls]
            bw = max(i.width for i in ims) + 56; bh = 30 + 62 * len(ims)
            av = chars.avatar(cf["char"], 92, cf.get("color"), char_state(c, t, role)[0], cf.get("acc"))
            nm = tx(cf["name"], 30, "jua", tp.soft)
            if mine:
                ax = W - 70; bx1 = ax - 66; bx0 = bx1 - bw
                paste(cv, av, ax, y + 66, a); paste(cv, nm, bx1, y + 22, a, anchor="rm")
                paste(cv, box(bw, bh, tp.acc + (255,), 34), (bx0 + bx1) / 2, y + 44 + bh / 2, a, scale=0.8 + 0.2 * k)
                for i, im in enumerate(ims): paste(cv, im, (bx0 + bx1) / 2, y + 44 + 15 + i * 62 + 31, a)
            else:
                ax = 70; bx0 = ax + 66; bx1 = bx0 + bw
                paste(cv, av, ax, y + 66, a); paste(cv, nm, bx0, y + 22, a, anchor="lm")
                paste(cv, box(bw, bh, (255, 255, 255, 255), 34, shadow=(80, 60, 90, 40)), (bx0 + bx1) / 2, y + 44 + bh / 2, a, scale=0.8 + 0.2 * k)
                for i, im in enumerate(ims): paste(cv, im, (bx0 + bx1) / 2, y + 44 + 15 + i * 62 + 31, a)
        elif kind == "card":
            x0 = 140 if side == "left" else W - 140 - cw - 20; xc = x0 + (cw + 20) / 2
            paste(cv, box(cw + 20, ch, (255, 255, 255, 255), 40, shadow=(80, 60, 90, 50)), xc, y + 20 + ch / 2, a)
            paste(cv, box(cw + 20, 18, None, 9, grad=(tp.acc, tp.acc2)), xc, y + 28, a)
            if a > 0.98: draw_flow(cv, E, xc, y + 60, t)
            where_chip(cv, tp, c, t, x0 + cw + 10, y + 20 + ch)
        elif kind == "sticker":
            cf = cast["guest"]; sp = chars.sprite(cf["char"], 250, pl, None, False, "up" if pl in ("sparkle", "happy", "love") else "down", cf.get("color"), cf.get("acc"), None, side == "right")
            wig = 4 * math.sin(t * 9); xs = W - 230 if side == "right" else 230
            paste(cv, sp, xs, y + 275, a, anchor="mb", scale=0.6 + 0.4 * ease_back(k), rot=wig)
            em = REACT_EMOJI.get(pl)
            if em: paste(cv, emoji(em, 70), xs + (110 if side == "left" else -110), y + 60, a)
        y += hh * k
    # typing indicator before the next text message
    for (on, side, kind, pl) in msgs:
        if kind == "text" and on - 0.45 < t < on:
            x = 210 if side == "left" else W - 210; yy = min(bottom - 50, y + 50)
            paste(cv, box(130, 64, (255, 255, 255, 255) if side == "left" else tp.acc + (255,), 32), x, yy)
            for i in range(3):
                b = 0.5 + 0.5 * math.sin(t * 12 - i); ImageDraw.Draw(cv, "RGBA").ellipse([x - 38 + i * 30 - 8, yy - 8 - 5 * b, x - 38 + i * 30 + 8, yy + 8 - 5 * b], fill=(tp.soft if side == "left" else WHITE) + (255,))
            break

# ------------------------------------------------------------------ frame
def frame(c, t, tp):
    c.t = t; T = c.before + t
    c.side_role_inv = {v: k for k, v in c.side_role.items()}
    cv = tp.bg(T, c)
    if tp.name == "chat":
        chat_frame(cv, tp, c, t)
        # top & bottom bars over the scrolling messages
        cv.alpha_composite(tp._base.crop((0, 0, W, 200)), (0, 0)); cv.alpha_composite(tp._base.crop((0, 1598, W, H)), (0, 1598))
        tp.header(cv, c, t)
        fx = reveal_fx(c) if c.kind not in ("hook", "cta") else None
        if fx: fx_text(cv, tp, fx[0], W - 250, 330, t - c.rev, fx[1])
        return cv
    tp.header(cv, c, t)
    x0, y0, x1, y1 = tp.card; w = x1 - x0
    E = elements(tp, c, w - 40)
    dx, dy, al, sc = tp.enter(c, t)
    top = y0 + 28; avail = (y1 - y0) - 56 - (34 if c.d.get("where") else 0)
    hh = flow_height(E); fitk = min(1.0, avail / max(1, hh)); cy_ = top + avail / 2
    y = cy_ - hh / 2 + dy
    if fitk < 0.999: sc = sc * fitk
    if al < 0.99 or abs(sc - 1) > 0.005:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_flow(lay, E, (x0 + x1) / 2 + dx, y, t)
        if abs(sc - 1) > 0.005: lay = lay.transform((W, H), Image.AFFINE, (1 / sc, 0, W / 2 - W / 2 / sc, 0, 1 / sc, cy_ - cy_ / sc), Image.BILINEAR)
        if al < 0.99: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al)))
        cv.alpha_composite(lay)
    else:
        draw_flow(cv, E, (x0 + x1) / 2 + dx, y, t)
    where_chip(cv, tp, c, t, x1, y1)
    if c.kind == "item" and c.d.get("rank") == 1: confetti(cv, _Conf(tp), t, 77 + c.idx)
    heads = draw_chars(cv, tp, c, t)
    tp.front(cv, c, t)
    # onomatopoeia: per-line fx or default at reveal
    for i, l in enumerate(c.lines):
        if l.get("fx"):
            role = speaker_of(c, i); other = "guest" if role == "host" else "host"
            sx_, sfy, sh_ = tp.stage[c.side_role_inv[other if l.get("fx_on") == "listener" else role]]
            fx_text(cv, tp, l["fx"], min(max(sx_, 200), W - 230), sfy - sh_ - 60, t - c.st[i])
    fx = reveal_fx(c)
    if fx and not any(l.get("fx") for l in c.lines):
        gx, gfy, gh = tp.stage[c.side_role_inv["guest"]]; fx_text(cv, tp, fx[0], min(max(gx, 200), W - 230), gfy - gh - 60, t - c.rev, fx[1])
    li = li_at(c, t)
    if c.st[li] - 0.05 <= t:
        role = speaker_of(c, li); side = c.side_role_inv[role]
        k = a_in(t, c.st[li] - 0.05, 0.25)
        tp.bubble(cv, c, role, tp.stage[side][0], c.caps[li], k, c.spec["_cast"][role]["name"])
    tp.overlay(cv, c, t)
    return cv

class _Conf:
    def __init__(s, tp): s.acc, s.acc2 = tp.acc, tp.acc2

# ------------------------------------------------------------------ cast / envelope / contexts
DEFAULT_CAST = {"host": {"char": "jar", "name": "촉촉쌤", "color": "mint", "acc": "glasses"}, "guest": {"char": "drop", "name": "방울이", "color": "sky"}}

def norm_cast(spec):
    cast = json.loads(json.dumps(DEFAULT_CAST)); cast.update({k: dict(cast.get(k, {}), **v) for k, v in spec.get("cast", {}).items()})
    for r in ("host", "guest"):
        if cast[r]["char"] not in chars.PALETTES: cast[r]["char"] = DEFAULT_CAST[r]["char"]
    spec["_cast"] = cast; return cast

def envelope(out):
    import numpy as np, soundfile as sf
    try: x, sr = sf.read(f"{out}/voice.wav", dtype="float32")
    except Exception: return lambda T: 0.0
    if x.ndim > 1: x = x.mean(1)
    hop = sr // FPS; n = len(x) // hop
    rms = np.sqrt(np.array([np.mean(x[max(0, i * hop - hop // 2):i * hop + hop] ** 2) for i in range(n)]) + 1e-12)
    ref = np.percentile(rms[rms > rms.max() * 0.05], 90) if np.any(rms > rms.max() * 0.05) else 1
    env = np.clip(rms / (ref + 1e-9), 0, 1.5)
    return lambda T: float(env[min(n - 1, max(0, int(T * FPS)))]) if n else 0.0

def contexts(spec, timing, env):
    sc = scenes(spec); total = sum(timing[str(i)]["dur"] for i in range(len(sc))); res = []; before = 0; n = len(spec["items"])
    for i, (kind, data) in enumerate(sc):
        res.append(Ctx(spec, kind, data, i, timing[str(i)], before, total, n, env)); before += timing[str(i)]["dur"]
    return res

def sfx_events(ctxs):
    ev = []
    for c in ctxs:
        b = c.before
        ev.append((b + 0.02, "whoosh"))
        for li in range(len(c.st)): ev.append((b + c.st[li] - 0.04, "pop"))
        fx = reveal_fx(c)
        if c.kind == "ox": ev.append((b + c.rev, "ding" if (c.d.get("answer", "X") or "X").upper()[0] == "O" else "buzz"))
        elif c.kind == "mistake": ev.append((b + c.st[0] + 0.5, "boing")); ev.append((b + c.rev, "ding"))
        elif c.kind in ("pick",): ev.append((b + c.rev, "sparkle"))
        elif c.kind == "item": ev.append((b + 0.15, "tada" if c.d.get("rank") == 1 else "drum"))
        elif c.kind in ("vs", "step"): ev.append((b + max(0.4, c.rev), "sparkle"))
        elif c.kind in ("board", "table", "summary"): ev.append((b + 0.3, "tada"))
        for i, l in enumerate(c.lines):
            if l.get("fx"): ev.append((b + c.st[i], "boing"))
    return sorted(ev)

def thumb(spec, tp, ctx0, out):
    c = ctx0; t = 3.0; c.t = t; c.side_role_inv = {v: k for k, v in c.side_role.items()}
    tb = dict(spec["hook"]); tb.update(spec.get("thumb", {}))
    cv = tp.bg(3.0, c)
    if tp.name == "chat": cv = tp._base.copy()
    tp.header(cv, c, 0.01) if tp.name != "chat" else None
    x0, y0, x1, y1 = tp.card if tp.name != "chat" else (60, 230, 1020, 1080)
    cc = Ctx(spec, "hook", dict(tb, lines=[{"say": "x"}]), 0, {"dur": 5, "lines": [[0, 1]]}, 0, 5, len(spec["items"]), lambda T: 0)
    cc.t = t; cc.side_role_inv = c.side_role_inv
    E = elems_hook(tp, cc, x1 - x0 - 40)
    if tp.name == "chat": paste(cv, box(x1 - x0, y1 - y0, (255, 255, 255, 245), 46, shadow=(80, 60, 90, 60)), (x0 + x1) / 2, (y0 + y1) / 2)
    draw_flow(cv, E, (x0 + x1) / 2, y0 + max(20, (y1 - y0 - flow_height(E)) / 2), t)
    cast = spec["_cast"]
    for side, (x, fy, h) in {"left": (270, 1660, 420), "right": (810, 1660, 420)}.items():
        role = c.side_role[side]; cf = cast[role]; expr = "shock" if role == "guest" else "wink"
        sp = chars.sprite(cf["char"], h, expr, None, False, "up" if role == "guest" else "point", cf.get("color"), cf.get("acc"), tp.char_ol, side == "right", tp.sticker or 8)
        paste(cv, sp, x, fy, anchor="mb")
        paste(cv, emoji(REACT_EMOJI[expr], 96), x + (sp.width * 0.45 if side == "left" else -sp.width * 0.45), fy - h + 30)
    fx = spec.get("thumb_fx") or {"ox": "O/X", "vs": "VS", "mistakes": "헉!", "steps": "순서!", "pick": "골라!", "rank": "TOP"}.get(fmt(spec), "꿀팁!")
    fx_text(cv, tp, fx, W / 2, 1300, 0.9)
    cv.convert("RGB").save(out, quality=90)

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8")); timing = json.load(open(sys.argv[2])); out = sys.argv[3]
    stills = "--stills" in sys.argv
    norm_cast(spec); th = THEMES.get(spec.get("theme", "rose"), THEMES["rose"]); tp = make_tpl(spec, th)
    env = envelope(out); ctxs = contexts(spec, timing, env)
    for c in ctxs: c.side_role_inv = {v: k for k, v in c.side_role.items()}
    thumb(spec, tp, ctxs[0], f"{out}/thumb.jpg")
    json.dump(sfx_events(ctxs), open(f"{out}/sfx.json", "w"))
    if stills:
        os.makedirs(f"{out}/stills", exist_ok=True)
        for c in ctxs:
            frame(c, c.dur - 0.2, tp).convert("RGB").save(f"{out}/stills/{c.idx:02d}_{c.kind}.jpg", quality=85)
            if c.kind not in ("hook", "cta", "board", "table", "summary"): frame(c, min(c.dur - 0.3, c.st[0] + 0.8), tp).convert("RGB").save(f"{out}/stills/{c.idx:02d}_{c.kind}_a.jpg", quality=85)
        print("stills ok"); sys.exit(0)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", f"{out}/video_only.mp4"], stdin=subprocess.PIPE)
    for c in ctxs:
        n = int(round(c.dur * FPS))
        for i in range(n): p.stdin.write(frame(c, i / FPS, tp).convert("RGB").tobytes())
        print("scene", c.idx, c.kind, "done", flush=True)
    p.stdin.close()
    if p.wait(): sys.exit("ffmpeg failed")
