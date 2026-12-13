"""Vertical (1080x1920) 'must-know money tips' Shorts renderer — series '모르면 손해' (생활 돈 정보).
usage: python3 tools/money/render_tips.py SPEC.json TIMING.json OUT_DIR [--stills]
Normally called by make_tips.py. Writes OUT_DIR/video_only.mp4 (silent, 30fps) or OUT_DIR/stills/*.jpg, and OUT_DIR/thumb.jpg.

SPEC (see example_spec_tips.json):
  title, theme (coral|mint|sky|grape|sun|forest|night), brand, disclaimer, source
  hook:    {tag, l1, big, l3, chips[str] (item names, shown as numbered pills), lines[{say, cap}]}
  items:   [{emoji, title, big (highlight amount/date), sub (small text under big), bullets[str ≤3], where, lines[{say, cap}]}]  (3~8 items)
  summary: {head, lines[{say, cap}]}            -> checklist of item titles (checks tick in one by one)
  cta:     {top, l1, l2, lines[{say, cap}]}      -> share / subscribe card (the separate subscribe outro is appended later)
  thumb:   {tag, l1, big, l3}  (optional; default = hook)
Scene order: hook, item 1..N, summary, cta. Captions (cap) appear at the bottom per narration line.
"""
import json, math, os, subprocess, sys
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

