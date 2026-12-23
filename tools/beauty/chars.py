"""Original cute cosmetic characters for the comic Shorts ('지금 뜨는 이야기' 코믹 버전). Drawn in code, no images.

sprite(char, height, expr="normal", mouth=None, blink=False, pose="down", color=None, acc=None, outline=None, flip=False)
  -> RGBA PIL image (cached). Feet touch the bottom edge; the face looks at the viewer.
  char  : jar (크림통) | drop (물방울) | lipstick (립스틱) | tube (튜브) | puff (쿠션 퍼프) | bottle (스포이드 세럼) | soap (비누)
  expr  : normal | happy | shock | worry | think | proud | sparkle | wink | dizzy | angry | love
  mouth : None (expression's own) | 0 closed | 1 half open | 2 open   (lip-sync while talking)
  pose  : down | up (cheer) | wave | point (arm toward the far side) | think (hand to chin)
  color : palette name per character (see PALETTES), default = first
  acc   : None | glasses | bow | bowtie | headband
head_box(char, height) -> (x0, y0, x1, y1) of the face area inside the sprite (for chat avatars / FX anchors)
"""
import math
from PIL import Image, ImageDraw, ImageFilter

SS = 3                      # supersampling
DW, DH = 360, 440           # design space (1x); ground at y = 428
OL = (72, 42, 62)           # default outline (dark plum)
INK = (58, 36, 52)

PALETTES = {
    "jar": {"pink": ((255, 214, 228), (238, 112, 152)), "mint": ((204, 242, 228), (36, 168, 138)), "lilac": ((230, 218, 255), (138, 98, 228)),
            "peach": ((255, 226, 204), (242, 126, 88)), "sky": ((212, 232, 255), (66, 128, 230)), "cream": ((255, 241, 216), (196, 136, 86)),
            "berry": ((255, 196, 220), (186, 38, 108))},
    "drop": {"sky": ((176, 222, 255), (236, 248, 255)), "mint": ((168, 238, 214), (234, 255, 247)), "lilac": ((214, 198, 255), (244, 238, 255)),
             "pink": ((255, 196, 220), (255, 240, 246))},
    "lipstick": {"rose": ((232, 70, 112), (242, 198, 118)), "coral": ((250, 112, 92), (236, 204, 150)), "berry": ((176, 36, 92), (226, 226, 236)),
                 "pink": ((246, 132, 172), (244, 210, 140))},
    "tube": {"sky": ((92, 150, 240), (255, 196, 60)), "mint": ((40, 176, 146), (255, 150, 120)), "pink": ((240, 104, 150), (255, 200, 90)),
             "lilac": ((140, 104, 230), (255, 170, 200))},
    "puff": {"peach": ((255, 226, 206), (242, 112, 140)), "beige": ((246, 222, 196), (150, 110, 220)), "pink": ((255, 214, 226), (90, 160, 230))},
    "bottle": {"amber": ((255, 196, 160), (120, 72, 96)), "blue": ((190, 224, 255), (70, 110, 200)), "lilac": ((226, 208, 255), (150, 90, 200)),
               "pink": ((255, 204, 222), (210, 70, 120))},
    "soap": {"mint": ((196, 240, 226), (110, 190, 255)), "pink": ((255, 216, 232), (255, 150, 190)), "lilac": ((228, 216, 255), (160, 130, 240)),
             "lemon": ((255, 242, 186), (255, 180, 80))},
}
NAMES_KO = {"jar": "크림통", "drop": "물방울", "lipstick": "립스틱", "tube": "튜브", "puff": "퍼프", "bottle": "세럼병", "soap": "비누"}

def _mix(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
def _shade(c, k): return _mix(c, (40, 20, 40), k)
def _tint(c, k): return _mix(c, (255, 255, 255), k)
def P(v): return int(round(v * SS))
def B(box): return [P(v) for v in box]

# ---------- per character geometry (1x design space) ----------
# face: (cx, cy, scale); shoulders: (lx, ly, rx, ry); top: y of the head top (accessories)
GEO = {
    "jar":      dict(face=(180, 312, 1.0), sh=(80, 300, 280, 300), top=122, feet=(140, 220), body=(70, 290)),
    "drop":     dict(face=(180, 328, 1.0), sh=(76, 318, 284, 318), top=100, feet=(146, 214), body=(68, 292)),
    "lipstick": dict(face=(180, 336, 0.92), sh=(96, 320, 264, 320), top=78, feet=(146, 214), body=(95, 265)),
    "tube":     dict(face=(180, 238, 0.95), sh=(98, 250, 262, 250), top=128, feet=(152, 208), body=(90, 270)),
    "puff":     dict(face=(180, 316, 1.0), sh=(62, 318, 298, 318), top=170, feet=(146, 214), body=(52, 308)),
    "bottle":   dict(face=(180, 316, 0.95), sh=(96, 300, 264, 300), top=92, feet=(146, 214), body=(95, 265)),
    "soap":     dict(face=(180, 326, 1.0), sh=(64, 330, 296, 330), top=200, feet=(140, 220), body=(58, 302)),
}

def _grad(size, c1, c2):
    w, h = size; g = Image.new("RGB", (1, 256))
    for y in range(256): g.putpixel((0, y), _mix(c1, c2, y / 255))
    return g.resize((w, h), Image.BILINEAR)

class Canvas:
    def __init__(s):
        s.im = Image.new("RGBA", (DW * SS, DH * SS), (0, 0, 0, 0)); s.sil = Image.new("L", s.im.size, 0)
    def part(s, draw_fn, fill, grad=None, outline=OL, ow=4, add_sil=True):
        """draw_fn(ImageDraw, fill) draws a shape; fills with colour (or vertical gradient grad=(top,bottom))."""
        m = Image.new("L", s.im.size, 0); draw_fn(ImageDraw.Draw(m), 255)
        if add_sil: s.sil.paste(255, (0, 0), m)
        if grad:
            g = _grad(s.im.size, *grad).convert("RGBA"); g.putalpha(m); s.im.alpha_composite(g)
        else:
            s.im.paste(Image.new("RGBA", s.im.size, fill + (255,)), (0, 0), m)
        if outline and ow:
            # thin inner outline: mask minus a blurred-and-thresholded (eroded) copy of itself
            from PIL import ImageChops
            bb = m.getbbox()
            if bb:
                pad = P(ow) * 2; box = (max(0, bb[0] - pad), max(0, bb[1] - pad), min(m.width, bb[2] + pad), min(m.height, bb[3] + pad))
                mc = m.crop(box); inner = mc.filter(ImageFilter.GaussianBlur(P(ow) * 0.5)).point(lambda v: 255 if v > 250 else 0)
                ring = ImageChops.subtract(mc, inner)
                layer = Image.new("RGBA", mc.size, outline + (255,)); layer.putalpha(ring); s.im.alpha_composite(layer, (box[0], box[1]))
        return m
    def finish(s, outline=OL, ow=6.5, sticker=0):
        """thick outer outline around the whole silhouette (+ optional white sticker border)."""
        r = P(ow)
        def grow(mask, rad):
            g = mask.filter(ImageFilter.GaussianBlur(rad * 0.55)); return g.point(lambda v: 255 if v > 18 else int(v * 255 / 18))
        out = Image.new("RGBA", s.im.size, (0, 0, 0, 0))
        if sticker:
            st = grow(s.sil, P(sticker) + r); lay = Image.new("RGBA", s.im.size, (255, 255, 255, 255)); lay.putalpha(st); out.alpha_composite(lay)
        ol = grow(s.sil, r); lay = Image.new("RGBA", s.im.size, outline + (255,)); lay.putalpha(ol); out.alpha_composite(lay)
        out.alpha_composite(s.im)
        return out

def _limb(cv, p0, p1, col, w=24):
    def fn(d, f):
        d.line([P(p0[0]), P(p0[1]), P(p1[0]), P(p1[1])], fill=f, width=P(w))
        for (x, y), rr in ((p0, w / 2), (p1, w / 2 + 3)):
            d.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=f)
    cv.part(fn, col, ow=0)