THEMES = {  # bg top, bg bottom, accent, accent2, card, text-on-accent
    "coral":  ((40, 14, 30), (14, 8, 24), (255, 110, 90), (255, 205, 80), (255, 255, 255), (30, 10, 20)),
    "mint":   ((6, 34, 36), (6, 14, 24), (40, 220, 170), (255, 210, 90), (255, 255, 255), (6, 30, 30)),
    "sky":    ((10, 28, 64), (6, 10, 28), (70, 160, 255), (255, 210, 80), (255, 255, 255), (8, 20, 50)),
    "grape":  ((36, 14, 60), (12, 6, 28), (170, 110, 255), (255, 200, 90), (255, 255, 255), (24, 10, 44)),
    "sun":    ((52, 30, 6), (20, 10, 4), (255, 180, 40), (255, 100, 90), (255, 255, 255), (40, 22, 4)),
    "forest": ((10, 36, 20), (4, 14, 10), (110, 220, 110), (255, 210, 90), (255, 255, 255), (8, 30, 14)),
    "night":  ((18, 20, 44), (6, 6, 16), (255, 90, 120), (90, 200, 255), (255, 255, 255), (20, 10, 30)),
}
WHITE, GREY, DARK = (255, 255, 255), (190, 195, 215), (25, 25, 35)

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def ease_back(x):
    x = max(0.0, min(1.0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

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
        im = Image.new("RGBA", (b[2] - b[0] + 8, b[3] - b[1] + 8), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((4 - b[0], 4 - b[1]), txt, font=f, fill=col, stroke_width=stroke, stroke_fill=scol)
        return im
    return C(("t", txt, size, col, w, stroke, scol, maxw), mk)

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

def paste(cv, im, x, y, alpha=1.0, anchor="mm", scale=1.0):
    if alpha <= 0.01 or scale <= 0.01: return
    if abs(scale - 1) > 0.01: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if anchor == "mm": x -= im.width // 2; y -= im.height // 2
    elif anchor == "mt": x -= im.width // 2
    m = im.getchannel("A")
    if alpha < 0.99: m = m.point(lambda v: int(v * alpha))
    cv.paste(im, (int(x), int(y)), m)

def rbox(w, h, fill, r=36, outline=None, ow=0, glow=None):
    def mk():
        pad = 34 if glow else 0
        im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        if glow:
            g = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(g).rounded_rectangle([pad, pad, pad + w, pad + h], r, fill=glow)
            im.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
        ImageDraw.Draw(im).rounded_rectangle([pad, pad, pad + w - 1, pad + h - 1], r, fill=fill, outline=outline, width=ow)
        return im
    return C(("r", w, h, fill, r, outline, ow, glow), mk)

def wrap(txt, size, w, maxw):
    f = font(size, w); out = []; cur = ""
    for word in txt.split(" "):
        t = (cur + " " + word).strip()
        if f.getlength(t) <= maxw or not cur: cur = t
        else: out.append(cur); cur = word
    if cur: out.append(cur)
    return out

def make_bg(th, seed):
    top, bot = th[0], th[1]
    def mk():
        im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
        for y in range(H):
            k = y / H; d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.ellipse([-300, -200, 700, 800], fill=th[2] + (70,)); gd.ellipse([500, 1200, 1400, 2100], fill=th[3] + (45,))
        im = Image.alpha_composite(im.convert("RGBA"), g.filter(ImageFilter.GaussianBlur(160)))
        dots = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(dots)
        for x in range(30, W, 60):
            for y in range(30, H, 60): dd.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(255, 255, 255, 18))
        return Image.alpha_composite(im, dots).convert("RGB")
    return C(("bg", top, bot, seed), mk)

class Ctx:
    def __init__(s, spec, kind, data, idx, tm, before, total, n_items):
        s.spec, s.kind, s.d, s.idx, s.before, s.total, s.n_items = spec, kind, data, idx, before, total, n_items
        s.dur = tm["dur"]; s.st = [a for a, b in tm["lines"]]; s.en = [b for a, b in tm["lines"]]
        s.caps = [l.get("cap", l["say"]) for l in data["lines"]]
        s.th = THEMES.get(spec.get("theme", "coral"), THEMES["coral"]); s.acc, s.acc2 = s.th[2], s.th[3]

def caption(cv, c, li, lt):
    txt = c.caps[li]; lines = []
    for part in txt.split("\n"): lines += wrap(part, 54, "B", W - 160)
    lines = lines[:3]; k = ease(lt / 0.25)
    y0 = 1600
    for i, ln in enumerate(lines):
        im = text_img(ln, 54, WHITE, "B", stroke=8, scol=(0, 0, 0), maxw=W - 120)
        paste(cv, im, W // 2, y0 + i * 78 + (1 - k) * 20, k)

def header(cv, c, t):
    d = ImageDraw.Draw(cv, "RGBA")
    brand = c.spec.get("brand", "지금 뜨는 이야기")
    im = text_img(brand, 34, (255, 255, 255), "M"); bw = im.width + 60
    paste(cv, rbox(bw, 64, (0, 0, 0, 110), 32), W // 2, 120)
    paste(cv, im, W // 2, 120)
    p = (c.before + t) / c.total
    d.rounded_rectangle([60, 60, W - 60, 72], 6, fill=(255, 255, 255, 40))
    d.rounded_rectangle([60, 60, 60 + int((W - 120) * p), 72], 6, fill=c.acc2)

def li_at(c, t):
    li = 0
    for i, s in enumerate(c.st):
        if t >= s - 0.05: li = i
    return li

# ---------------- scenes ----------------
def d_hook(cv, c, t, li, still=False):
    h = c.d; acc, acc2 = c.acc, c.acc2
    k1 = ease(t / 0.35) if not still else 1
    tag = text_img(h.get("tag", ""), 46, c.th[5], "B")
    paste(cv, rbox(tag.width + 70, 84, acc + (255,), 42), W // 2, 330, k1); paste(cv, tag, W // 2, 330, k1)
    paste(cv, text_img(h.get("l1", ""), 92, WHITE, "B", stroke=6, maxw=W - 100), W // 2, 520, k1)
    kb = 1 if still else ease_back((t - 0.15) / 0.5)
    paste(cv, text_img(h.get("big", ""), 170, acc2, "B", stroke=10, maxw=W - 80), W // 2, 700, 1 if still else ease(t / 0.3), scale=max(0.01, kb))
    paste(cv, text_img(h.get("l3", ""), 110, WHITE, "B", stroke=8, maxw=W - 100), W // 2, 880, k1)
    chips = h.get("chips", [])
    for i, ch in enumerate(chips[:8]):
        ka = 1 if still else ease((t - 0.6 - i * 0.18) / 0.35)
        y = 1050 + i * 88; im = text_img(f"{i + 1}.  ???", 42, WHITE, "B")
        if li >= len(c.st) - 1 or still: im = text_img(f"{i + 1}.  ???", 42, WHITE, "B")
        paste(cv, rbox(560, 72, (255, 255, 255, 34), 36, outline=(255, 255, 255, 90), ow=2), W // 2, y, ka)
        paste(cv, im, W // 2, y, ka)

def d_item(cv, c, t, li, still=False):
    it = c.d; acc, acc2 = c.acc, c.acc2; n = c.idx
    k = 1 if still else ease(t / 0.4)
    # number badge + counter
    badge = rbox(150, 150, acc + (255,), 75, glow=acc + (120,))
    paste(cv, badge, 170, 300, k, scale=1 if still else max(0.01, ease_back(t / 0.45)))
    paste(cv, text_img(str(n), 92, c.th[5], "B"), 170, 296, k)
    paste(cv, text_img(f"{n} / {c.n_items}", 36, GREY, "M"), W - 150, 300, k)
    # emoji + title
    ke = 1 if still else ease_back((t - 0.1) / 0.5)
    paste(cv, emoji(it.get("emoji", "💰"), 200), W // 2, 520, 1, scale=max(0.01, ke))
    tl = wrap(it["title"], 80, "B", W - 140)[:2]
    for i, ln in enumerate(tl):
        paste(cv, text_img(ln, 80, WHITE, "B", stroke=6, maxw=W - 120), W // 2, 700 + i * 100, k)
    yb = 700 + len(tl) * 100 + 30
    # highlight card
    kb = 1 if still else ease((t - 0.35) / 0.45)
    cw, ch = 900, 230
    paste(cv, rbox(cw, ch, (255, 255, 255, 245), 44, glow=acc2 + (110,)), W // 2, yb + ch // 2, kb)
    paste(cv, text_img(it.get("big", ""), 96, acc if sum(acc) < 600 else DARK, "B", maxw=cw - 80), W // 2, yb + 85, kb)
    if it.get("sub"): paste(cv, text_img(it["sub"], 40, (90, 90, 110), "M", maxw=cw - 80), W // 2, yb + 175, kb)
    # bullets tick in by narration line
    yb2 = yb + ch + 70
    bl = it.get("bullets", [])[:3]
    for i, b in enumerate(bl):
        shown = still or li >= min(i, len(c.st) - 1) or t > c.st[min(i, len(c.st) - 1)]
        kk = 1 if still else ease((t - c.st[min(i, len(c.st) - 1)] - 0.2 * i) / 0.35)
        if not shown: continue
        y = yb2 + i * 100
        paste(cv, text_img("✓", 48, acc2, "B"), 130, y, kk)
        paste(cv, text_img(b, 44, WHITE, "M", maxw=W - 260), 175, y - 26, kk, anchor="lt")
    if it.get("where"):
        y = yb2 + len(bl) * 100 + 30
        kw = 1 if still else ease((t - c.st[-1]) / 0.4)
        im = text_img("📍 " + it["where"] if False else it["where"], 40, c.th[5], "B", maxw=W - 220)
        paste(cv, rbox(im.width + 70, 76, acc2 + (255,), 38), W // 2, y, kw); paste(cv, im, W // 2, y, kw)

def d_summary(cv, c, t, li, still=False):
    s = c.d; titles = s.get("titles", [])
    k = 1 if still else ease(t / 0.4)
    paste(cv, text_img(s.get("head", "캡처해 두세요!"), 84, c.acc2, "B", stroke=6, maxw=W - 100), W // 2, 330, k)
    n = len(titles); cw = 940; rowh = min(130, 900 // max(1, n)); top = 470
    paste(cv, rbox(cw, rowh * n + 60, (255, 255, 255, 245), 44), W // 2, top + (rowh * n + 60) // 2, k)
    for i, ti in enumerate(titles):
        y = top + 30 + i * rowh + rowh // 2
        tick = still or t > 0.4 + i * (max(0.3, (c.dur - 1.5) / max(1, n)))
        box = rbox(64, 64, (c.acc + (255,)) if tick else (220, 220, 230, 255), 14)
        paste(cv, box, W // 2 - cw // 2 + 80, y, k)
        if tick: paste(cv, text_img("✓", 48, WHITE, "B"), W // 2 - cw // 2 + 80, y - 2, k)
        paste(cv, text_img(f"{i + 1}. {ti}", 48, DARK, "B", maxw=cw - 190), W // 2 - cw // 2 + 135, y - 30, k, anchor="lt")

def d_cta(cv, c, t, li, still=False):
    s = c.d; k = 1 if still else ease(t / 0.4)
    paste(cv, text_img(s.get("top", ""), 70, WHITE, "B", stroke=6, maxw=W - 100), W // 2, 420, k)
    paste(cv, emoji("👨‍👩‍👧", 220) if False else emoji("💌", 220), W // 2, 650, k, scale=1 if still else max(0.01, ease_back(t / 0.5)))
    paste(cv, text_img(s.get("l1", ""), 64, c.acc2, "B", stroke=6, maxw=W - 100), W // 2, 870, k)
    paste(cv, text_img(s.get("l2", ""), 56, WHITE, "B", stroke=5, maxw=W - 100), W // 2, 960, k)
    kb = 1 if still else ease((t - 0.6) / 0.4)
    pulse = 1 + 0.04 * math.sin(t * 6)
    btn = rbox(560, 130, (255, 40, 60, 255), 65, glow=(255, 40, 60, 140))
    paste(cv, btn, W // 2, 1180, kb, scale=pulse); paste(cv, text_img("구독  🔔" if False else "구독하기", 60, WHITE, "B"), W // 2, 1178, kb, scale=pulse)
    disc = c.spec.get("disclaimer", "")
    if disc:
        for i, ln in enumerate(wrap(disc, 28, "R", W - 160)[:3]):
            paste(cv, text_img(ln, 28, GREY, "R"), W // 2, 1340 + i * 40, kb)

DRAW = {"hook": d_hook, "item": d_item, "summary": d_summary, "cta": d_cta}

def frame(c, t, bg, still=False):
    cv = bg.copy(); li = li_at(c, t)
    header(cv, c, t)
    DRAW[c.kind](cv, c, t, li, still)
    s, e = c.st[li], c.en[li]
    if still or (s - 0.05 <= t <= e + 0.4): caption(cv, c, li, (t - s) if not still else 1)
    if c.kind != "hook" and t < 0.25 and not still:
        a = 1 - t / 0.25; cv = Image.blend(cv, Image.new("RGB", (W, H), c.acc), a * 0.6)
    return cv

def scenes(spec):
    out = [("hook", spec["hook"])]
    for it in spec["items"]: out.append(("item", it))
    sm = dict(spec["summary"]); sm.setdefault("titles", [it.get("short", it["title"]) for it in spec["items"]]); out.append(("summary", sm))
    out.append(("cta", spec["cta"]))
    return out

def contexts(spec, timing):
    sc = scenes(spec); total = sum(timing[str(i)]["dur"] for i in range(len(sc))); res = []; before = 0; n = len(spec["items"])
    for i, (kind, data) in enumerate(sc):
        res.append(Ctx(spec, kind, data, i, timing[str(i)], before, total, n)); before += timing[str(i)]["dur"]
    return res

def thumb(spec, out):
    th = THEMES.get(spec.get("theme", "coral"), THEMES["coral"]); bg = make_bg(th, 0).copy()
    tb = dict(spec["hook"]); tb.update(spec.get("thumb", {})); tb["chips"] = []
    c = Ctx(spec, "hook", dict(tb, lines=[{"say": "x"}]), 0, {"dur": 1, "lines": [[0, 1]]}, 0, 1, len(spec["items"]))
    d_hook(bg, c, 1, 0, still=True)
    # item emojis row
    ems = [it.get("emoji", "💰") for it in spec["items"]][:6]
    for i, e in enumerate(ems):
        x = W // 2 + (i - (len(ems) - 1) / 2) * 150; paste(bg, emoji(e, 120), x, 1150)
    bg.convert("RGB").save(out, quality=90)

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8")); timing = json.load(open(sys.argv[2])); out = sys.argv[3]
    stills = "--stills" in sys.argv
    ctxs = contexts(spec, timing); th = ctxs[0].th; bg = make_bg(th, spec.get("seed", 1))
    thumb(spec, f"{out}/thumb.jpg")
    if stills:
        os.makedirs(f"{out}/stills", exist_ok=True)
        for c in ctxs:
            frame(c, c.dur - 0.2, bg).save(f"{out}/stills/{c.idx:02d}_{c.kind}.jpg", quality=85)
            if c.kind == "item": frame(c, c.st[0] + 0.6, bg).save(f"{out}/stills/{c.idx:02d}_{c.kind}_a.jpg", quality=85)
        print("stills ok"); sys.exit(0)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", f"{out}/video_only.mp4"], stdin=subprocess.PIPE)
    for c in ctxs:
        n = int(round(c.dur * FPS))
        for i in range(n): p.stdin.write(frame(c, i / FPS, bg).tobytes())
        print("scene", c.idx, c.kind, "done", flush=True)
    p.stdin.close()
    if p.wait(): sys.exit("ffmpeg failed")