def _arms(cv, g, pose, col, front=False):
    """front=False: both arms behind the body (except the 'think' hand); front=True: only the 'think' hand, drawn over the body."""
    lx, ly, rx, ry = g["sh"]
    if front:
        if pose == "think":
            fx, fy = g["face"][0] + 34, g["face"][1] + 58
            def fn(d, f):
                w = 24; d.line([P(rx - 6), P(ry + 20), P(fx), P(fy)], fill=f, width=P(w))
                for (x, y), rr in (((rx - 6, ry + 20), w / 2), ((fx, fy), w / 2 + 4)): d.ellipse([P(x - rr), P(y - rr), P(x + rr), P(y + rr)], fill=f)
            cv.part(fn, col, ow=4)
        return
    if pose == "up": L, R = (lx - 46, ly - 78), (rx + 46, ry - 78)
    elif pose == "wave": L, R = (lx - 30, ly + 42), (rx + 52, ry - 84)
    elif pose == "point": L, R = (lx - 30, ly + 42), (rx + 70, ry - 58)
    elif pose == "think": L, R = (lx - 30, ly + 42), None
    elif pose == "hips": L, R = (lx - 16, ly + 52), (rx + 16, ry + 52)
    else: L, R = (lx - 30, ly + 44), (rx + 30, ry + 44)
    _limb(cv, (lx + 14, ly), L, col)
    if R: _limb(cv, (rx - 14, ry), R, col)

def _feet(cv, g, col):
    a, b = g["feet"]
    for x in (a, b):
        cv.part(lambda d, f, x=x: d.ellipse(B([x - 26, 404, x + 26, 430]), fill=f), col, ow=3)

# ---------- bodies ----------
def body_jar(cv, pal):
    base, lid = pal
    cv.part(lambda d, f: d.rounded_rectangle(B([70, 212, 290, 412]), P(64), fill=f), None, grad=(_tint(base, 0.35), _shade(base, 0.06)))
    cv.part(lambda d, f: d.ellipse(B([138, 112, 222, 170]), fill=f), (255, 252, 246), ow=3)                      # cream dollop
    cv.part(lambda d, f: d.arc(B([150, 124, 206, 158]), 200, 340, fill=f, width=P(5)), (238, 228, 222), ow=0, add_sil=False)
    cv.part(lambda d, f: d.rounded_rectangle(B([58, 150, 302, 228]), P(32), fill=f), None, grad=(_tint(lid, 0.18), _shade(lid, 0.08)))
    cv.part(lambda d, f: d.rounded_rectangle(B([84, 164, 170, 180]), P(8), fill=f), (255, 255, 255), ow=0, add_sil=False)
    # label band
    cv.part(lambda d, f: d.rounded_rectangle(B([70, 372, 290, 386]), P(6), fill=f), _tint(lid, 0.45), ow=0, add_sil=False)

def body_drop(cv, pal):
    c1, c2 = pal; cx, cy, r, ty = 180, 318, 112, 104
    d0 = cy - ty; beta = math.acos(r / d0)
    a0 = -math.pi / 2 + beta; a1 = -math.pi / 2 - beta + 2 * math.pi
    pts = [(cx, ty)] + [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in [a0 + (a1 - a0) * i / 60 for i in range(61)]]
    cv.part(lambda d, f: d.polygon([(P(x), P(y)) for x, y in pts], fill=f), None, grad=(c2, c1))
    cv.part(lambda d, f: d.ellipse(B([112, 214, 146, 262]), fill=f), (255, 255, 255), ow=0, add_sil=False)
    cv.part(lambda d, f: d.ellipse(B([150, 200, 166, 216]), fill=f), (255, 255, 255), ow=0, add_sil=False)

def body_lipstick(cv, pal):
    bullet, case = pal
    cv.part(lambda d, f: d.polygon([(P(126), P(212)), (P(126), P(128)), (P(234), P(84)), (P(234), P(212))], fill=f), None,
            grad=(_tint(bullet, 0.15), _shade(bullet, 0.1)))
    cv.part(lambda d, f: d.polygon([(P(140), P(200)), (P(140), P(136)), (P(156), P(130)), (P(156), P(200))], fill=f), _tint(bullet, 0.45), ow=0, add_sil=False)
    cv.part(lambda d, f: d.rounded_rectangle(B([112, 200, 248, 262]), P(10), fill=f), None, grad=(_tint(case, 0.4), case))
    cv.part(lambda d, f: d.rounded_rectangle(B([94, 252, 266, 412]), P(30), fill=f), None, grad=(_tint(case, 0.3), _shade(case, 0.12)))
    cv.part(lambda d, f: d.rounded_rectangle(B([94, 286, 266, 296]), P(4), fill=f), _shade(case, 0.18), ow=0, add_sil=False)
    cv.part(lambda d, f: d.rounded_rectangle(B([108, 304, 120, 392]), P(6), fill=f), _tint(case, 0.6), ow=0, add_sil=False)

def body_tube(cv, pal):
    cap, label = pal; white = (252, 252, 255)
    cv.part(lambda d, f: d.rounded_rectangle(B([124, 360, 236, 414]), P(18), fill=f), None, grad=(_tint(cap, 0.2), _shade(cap, 0.1)))
    cv.part(lambda d, f: d.polygon([(P(132), P(368)), (P(228), P(368)), (P(274), P(156)), (P(86), P(156))], fill=f), None, grad=(white, (232, 236, 246)))
    cv.part(lambda d, f: d.rounded_rectangle(B([80, 130, 280, 164]), P(8), fill=f), (240, 242, 250), ow=3)
    for x in range(98, 270, 14):
        cv.part(lambda d, f, x=x: d.line([P(x), P(136), P(x), P(158)], fill=f, width=P(3)), (200, 204, 220), ow=0, add_sil=False)
    cv.part(lambda d, f: d.polygon([(P(114), P(292)), (P(246), P(292)), (P(238), P(330)), (P(122), P(330))], fill=f), cap, ow=0, add_sil=False)
    cv.part(lambda d, f: d.ellipse(B([168, 299, 192, 323]), fill=f), label, ow=0, add_sil=False)

def body_puff(cv, pal):
    base, rib = pal
    def fn(d, f):
        d.ellipse(B([60, 222, 300, 402]), fill=f)
        for i in range(26):
            a = 2 * math.pi * i / 26; x = 180 + 120 * math.cos(a); y = 312 + 90 * math.sin(a)
            d.ellipse(B([x - 17, y - 17, x + 17, y + 17]), fill=f)
    cv.part(fn, None, grad=(_tint(base, 0.4), _shade(base, 0.05)))
    cv.part(lambda d, f: d.ellipse(B([100, 250, 260, 372]), fill=f), _tint(base, 0.25), ow=0, add_sil=False)
    cv.part(lambda d, f: d.rounded_rectangle(B([112, 196, 248, 232]), P(16), fill=f), None, grad=(_tint(rib, 0.2), _shade(rib, 0.08)))
    # little bow on the strap
    cv.part(lambda d, f: d.polygon([(P(250), P(214)), (P(286), P(190)), (P(290), P(238))], fill=f), rib, ow=3)
    cv.part(lambda d, f: d.polygon([(P(250), P(214)), (P(222), P(188)), (P(220), P(240))], fill=f), rib, ow=3)
    cv.part(lambda d, f: d.ellipse(B([240, 204, 260, 224]), fill=f), _shade(rib, 0.15), ow=3)

def body_bottle(cv, pal):
    glass, bulb = pal
    cv.part(lambda d, f: d.ellipse(B([140, 82, 220, 150]), fill=f), None, grad=(_tint(bulb, 0.2), bulb))
    cv.part(lambda d, f: d.rounded_rectangle(B([148, 120, 212, 186]), P(10), fill=f), bulb, ow=3)
    cv.part(lambda d, f: d.rounded_rectangle(B([132, 176, 228, 222]), P(12), fill=f), None, grad=((246, 246, 252), (196, 198, 214)))
    cv.part(lambda d, f: d.rounded_rectangle(B([94, 212, 266, 412]), P(44), fill=f), None, grad=(_tint(glass, 0.45), glass))
    cv.part(lambda d, f: d.rounded_rectangle(B([100, 318, 260, 406]), P(38), fill=f), _shade(glass, 0.06), ow=0, add_sil=False)
    cv.part(lambda d, f: d.rounded_rectangle(B([112, 236, 128, 300]), P(8), fill=f), (255, 255, 255), ow=0, add_sil=False)

def body_soap(cv, pal):
    base, bub = pal
    cv.part(lambda d, f: d.rounded_rectangle(B([58, 236, 302, 410]), P(78), fill=f), None, grad=(_tint(base, 0.4), _shade(base, 0.05)))
    cv.part(lambda d, f: d.rounded_rectangle(B([92, 250, 268, 270]), P(10), fill=f), (255, 255, 255), ow=0, add_sil=False)
    for (x, y, r) in ((92, 214, 22), (132, 186, 15), (252, 206, 26), (214, 176, 12), (290, 176, 10)):
        cv.part(lambda d, f, x=x, y=y, r=r: d.ellipse(B([x - r, y - r, x + r, y + r]), fill=f), _tint(bub, 0.72), ow=3)
        cv.part(lambda d, f, x=x, y=y, r=r: d.ellipse(B([x - r * 0.55, y - r * 0.6, x - r * 0.15, y - r * 0.2]), fill=f), (255, 255, 255), ow=0, add_sil=False)

BODIES = {"jar": body_jar, "drop": body_drop, "lipstick": body_lipstick, "tube": body_tube, "puff": body_puff, "bottle": body_bottle, "soap": body_soap}

def limb_color(char, pal):
    if char in ("jar", "puff", "soap"): return _shade(pal[0], 0.1)
    if char == "drop": return _shade(pal[0], 0.05)
    if char == "lipstick": return _shade(pal[1], 0.05)
    if char == "tube": return (236, 238, 248)
    if char == "bottle": return _shade(pal[0], 0.08)
    return pal[0]

# ---------- face ----------
EXPR = {  # eyes, brows, mouth
    "normal": ("normal", None, "smile"), "happy": ("happy", None, "grin"), "shock": ("shock", "up", "o"),
    "worry": ("normal", "worry", "wavy"), "think": ("look", "one", "flat"), "proud": ("happy", None, "smile"),
    "sparkle": ("sparkle", None, "grin"), "wink": ("wink", None, "grin"), "dizzy": ("dizzy", None, "wavy"),
    "angry": ("normal", "angry", "flat"), "love": ("heart", None, "grin"),
}

def _eye(d, ex, ey, kind, s, left=True):
    ink = INK + (255,); w = 4.5 * s
    if kind in ("normal", "look", "sparkle"):
        rw, rh = 14 * s, 19 * s
        if kind == "sparkle": rw, rh = 16 * s, 21 * s
        d.ellipse(B([ex - rw, ey - rh, ex + rw, ey + rh]), fill=ink)
        ox, oy = (-5 * s, -8 * s) if kind != "look" else (2 * s, -11 * s)
        d.ellipse(B([ex + ox - 6.5 * s, ey + oy - 6.5 * s, ex + ox + 6.5 * s, ey + oy + 6.5 * s]), fill=(255, 255, 255, 255))
        d.ellipse(B([ex + 5 * s - 3 * s, ey + 8 * s - 3 * s, ex + 5 * s + 3 * s, ey + 8 * s + 3 * s]), fill=(255, 255, 255, 235))
        if kind == "sparkle":
            cx, cy, r = ex - 7 * s, ey - 9 * s, 5 * s
            d.polygon([(P(cx), P(cy - r * 2)), (P(cx + r * 0.5), P(cy - r * 0.5)), (P(cx + r * 2), P(cy)), (P(cx + r * 0.5), P(cy + r * 0.5)),
                       (P(cx), P(cy + r * 2)), (P(cx - r * 0.5), P(cy + r * 0.5)), (P(cx - r * 2), P(cy)), (P(cx - r * 0.5), P(cy - r * 0.5))], fill=(255, 255, 255, 255))
    elif kind == "blink":
        d.arc(B([ex - 15 * s, ey - 4 * s, ex + 15 * s, ey + 10 * s]), 10, 170, fill=ink, width=P(w))
    elif kind == "happy":
        d.arc(B([ex - 16 * s, ey - 8 * s, ex + 16 * s, ey + 20 * s]), 200, 340, fill=ink, width=P(w + 0.5))
    elif kind == "shock":
        d.ellipse(B([ex - 19 * s, ey - 19 * s, ex + 19 * s, ey + 19 * s]), fill=(255, 255, 255, 255), outline=ink, width=P(4 * s))
        d.ellipse(B([ex - 5.5 * s, ey - 5.5 * s, ex + 5.5 * s, ey + 5.5 * s]), fill=ink)
    elif kind == "dizzy":
        pts = []
        for i in range(60):
            a = i / 60 * 2.6 * 2 * math.pi; r = 2 + 15 * s * i / 60
            pts.append((P(ex + r * math.cos(a)), P(ey + r * math.sin(a))))
        d.line(pts, fill=ink, width=P(3.5 * s))
    elif kind == "heart":
        hs = 17 * s; col = (240, 60, 110, 255)
        d.ellipse(B([ex - hs, ey - hs * 0.8, ex, ey + hs * 0.2]), fill=col); d.ellipse(B([ex, ey - hs * 0.8, ex + hs, ey + hs * 0.2]), fill=col)
        d.polygon([(P(ex - hs * 0.98), P(ey - hs * 0.2)), (P(ex + hs * 0.98), P(ey - hs * 0.2)), (P(ex), P(ey + hs * 1.05))], fill=col)
        d.ellipse(B([ex - hs * 0.62, ey - hs * 0.55, ex - hs * 0.3, ey - hs * 0.25]), fill=(255, 255, 255, 230))

def face(cv, g, expr, mouth, blink):
    cx, cy, s = g["face"]; eyes, brows, m0 = EXPR.get(expr, EXPR["normal"])
    d = ImageDraw.Draw(cv.im); ink = INK + (255,)
    lx, rx, ey = cx - 44 * s, cx + 44 * s, cy - 8 * s
    # blush
    bl = Image.new("RGBA", cv.im.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
    for x in (cx - 72 * s, cx + 72 * s):
        bd.ellipse(B([x - 19 * s, cy + 10 * s, x + 19 * s, cy + 26 * s]), fill=(255, 116, 150, 150))
    cv.im.alpha_composite(bl.filter(ImageFilter.GaussianBlur(P(1.6))))
    if blink and eyes in ("normal", "look", "sparkle", "shock"): eyes = "blink"
    if eyes == "wink":
        _eye(d, lx, ey, "normal", s); _eye(d, rx, ey, "happy", s)
    else:
        _eye(d, lx, ey, eyes, s); _eye(d, rx, ey, eyes, s, left=False)
    bw = P(4.2 * s)
    if brows == "up":
        for x in (lx, rx): d.arc(B([x - 16 * s, ey - 46 * s, x + 16 * s, ey - 24 * s]), 200, 340, fill=ink, width=bw)
    elif brows == "worry":
        d.line([P(lx - 16 * s), P(ey - 26 * s), P(lx + 12 * s), P(ey - 36 * s)], fill=ink, width=bw)
        d.line([P(rx + 16 * s), P(ey - 26 * s), P(rx - 12 * s), P(ey - 36 * s)], fill=ink, width=bw)
    elif brows == "angry":
        d.line([P(lx - 16 * s), P(ey - 38 * s), P(lx + 12 * s), P(ey - 27 * s)], fill=ink, width=bw)
        d.line([P(rx + 16 * s), P(ey - 38 * s), P(rx - 12 * s), P(ey - 27 * s)], fill=ink, width=bw)
    elif brows == "one":
        d.arc(B([rx - 16 * s, ey - 46 * s, rx + 16 * s, ey - 26 * s]), 200, 340, fill=ink, width=bw)
    # mouth
    my = cy + 30 * s; kind = m0
    if mouth is not None: kind = {0: (m0 if m0 in ("smile", "flat", "wavy", "o") else "smile"), 1: "open_s", 2: "open_l"}[mouth]
    red = (178, 52, 78, 255); pink = (255, 140, 160, 255)
    if kind == "smile":
        d.arc(B([cx - 14 * s, my - 16 * s, cx + 14 * s, my + 6 * s]), 20, 160, fill=ink, width=P(4.2 * s))
    elif kind == "grin":
        d.chord(B([cx - 18 * s, my - 18 * s, cx + 18 * s, my + 16 * s]), 0, 180, fill=red, outline=ink, width=P(3.6 * s))
        d.chord(B([cx - 10 * s, my + 2 * s, cx + 10 * s, my + 16 * s]), 0, 180, fill=pink)
    elif kind == "open_s":
        d.ellipse(B([cx - 11 * s, my - 10 * s, cx + 11 * s, my + 10 * s]), fill=red, outline=ink, width=P(3.4 * s))
        d.chord(B([cx - 7 * s, my, cx + 7 * s, my + 9 * s]), 0, 180, fill=pink)
    elif kind == "open_l":
        d.ellipse(B([cx - 16 * s, my - 14 * s, cx + 16 * s, my + 17 * s]), fill=red, outline=ink, width=P(3.6 * s))
        d.chord(B([cx - 10 * s, my + 2 * s, cx + 10 * s, my + 15 * s]), 0, 180, fill=pink)
    elif kind == "o":
        d.ellipse(B([cx - 9 * s, my - 8 * s, cx + 9 * s, my + 12 * s]), fill=red, outline=ink, width=P(3.4 * s))
    elif kind == "flat":
        d.line([P(cx - 12 * s), P(my), P(cx + 12 * s), P(my)], fill=ink, width=P(4.2 * s))
    elif kind == "wavy":
        pts = [(P(cx - 18 * s + i * 3 * s), P(my + 3 * s * math.sin(i * 1.05))) for i in range(13)]
        d.line(pts, fill=ink, width=P(3.8 * s))

def accessory(cv, char, g, acc, pal):
    if not acc: return
    cx, cy, s = g["face"]; d = ImageDraw.Draw(cv.im); ink = INK + (255,)
    if acc == "glasses":
        ey = cy - 8 * s
        for x in (cx - 44 * s, cx + 44 * s):
            d.ellipse(B([x - 27 * s, ey - 27 * s, x + 27 * s, ey + 27 * s]), outline=ink, width=P(4.2 * s))
            d.arc(B([x - 20 * s, ey - 20 * s, x + 20 * s, ey + 20 * s]), 200, 250, fill=(255, 255, 255, 200), width=P(3 * s))
        d.line([P(cx - 17 * s), P(ey - 4 * s), P(cx + 17 * s), P(ey - 4 * s)], fill=ink, width=P(4 * s))
    elif acc == "bow":
        top = g["top"]; x, y = 236, top + 14; col = (255, 110, 150)
        cv.part(lambda dd, f: dd.polygon([(P(x), P(y)), (P(x + 44), P(y - 26)), (P(x + 46), P(y + 26))], fill=f), col, ow=3)
        cv.part(lambda dd, f: dd.polygon([(P(x), P(y)), (P(x - 44), P(y - 26)), (P(x - 46), P(y + 26))], fill=f), col, ow=3)
        cv.part(lambda dd, f: dd.ellipse(B([x - 13, y - 13, x + 13, y + 13]), fill=f), _shade(col, 0.15), ow=3)
    elif acc == "bowtie":
        y = cy + 72 * s; col = (60, 60, 90)
        cv.part(lambda dd, f: dd.polygon([(P(cx), P(y)), (P(cx - 36), P(y - 18)), (P(cx - 36), P(y + 18))], fill=f), col, ow=2, add_sil=False)
        cv.part(lambda dd, f: dd.polygon([(P(cx), P(y)), (P(cx + 36), P(y - 18)), (P(cx + 36), P(y + 18))], fill=f), col, ow=2, add_sil=False)
        cv.part(lambda dd, f: dd.ellipse(B([cx - 9, y - 9, cx + 9, y + 9]), fill=f), (90, 90, 130), ow=0, add_sil=False)
    elif acc == "headband":
        top = g["top"]; col = (255, 150, 180)
        cv.part(lambda dd, f: dd.arc(B([100, top - 6, 260, top + 90]), 190, 350, fill=f, width=P(14)), col, ow=0)
        for x in (128, 232):
            cv.part(lambda dd, f, x=x: dd.ellipse(B([x - 20, top - 22, x + 20, top + 16]), fill=f), col, ow=3)

_cache = {}
def sprite(char, height, expr="normal", mouth=None, blink=False, pose="down", color=None, acc=None, outline=None, flip=False, sticker=0):
    key = (char, height, expr, mouth, blink, pose, color, acc, outline, flip, sticker)
    if key in _cache: return _cache[key]
    pals = PALETTES[char]; pal = pals.get(color) or next(iter(pals.values())); g = GEO[char]
    cv = Canvas()
    _arms(cv, g, pose, limb_color(char, pal))
    _feet(cv, g, _shade(limb_color(char, pal), 0.06))
    BODIES[char](cv, pal)
    face(cv, g, expr, mouth, blink)
    accessory(cv, char, g, acc, pal)
    _arms(cv, g, pose, limb_color(char, pal), front=True)
    im = cv.finish(outline or OL, sticker=sticker)
    bb = im.getbbox(); im = im.crop((bb[0], bb[1], bb[2], DH * SS))
    h = height; w = max(1, int(im.width * h / im.height))
    im = im.resize((w, h), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    # anchors for FX (in output pixels): head top, face centre
    sc = h / (DH * SS - bb[1])
    im.info = dict(face=((P(g["face"][0]) - bb[0]) * sc, (P(g["face"][1]) - bb[1]) * sc), top=(P(g["top"]) - bb[1]) * sc)
    if flip: im.info["face"] = (w - im.info["face"][0], im.info["face"][1])
    if len(_cache) > 900: _cache.clear()
    _cache[key] = im
    return im

def avatar(char, size, color=None, expr="normal", acc=None):
    """circular head crop for chat avatars"""
    key = ("av", char, size, color, expr, acc)
    if key in _cache: return _cache[key]
    sp = sprite(char, int(size * 2.1), expr, color=color, acc=acc)
    fx, fy = sp.info["face"]; r = size * 0.62
    crop = sp.crop((int(fx - r), int(fy - r * 1.05), int(fx + r), int(fy + r * 0.95))).resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size * 3, size * 3), 0); ImageDraw.Draw(m).ellipse([0, 0, size * 3 - 1, size * 3 - 1], fill=255); m = m.resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    pals = PALETTES[char]; pal = pals.get(color) or next(iter(pals.values()))
    bgc = _tint(pal[0] if char not in ("lipstick", "tube") else pal[1], 0.7)
    bg = Image.new("RGBA", (size, size), bgc + (255,)); out.paste(bg, (0, 0), m)
    out.alpha_composite(Image.composite(crop, Image.new("RGBA", (size, size), (0, 0, 0, 0)), m))
    _cache[key] = out
    return out

if __name__ == "__main__":
    import sys
    chars = list(BODIES); exprs = ["normal", "happy", "shock", "worry", "think", "sparkle", "wink", "dizzy", "angry", "love"]
    H = 300; sheet = Image.new("RGB", (len(exprs) * 250 + 40, len(chars) * (H + 40) + 40), (250, 244, 248))
    for i, ch in enumerate(chars):
        for j, ex in enumerate(exprs):
            pose = ["down", "up", "wave", "point", "think", "down", "wave", "down", "hips", "up"][j]
            sp = sprite(ch, H, ex, pose=pose, acc="glasses" if (i == 0 and j == 0) else None, mouth=(2 if j == 5 else None))
            sheet.paste(sp, (20 + j * 250 + (250 - sp.width) // 2, 20 + i * (H + 40)), sp)
    sheet.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/chars.png")
