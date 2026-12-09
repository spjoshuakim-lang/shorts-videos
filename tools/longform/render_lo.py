"""Long-form 16:9 OUTLOOK video renderer ('2027년/다음 달 주식 전망' series).
usage: python3 tools/longform/render_lo.py SPEC.json TIMING.json OUT_DIR [scene_id ...]
       python3 tools/longform/render_lo.py SPEC.json TIMING.json OUT_DIR --stills   (preview frames only)
Normally called by make_lo.py. Writes OUT_DIR/scenes/<id>.mp4 (1920x1080 30fps, silent).

SPEC (see example_spec_lo.json):
  title, theme (navy|sunset|emerald|royal|plum|teal|graphite), brand, basis, disclaimer, blog,
  scenes: [{id, type, title (section title, '' for hook/outro), data{...}, lines:[{say, cap}]}]
Scene types and their data (every element may carry "at": line index when it appears; default = spread over lines):
  hook        cards[{big, sub, tone}] (≤3, pop during line 0), headline, headline2, tag, chips[str] (≤8, shown from chips_at)
              head_at (line where the title screen replaces the cards, default 2), chips_at (default last-1)
  cards       cards[{title, sub, tone}] (≤6, auto grid)
  line_chart  points[{x, v, label?}] (connected, drawn left→right), callouts[{i, text, tone, at}], unit, side{title, sub, tone, at}
  range_bars  rows[{name, lo, hi, tone, at}], band{lo, hi, label, at}, marker{v, label, at}, min, max, step
  bars        rows[{name, value, label, tone, at}] (horizontal, negative allowed), unit
  flow        steps[{text, tone, at}] (≤5 boxes with arrows), quote{text, at}
  timeline    events[{date, title, sub, stars, tone, at}] (≤6)
  pros_cons   pros[{text, at}], cons[{text, at}], pros_title, cons_title
  checklist   items[{text, at}] (≤7), head
  big_number  value, decimals, prefix, suffix, label, sub, tone, bullets[{text, at}]
  outro       vs[a, b] (question cards), next (teaser text) — comments prompt, blog card and animated subscribe
              button are built in (line 0-1 vs/comment, 2 blog, 3+ subscribe)
lang: "ko" (default) | "en" (English built-in labels + western colours: up green, down red); ui{key: text} overrides labels (see UI_KO)
tone: up (red, KR convention; green when lang=en), down (blue; red when lang=en), gold, mint, purple, orange, pink, accent (theme colour)
"""
import json, math, os, random, subprocess, sys
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
FD = '/usr/share/fonts/opentype/noto/'

@lru_cache(None)
def F(size, w='Bold'):
    return ImageFont.truetype(FD + f'NotoSansCJK-{w}.ttc', size, index=1)

WHITE = (255, 255, 255); GREY = (170, 182, 210)
RED = (255, 76, 92); BLUE = (64, 150, 255); GOLD = (255, 205, 60)
MINT = (40, 220, 170); PURP = (165, 110, 255); ORANGE = (255, 150, 60); PINK = (255, 110, 160)
THEMES = {  # bg top, bg mid, glow1, accents cycle per section
    'navy': ((9, 16, 38), (18, 32, 70), (60, 90, 255), [GOLD, RED, PURP, MINT, BLUE, ORANGE, PINK]),
    'sunset': ((34, 12, 30), (70, 24, 48), (255, 110, 60), [ORANGE, PINK, GOLD, (255, 90, 90), PURP, MINT]),
    'emerald': ((6, 26, 24), (10, 52, 46), (40, 220, 170), [MINT, GOLD, (90, 200, 255), ORANGE, PINK, PURP]),
    'royal': ((18, 10, 44), (40, 22, 92), (150, 90, 255), [PURP, GOLD, PINK, MINT, BLUE, ORANGE]),
    'plum': ((30, 8, 34), (64, 18, 70), (255, 80, 170), [PINK, GOLD, PURP, MINT, ORANGE, BLUE]),
    'teal': ((4, 22, 36), (8, 50, 70), (0, 200, 230), [(0, 210, 230), GOLD, PINK, MINT, ORANGE, PURP]),
    'graphite': ((14, 15, 20), (34, 36, 46), (255, 190, 60), [GOLD, (90, 200, 255), RED, MINT, PURP, ORANGE]),
}
TONE = {'up': RED, 'down': BLUE, 'gold': GOLD, 'mint': MINT, 'purple': PURP, 'orange': ORANGE, 'pink': PINK, 'white': WHITE}

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def ease_back(x):
    x = max(0.0, min(1.0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

_cache = {}
def C(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

def text_img(txt, size, col=WHITE, w='Bold', stroke=0, scol=(0, 0, 0), maxw=None):
    def mk(size=size):
        while maxw and size > 18 and F(size, w).getlength(txt) > maxw: size -= 2
        f = F(size, w); b = f.getbbox(txt, stroke_width=stroke)
        im = Image.new('RGBA', (b[2] - b[0] + 4, b[3] - b[1] + 4), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((2 - b[0], 2 - b[1]), txt, font=f, fill=col, stroke_width=stroke, stroke_fill=scol)
        return im
    return C(('t', txt, size, col, w, stroke, scol, maxw), mk)

def blit(cv, im, x, y, alpha=1.0, anchor='lt'):
    if alpha <= 0.01: return
    if anchor == 'mm': x -= im.width // 2; y -= im.height // 2
    elif anchor == 'mt': x -= im.width // 2
    m = im.getchannel('A')
    if alpha < 0.99: m = m.point(lambda v: int(v * alpha))
    cv.paste(im, (int(x), int(y)), m)

def scaled(im, s):
    if abs(s - 1) < 0.01: return im
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)

UI_KO = {'pros': '호재', 'cons': '리스크', 'vs': ['오른다', '내린다'], 'comment': '댓글로 여러분 생각을 남겨 주세요!',
         'blog': '블로그 「주식의 원리」', 'link': '▼ 설명란 링크 클릭', 'subscribe': '구독', 'subscribed': '구독중',
         'like': '좋아요', 'bell': '알림', 'ask': '구독 · 좋아요 · 알림 설정 부탁드려요!',
         'disc': '※ 정보 제공 목적이며 투자 권유가 아닙니다.', 'brand': '주식의 원리'}
UI_EN = {'pros': 'Tailwinds', 'cons': 'Risks', 'vs': ['Bullish', 'Bearish'], 'comment': 'Tell us what you think in the comments!',
         'blog': 'More charts on our blog', 'link': '▼ Link in the description', 'subscribe': 'SUBSCRIBE', 'subscribed': 'SUBSCRIBED',
         'like': 'Like', 'bell': 'Bell', 'ask': 'Subscribe · Like · Turn on notifications!',
         'disc': 'For information only. Not investment advice.', 'brand': 'Korea Stock Insight'}
UI = dict(UI_KO)

def set_lang(spec):
    """spec["lang"] == "en": English built-in labels (spec["ui"] can override any key) and western colours
    (tone up = green, down = red; pros green, cons red, vs[0] green, vs[1] red)."""
    global RED, BLUE
    en = spec.get('lang') == 'en'
    UI.clear(); UI.update(UI_EN if en else UI_KO); UI.update(spec.get('ui', {}))
    if en:
        RED, BLUE = (40, 210, 120), (255, 76, 92)
        TONE['up'], TONE['down'] = RED, BLUE

def tone(t, accent):
    if isinstance(t, (list, tuple)): return tuple(t)
    return TONE.get(t or 'accent', accent)

def rrect(w, h, fill, r=28, outline=None, ow=0, glow=None):
    pad = 30 if glow else 0
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    if glow:
        g = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).rounded_rectangle([pad, pad, pad + w, pad + h], r, fill=glow)
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(16)))
    ImageDraw.Draw(im).rounded_rectangle([pad, pad, pad + w - 1, pad + h - 1], r, fill=fill, outline=outline, width=ow)
    return im, pad

CARD_FILL = (20, 30, 64, 236)
def card(w, h, title, sub=None, col=BLUE, tsize=46, ssize=32, fill=None, align='c'):
    fill = fill or CARD_FILL
    def mk():
        im, p = rrect(w, h, fill, 26, outline=col + (255,), ow=3, glow=col + (90,))
        ti = text_img(title, tsize, WHITE, 'Black', maxw=w - 60)
        if sub:
            si = text_img(sub, ssize, col, 'Bold', maxw=w - 60)
            tot = ti.height + 14 + si.height; y0 = p + (h - tot) // 2
            x1 = p + (w - ti.width) // 2 if align == 'c' else p + 36; x2 = p + (w - si.width) // 2 if align == 'c' else p + 36
            im.alpha_composite(ti, (x1, y0)); im.alpha_composite(si, (x2, y0 + ti.height + 14))
        else:
            x = p + (w - ti.width) // 2 if align == 'c' else p + 36
            im.alpha_composite(ti, (x, p + (h - ti.height) // 2))
        return (im, p)
    return C(('card', w, h, title, sub, col, tsize, ssize, fill, align), mk)

def pop(cv, im_p, cx, cy, lt, delay=0.0, dur=0.45, kind='up'):
    im, p = im_p; k = (lt - delay) / dur
    if k <= 0: return
    if kind == 'pop':
        blit(cv, scaled(im, 0.6 + 0.4 * ease_back(k)), cx, cy, ease(k * 1.5), 'mm')
    else:
        blit(cv, im, cx, cy + (1 - ease(k)) * 40, ease(k), 'mm')

# ---------------- scene context ----------------
class Ctx:
    def __init__(self, spec, scene, sidx, timing, total, before):
        self.spec, self.scene, self.sidx = spec, scene, sidx
        th = THEMES.get(spec.get('theme', 'navy'), THEMES['navy'])
        self.th = th; self.accent = th[3][sidx % len(th[3])] if scene['type'] not in ('hook', 'outro') else GOLD
        self.st = [a for a, b in timing['lines']]; self.en = [b for a, b in timing['lines']]
        self.dur = timing['dur']; self.total = total; self.before = before
        self.d = scene.get('data', {}); self.n = len(scene['lines'])
    def at(self, el, i, count, start=1):
        """line index when element i (of count) appears."""
        if isinstance(el, dict) and 'at' in el: return max(0, min(self.n - 1, int(el['at'])))
        if count <= self.n - start: return min(self.n - 1, start + i)   # one element per line
        span = max(1, self.n - start)
        return max(0, min(self.n - 1, start + int(i * span / max(1, count))))
    def t_at(self, li): return self.st[li]

def make_bg(th):
    top, mid, glow, _ = th
    bg = Image.new('RGB', (W, H), top); d = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / H; k = max(0, 1 - abs(t - 0.45) * 1.6); d.line([(0, y), (W, y)], fill=mix(top, mid, k))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for x in range(0, W, 80): gd.line([(x, 0), (x, H)], fill=(160, 180, 255, 13))
    for y in range(0, H, 80): gd.line([(0, y), (W, y)], fill=(160, 180, 255, 13))
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gld = ImageDraw.Draw(gl)
    gld.ellipse([W - 700, -500, W + 400, 500], fill=glow + (64,)); gld.ellipse([-500, H - 350, 600, H + 500], fill=glow + (40,))
    gl = gl.filter(ImageFilter.GaussianBlur(140))
    bg = bg.convert('RGBA'); bg.alpha_composite(g); bg.alpha_composite(gl)
    return bg.convert('RGB')

random.seed(7)
PARTS = [(random.random() * W, random.random() * H, random.uniform(2, 5), random.uniform(8, 26), random.random() * 6) for _ in range(34)]
def particles(cv, t, col):
    d = ImageDraw.Draw(cv, 'RGBA')
    for x, y, r, sp, ph in PARTS:
        yy = (y - t * sp) % H; xx = x + math.sin(t * 0.5 + ph) * 20; a = int(60 + 50 * math.sin(t * 1.3 + ph))
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=col + (a,))

def brand_img(name):
    def mk():
        ti = text_img(name, 30, WHITE, 'Black'); w = ti.width + 100
        im = Image.new('RGBA', (w, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w - 1, 63], 32, fill=(255, 255, 255, 28), outline=(255, 255, 255, 70), width=2)
        for i, (h1, c) in enumerate([(26, BLUE), (34, RED), (44, RED)]):
            x = 22 + i * 14; d.rectangle([x, 50 - h1, x + 8, 50], fill=c)
        im.alpha_composite(ti, (78, (64 - ti.height) // 2)); return im
    return C(('brand', name), mk)

def header(cv, c, t, num):
    b = brand_img(c.spec.get('brand', UI['brand'])); blit(cv, b, W - b.width - 40, 34)
    title = c.scene.get('title', '')
    if not title: return
    def mk():
        n = text_img(f'{num:02d}', 40, (12, 16, 30), 'Black'); tt = text_img(title, 44, WHITE, 'Black', maxw=1300)
        im = Image.new('RGBA', (n.width + tt.width + 90, 74), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, n.width + 36, 73], 18, fill=c.accent)
        im.alpha_composite(n, (18, (74 - n.height) // 2)); im.alpha_composite(tt, (n.width + 60, (74 - tt.height) // 2)); return im
    hi = C(('hdr', title, c.accent, num), mk); k = ease(t / 0.6)
    blit(cv, hi, 60 - (1 - k) * 80, 36, k)
    ImageDraw.Draw(cv, 'RGBA').rectangle([60, 122, 60 + int(420 * k), 126], fill=c.accent)

def caption(cv, c, li, lt):
    disp = c.scene['lines'][li].get('cap') or c.scene['lines'][li]['say']
    def mk():
        f = F(46, 'Bold'); maxw = 1560; words = disp.split(' '); lines = ['']
        for w_ in words:
            test = (lines[-1] + ' ' + w_).strip()
            if f.getlength(test) > maxw and lines[-1]: lines.append(w_)
            else: lines[-1] = test
        tis = [text_img(l, 46, WHITE, 'Bold', 3, (0, 0, 0)) for l in lines[:2]]
        bw = max(t.width for t in tis) + 80; bh = sum(t.height for t in tis) + 14 * (len(tis) - 1) + 40
        im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle([0, 0, bw - 1, bh - 1], 20, fill=(0, 0, 0, 165))
        y = 20
        for t_ in tis: im.alpha_composite(t_, ((bw - t_.width) // 2, y)); y += t_.height + 14
        return im
    im = C(('cap', c.scene['id'], li), mk); k = ease(lt / 0.25)
    blit(cv, im, W // 2 - im.width // 2, H - 60 - im.height + (1 - k) * 12, k)

# ---------------- scene drawers ----------------
def d_hook(cv, c, t, li):
    d = c.d; head_at = d.get('head_at', min(2, c.n - 1)); chips_at = d.get('chips_at', max(head_at + 1, c.n - 2))
    if li < head_at:
        cards = d.get('cards', [])[:3]; d0 = c.en[0] - c.st[0]
        xs = {1: [W // 2], 2: [640, 1280], 3: [420, 960, 1500]}.get(len(cards), [])
        for i, cd in enumerate(cards):
            col = tone(cd.get('tone'), GOLD)
            pop(cv, card(440, 300, cd['big'], cd.get('sub'), col, tsize=110, ssize=40), xs[i], 400, t - c.st[0], i * d0 / max(1, len(cards)) * 0.9, 0.5, 'pop')
        if li >= 1:
            k = ease((t - c.st[1]) / 2.0); dd = ImageDraw.Draw(cv, 'RGBA'); pts = []
            for i in range(int(200 * k)):
                pts.append((160 + i * 8, 780 - 120 * math.sin(i / 200 * math.pi * 3.2) * (0.6 + 0.4 * math.sin(i / 37))))
            if len(pts) > 1:
                dd.line(pts, fill=GOLD, width=8, joint='curve'); x, y = pts[-1]; dd.ellipse([x - 14, y - 14, x + 14, y + 14], fill=WHITE)
    else:
        lt = t - c.st[head_at]
        t1 = text_img(d.get('headline', ''), 92, WHITE, 'Black', maxw=1700)
        t2 = text_img(d.get('headline2', ''), 140, GOLD, 'Black', 6, (60, 20, 0), maxw=1760)
        blit(cv, scaled(t1, 0.9 + 0.1 * ease_back(lt / 0.5)), W // 2, 240, ease(lt / 0.4), 'mm')
        blit(cv, scaled(t2, 0.7 + 0.3 * ease_back((lt - 0.25) / 0.6)), W // 2, 410, ease((lt - 0.25) / 0.4), 'mm')
        if d.get('tag'):
            pop(cv, card(min(1200, 60 + int(F(40).getlength(d['tag'])) + 40), 80, d['tag'], None, RED, tsize=40, fill=(200, 30, 50, 255)), W // 2, 560, lt, 0.7, 0.4, 'pop')
        if li >= chips_at:
            chips = d.get('chips', [])[:8]; acc = c.th[3]
            per = 4 if len(chips) > 4 else len(chips)
            for i, ch in enumerate(chips):
                row, col_ = divmod(i, per); nrow = min(per, len(chips) - row * per)
                x = W // 2 + (col_ - (nrow - 1) / 2) * 440; y = 690 + row * 100
                pop(cv, card(400, 76, ch, None, acc[i % len(acc)], tsize=32), x, y, t - c.st[chips_at], i * 0.1, 0.4)

def d_cards(cv, c, t, li):
    cards = c.d.get('cards', [])[:6]; n = len(cards)
    if not n: return
    cols = 3 if n >= 5 else (2 if n in (2, 4) else n); rows = math.ceil(n / cols)
    w = {1: 1100, 2: 780, 3: 540}[cols]; h = 220 if rows > 1 else 300
    y0 = 520 - (rows - 1) * 130
    for i, cd in enumerate(cards):
        a = c.at(cd, i, n, 0 if n >= c.n else 1)
        if li < a: continue
        r, k = divmod(i, cols); nr = min(cols, n - r * cols)
        x = W // 2 + (k - (nr - 1) / 2) * (w + 50); y = y0 + r * 260
        col = tone(cd.get('tone'), c.accent)
        pop(cv, card(w, h, cd['title'], cd.get('sub'), col, tsize=60 if len(cd['title']) <= 10 else 46, ssize=34), x, y, t - c.st[a], 0, 0.5, 'pop')

def nice_ticks(lo, hi, n=5):
    span = hi - lo; raw = span / n; mag = 10 ** math.floor(math.log10(raw)); step = min([1, 2, 2.5, 5, 10], key=lambda s: abs(s * mag - raw)) * mag
    a = math.floor(lo / step) * step; out = []
    while a <= hi + 1e-9: out.append(a); a += step
    return out, step

def fmtv(v, unit=''):
    s = f'{v:,.0f}' if abs(v) >= 100 or float(v).is_integer() else f'{v:,.2f}'.rstrip('0').rstrip('.')
    return s + unit

def d_line_chart(cv, c, t, li):
    d = c.d; pts = d.get('points', []); n = len(pts)
    if n < 2: return
    side = d.get('side'); x0 = 820 if side else 300; x1, y0, y1 = 1800, 220, 760
    vs = [p['v'] for p in pts]; lo, hi = min(vs), max(vs); pad = (hi - lo) * 0.18 or 1
    ticks, step = nice_ticks(lo - pad, hi + pad, 5); vmin, vmax = ticks[0], ticks[-1]
    def Y(v): return y1 - (v - vmin) / (vmax - vmin) * (y1 - y0)
    def X(i): return x0 + 130 + i * (x1 - x0 - 230) / (n - 1)
    dr = ImageDraw.Draw(cv, 'RGBA'); gk = ease((t - 0.3) / 0.8)
    for v in ticks:
        y = Y(v); dr.line([(x0, y), (x0 + (x1 - x0) * gk, y)], fill=(255, 255, 255, 30), width=2)
        if gk > 0.5: dr.text((x0 - 14, y), fmtv(v), font=F(26, 'Medium'), fill=(190, 200, 230), anchor='rm')
    if side:
        a = side.get('at', 1)
        if li >= a: pop(cv, card(560, 220, side['title'], side.get('sub'), tone(side.get('tone'), c.accent), tsize=60, ssize=34), 380, 360, t - c.st[a], 0, 0.5, 'pop')
    # reveal points progressively
    vis = []
    for i, p in enumerate(pts):
        a = c.at(p, i, n, 1)
        if li >= a: vis.append((i, a))
    if not vis: return
    last_i, last_a = vis[-1]; k = ease((t - c.st[last_a]) / 1.2)
    seg = [(X(i), Y(pts[i]['v'])) for i, _ in vis]
    if len(seg) >= 2 and k < 1:
        a_, b_ = seg[-2], seg[-1]; seg[-1] = (a_[0] + (b_[0] - a_[0]) * k, a_[1] + (b_[1] - a_[1]) * k)
    lc = c.accent
    if len(seg) >= 2: dr.line(seg, fill=lc, width=8, joint='curve')
    for j, (i, a) in enumerate(vis):
        if j == len(vis) - 1 and k < 1 and len(vis) > 1: continue
        p = pts[i]; x, y = X(i), Y(p['v'])
        dr.ellipse([x - 12, y - 12, x + 12, y + 12], fill=lc, outline=WHITE, width=3)
        dr.text((x, y1 + 30), str(p['x']), font=F(28), fill=GREY, anchor='mm')
        lab = p.get('label', fmtv(p['v'], d.get('unit', '')))
        if lab: dr.text((x, y - 40), lab, font=F(32, 'Black'), fill=WHITE, anchor='mm')
    for co in d.get('callouts', []):
        a = co.get('at', c.at(pts[co['i']], co['i'], n, 1))
        if li >= a:
            i = co['i']; x, y = X(i), Y(pts[i]['v']); col = tone(co.get('tone'), GOLD)
            off = co.get('dy', -130 if y > 420 else 130)
            pop(cv, card(300, 96, co['text'], None, col, tsize=52, fill=(col[0] // 3, col[1] // 3, col[2] // 3, 240)), min(W - 180, max(180, x)), y + off, t - c.st[a], 0.2, 0.45, 'pop')

def d_range_bars(cv, c, t, li):
    d = c.d; rows = d.get('rows', [])[:5]
    vals = [r['lo'] for r in rows] + [r['hi'] for r in rows]
    for k_ in ('band', 'marker'):
        if d.get(k_): vals += [d[k_].get('lo', d[k_].get('v')), d[k_].get('hi', d[k_].get('v'))]
    vals = [v for v in vals if v is not None]
    lo, hi = d.get('min'), d.get('max')
    if lo is None or hi is None:
        ticks, step = nice_ticks(min(vals) - (max(vals) - min(vals)) * 0.08, max(vals) + (max(vals) - min(vals)) * 0.08, 6)
        lo, hi = ticks[0], ticks[-1]
    else:
        st_ = d.get('step') or nice_ticks(lo, hi, 6)[1]; ticks = []; v = lo
        while v <= hi + 1e-9: ticks.append(v); v += st_
    x0, x1 = 420, 1780
    def X(v): return x0 + (v - lo) / (hi - lo) * (x1 - x0)
    dr = ImageDraw.Draw(cv, 'RGBA'); gk = ease(t / 0.8)
    ytop = 230; rowh = min(140, 520 // max(1, len(rows))); ybot = ytop + rowh * len(rows) + 40
    for v in ticks:
        x = X(v); dr.line([(x, ytop - 10), (x, ytop - 10 + (ybot - ytop) * gk)], fill=(255, 255, 255, 35), width=2)
        dr.text((x, ybot + 24), fmtv(v), font=F(28, 'Medium'), fill=GREY, anchor='mm')
    band = d.get('band')
    if band and li >= band.get('at', c.n - 2):
        k = ease((t - c.st[band.get('at', c.n - 2)]) / 0.8)
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rectangle([X(band['lo']), ytop - 20, X(band['lo']) + (X(band['hi']) - X(band['lo'])) * k, ybot], fill=MINT + (45,), outline=MINT + (200,), width=3)
        cv.paste(ov, (0, 0), ov)
        if k >= 1 and band.get('label'): dr.text((X(band['lo']) + 10, ybot - 38), band['label'], font=F(30, 'Black'), fill=MINT)
    acc = c.th[3]
    for i, r in enumerate(rows):
        a = c.at(r, i, len(rows), 1)
        if li < a: continue
        k = ease((t - c.st[a]) / 0.9); y = ytop + 20 + i * rowh; col = tone(r.get('tone'), acc[i % len(acc)])
        dr.text((60, y + 22), r['name'], font=F(42, 'Black'), fill=WHITE, anchor='lm')
        mid = (X(r['lo']) + X(r['hi'])) / 2; ha = (X(r['hi']) - X(r['lo'])) / 2 * k
        dr.rounded_rectangle([mid - ha, y, mid + ha, y + 50], 25, fill=col + (230,))
        if k > 0.9:
            dr.text((X(r['lo']), y + 76), fmtv(r['lo']), font=F(30, 'Black'), fill=col, anchor='mm')
            dr.text((X(r['hi']), y + 76), fmtv(r['hi']), font=F(30, 'Black'), fill=col, anchor='mm')
    mk_ = d.get('marker')
    if mk_ and li >= mk_.get('at', c.n - 1):
        k = ease((t - c.st[mk_.get('at', c.n - 1)]) / 0.6); xm = X(mk_['v'])
        dr.line([(xm, ytop - 20), (xm, ytop - 20 + (ybot - ytop + 20) * k)], fill=WHITE, width=5)
        if k >= 1:
            tg = card(max(260, 60 + int(F(36).getlength(mk_.get('label', fmtv(mk_['v']))))), 76, mk_.get('label', fmtv(mk_['v'])), None, WHITE, tsize=36, fill=(30, 40, 80, 250))
            blit(cv, tg[0], xm - tg[0].width // 2, 150 - tg[1], 1)

def d_bars(cv, c, t, li):
    d = c.d; rows = d.get('rows', [])[:8]; n = len(rows)
    if not n: return
    vals = [r['value'] for r in rows]; vmax = max(max(vals), 0); vmin = min(min(vals), 0); span = (vmax - vmin) or 1
    x0, x1 = 560, 1700; zero = x0 + (0 - vmin) / span * (x1 - x0)
    rowh = min(100, 640 // n); ytop = 540 - rowh * n // 2
    dr = ImageDraw.Draw(cv, 'RGBA')
    dr.line([(zero, ytop - 20), (zero, ytop + rowh * n)], fill=(255, 255, 255, 80), width=3)
    for i, r in enumerate(rows):
        a = c.at(r, i, n, 1)
        if li < a: continue
        k = ease((t - c.st[a]) / 0.8); y = ytop + i * rowh; v = r['value']
        col = tone(r.get('tone'), RED if v >= 0 else BLUE)
        dr.text((x0 - 30, y + rowh * 0.4), r['name'], font=F(40 if rowh > 80 else 34, 'Black'), fill=WHITE, anchor='rm')
        xe = zero + (v / span) * (x1 - x0) * k
        dr.rounded_rectangle([min(zero, xe), y + 8, max(zero, xe), y + rowh * 0.8], 14, fill=col)
        if k >= 0.95:
            lab = r.get('label', fmtv(v, d.get('unit', '')))
            dr.text((xe + (16 if v >= 0 else -16), y + rowh * 0.44), lab, font=F(36, 'Black'), fill=col, anchor='lm' if v >= 0 else 'rm')

def d_flow(cv, c, t, li):
    d = c.d; steps = d.get('steps', [])[:5]; n = len(steps)
    if not n: return
    gap = (W - 200) / n; xs = [100 + gap * (i + 0.5) for i in range(n)]; bw = int(min(360, gap - 40))
    dr = ImageDraw.Draw(cv, 'RGBA'); acc = c.th[3]
    q = d.get('quote')
    if q and li >= q.get('at', 0):
        blit(cv, text_img(q['text'], 50, GOLD, 'Black', maxw=1700), W // 2, 300, ease((t - c.st[q.get('at', 0)]) / 0.5), 'mm')
    for i, s in enumerate(steps):
        a = c.at(s, i, n, 1 if q else 0)
        if li < a: continue
        k = t - c.st[a]
        if i > 0:
            ak = ease(k / 0.4); xa = xs[i - 1] + bw / 2 + 6; xb = xa + (xs[i] - bw / 2 - 12 - xa) * ak
            dr.line([(xa, 560), (xb, 560)], fill=WHITE, width=5)
            if ak >= 1: dr.polygon([(xb, 545), (xb + 16, 560), (xb, 575)], fill=WHITE)
        col = tone(s.get('tone'), acc[i % len(acc)])
        pop(cv, card(bw, 170, s['text'], s.get('sub'), col, tsize=38 if len(s['text']) <= 8 else 32, ssize=28), xs[i], 560, k, 0.15 if i else 0, 0.45, 'pop')

def d_timeline(cv, c, t, li):
    ev = c.d.get('events', [])[:6]; n = len(ev)
    if not n: return
    dr = ImageDraw.Draw(cv, 'RGBA'); rowh = min(118, 680 // n); y0 = 540 - rowh * n // 2
    k0 = ease(t / 0.8); dr.line([(300, y0), (300, y0 + (rowh * n - 20) * k0)], fill=c.accent + (160,), width=6)
    for i, e in enumerate(ev):
        a = c.at(e, i, n, 1)
        if li < a: continue
        k = ease((t - c.st[a]) / 0.45); y = y0 + i * rowh; col = tone(e.get('tone'), c.accent); al = int(255 * k)
        dr.ellipse([300 - 18, y + 22, 300 + 18, y + 58], fill=col + (al,), outline=WHITE + (al,), width=3)
        dr.text((260, y + 40), e['date'], font=F(38, 'Black'), fill=col + (al,), anchor='rm')
        xo = 350 + (1 - k) * 40
        dr.rounded_rectangle([xo, y + 2, 1820, y + rowh - 14], 18, fill=(20, 30, 64, int(230 * k)), outline=col + (int(200 * k),), width=2)
        dr.text((xo + 30, y + 16), e['title'], font=F(40, 'Black'), fill=WHITE + (al,))
        if e.get('sub'): dr.text((xo + 30, y + 64), e['sub'], font=F(28), fill=GREY + (al,))
        if e.get('stars'): dr.text((1790, y + 40), '★' * int(e['stars']), font=F(38, 'Black'), fill=GOLD + (al,), anchor='rm')

def d_pros_cons(cv, c, t, li):
    d = c.d; dr = ImageDraw.Draw(cv, 'RGBA')
    for side, (key, title, col, x) in enumerate([('pros', d.get('pros_title', UI['pros']), RED, 520), ('cons', d.get('cons_title', UI['cons']), BLUE, 1420)]):
        items = d.get(key, [])[:4]
        if not items: continue
        a0 = min(c.at(it, i, len(items), 1) for i, it in enumerate(items)) if items else 0
        first_a = items[0].get('at', a0) if isinstance(items[0], dict) else a0
        if li >= max(0, first_a - 0) or li >= c.n - 1:
            hk = ease((t - c.st[min(first_a, c.n - 1)]) / 0.4)
            dr.rounded_rectangle([x - 380, 230, x + 380, 320], 22, fill=col + (int(240 * hk),))
            dr.text((x, 275), title, font=F(50, 'Black'), fill=WHITE + (int(255 * hk),), anchor='mm')
        for i, it in enumerate(items):
            a = it.get('at') if isinstance(it, dict) and 'at' in it else c.at(it, i, len(items), 1)
            if li < a: continue
            k = ease((t - c.st[a]) / 0.45); y = 350 + i * 140; txt_ = it['text'] if isinstance(it, dict) else it
            dr.rounded_rectangle([x - 380 + (1 - k) * 30, y, x + 380, y + 120], 20, fill=(20, 30, 64, int(235 * k)), outline=col + (int(220 * k),), width=3)
            ti = text_img(txt_, 38, WHITE, 'Black', maxw=660)
            blit(cv, ti, x - 340 + (1 - k) * 30, y + 60 - ti.height // 2, k)

def d_checklist(cv, c, t, li):
    items = c.d.get('items', [])[:7]; n = len(items); dr = ImageDraw.Draw(cv, 'RGBA')
    head = c.d.get('head')
    if head: blit(cv, text_img(head, 58, c.accent, 'Black'), W // 2, 150, ease(t / 0.4), 'mt')
    rowh = min(100, 620 // max(1, n)); top = 250; bot = top + rowh * n + 40
    dr.rounded_rectangle([300, top, 1620, bot], 30, fill=(255, 255, 255, 236))
    for i, it in enumerate(items):
        a = c.at(it, i, n, 1); done = li >= a; y = top + 24 + i * rowh; txt_ = it['text'] if isinstance(it, dict) else it
        dr.rounded_rectangle([350, y + 8, 406, y + 64], 12, outline=(40, 60, 110), width=5, fill=(MINT if done else (255, 255, 255)))
        if done:
            k = ease((t - c.st[a]) / 0.3); pts = [(362, y + 38), (376, y + 54), (398, y + 22)]
            dr.line(pts[:2] if k < 0.5 else pts, fill=WHITE, width=8)
        dr.text((440, y + 36), txt_, font=F(40, 'Black' if done else 'Bold'), fill=((20, 30, 60) if done else (120, 130, 150)), anchor='lm')

def d_big_number(cv, c, t, li):
    d = c.d; col = tone(d.get('tone'), c.accent); k = ease((t - c.st[0]) / 1.8)
    val = d.get('value', 0) * k; dec = d.get('decimals', 0)
    s = f"{d.get('prefix', '')}{val:,.{dec}f}{d.get('suffix', '')}"
    bul = d.get('bullets', []); cx = 560 if bul else W // 2
    blit(cv, text_img(d.get('label', ''), 46, WHITE, 'Bold'), cx, 300, ease(t / 0.4), 'mm')
    blit(cv, text_img(s, 150, col, 'Black', 4, (0, 0, 0)), cx, 450, ease(t / 0.3), 'mm')
    if d.get('sub'): blit(cv, text_img(d['sub'], 36, GREY, 'Bold'), cx, 580, ease((t - 0.8) / 0.4), 'mm')
    for i, b in enumerate(bul[:4]):
        a = c.at(b, i, len(bul), 1)
        if li >= a: pop(cv, card(720, 110, b['text'] if isinstance(b, dict) else b, None, col, tsize=36, align='l'), 1420, 330 + i * 140, t - c.st[a], 0, 0.45)

def d_outro(cv, c, t, li):
    d = c.d; dr = ImageDraw.Draw(cv, 'RGBA')
    if li <= 1:
        vs = d.get('vs', UI['vs'])
        pop(cv, card(700, 200, vs[0], None, RED, tsize=64), 560, 380, t - c.st[0], 0, 0.5, 'pop')
        pop(cv, card(700, 200, vs[1], None, BLUE, tsize=64), 1360, 380, t - c.st[0], 0.5, 0.5, 'pop')
        blit(cv, text_img('VS', 90, GOLD, 'Black'), W // 2, 380, ease((t - c.st[0] - 0.9) / 0.3), 'mm')
        if li >= 1: pop(cv, card(900, 110, UI['comment'], None, GOLD, tsize=44, fill=(90, 70, 0, 240)), W // 2, 650, t - c.st[1], 0, 0.4, 'pop')
    elif li == 2:
        pop(cv, card(1200, 220, UI['blog'], c.spec.get('blog', 'blog.naver.com/spjoshuakim'), MINT, tsize=70, ssize=44), W // 2, 400, t - c.st[2], 0, 0.5, 'pop')
        k = t - c.st[2]; blit(cv, text_img(UI['link'], 48, WHITE, 'Black'), W // 2, 640 + 10 * math.sin(k * 5), ease(k / 0.4), 'mm')
    else:
        k = t - c.st[3]; clicked = k > 1.6
        def btn(on):
            im = Image.new('RGBA', (560, 150), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle([0, 0, 559, 149], 75, fill=(90, 90, 100) if on else (235, 30, 45))
            tx = text_img(UI['subscribed'] if on else UI['subscribe'], 70, WHITE, 'Black'); im.alpha_composite(tx, ((560 - tx.width) // 2, (150 - tx.height) // 2)); return im
        bi = C(('btn', clicked), lambda: btn(clicked)); s = 0.92 if 1.4 < k < 1.8 else 1.0
        blit(cv, scaled(bi, s * (0.6 + 0.4 * ease_back(k / 0.5))), W // 2 - 200, 400, ease(k / 0.3), 'mm')
        for j, (lab, dl) in enumerate([(UI['like'], 2.2), (UI['bell'], 2.8)]):
            kk = k - dl
            if kk > 0:
                cx = W // 2 + 260 + j * 200; r = 70 * (0.6 + 0.4 * ease_back(kk / 0.4))
                dr.ellipse([cx - r, 400 - r, cx + r, 400 + r], fill=(GOLD if j else (60, 120, 255)))
                dr.text((cx, 400), lab, font=F(34, 'Black'), fill=(12, 16, 30) if j else WHITE, anchor='mm')
        if k < 2.0:
            cx = W // 2 - 200 + 300 * (1 - ease(k / 1.4)); cy = 440 + 200 * (1 - ease(k / 1.4))
            dr.polygon([(cx, cy), (cx, cy + 60), (cx + 16, cy + 46), (cx + 30, cy + 74), (cx + 40, cy + 70), (cx + 26, cy + 42), (cx + 46, cy + 42)], fill=WHITE, outline=(12, 16, 30))
        if clicked:
            rr = (k - 1.6) * 400
            if rr < 300: dr.ellipse([W // 2 - 200 - rr, 400 - rr, W // 2 - 200 + rr, 400 + rr], outline=(255, 255, 255, int(200 * (1 - rr / 300))), width=6)
        blit(cv, text_img(UI['ask'], 60, WHITE, 'Black'), W // 2, 600, ease((k - 0.3) / 0.4), 'mm')
        if li >= 4 and d.get('next'):
            pop(cv, card(1200, 100, d['next'], None, GOLD, tsize=42), W // 2, 740, t - c.st[4], 0, 0.4, 'pop')
        blit(cv, text_img(c.spec.get('disclaimer', UI['disc']), 24, GREY, 'Regular', maxw=1700), W // 2, 830, 0.9, 'mt')

DRAW = {'hook': d_hook, 'cards': d_cards, 'line_chart': d_line_chart, 'range_bars': d_range_bars, 'bars': d_bars,
        'flow': d_flow, 'timeline': d_timeline, 'pros_cons': d_pros_cons, 'checklist': d_checklist,
        'big_number': d_big_number, 'outro': d_outro}

def frame(c, t, bg, num):
    li = 0
    for i, s in enumerate(c.st):
        if t >= s - 0.05: li = i
    cv = bg.copy(); typ = c.scene['type']
    particles(cv, t + c.sidx * 13, c.accent)
    header(cv, c, t, num)
    DRAW[typ](cv, c, t, li)
    s, e = c.st[li], c.en[li]
    if s - 0.05 <= t <= e + 0.5: caption(cv, c, li, t - s)
    dr = ImageDraw.Draw(cv, 'RGBA'); p = (c.before + t) / c.total
    dr.rectangle([0, H - 8, W, H], fill=(255, 255, 255, 30)); dr.rectangle([0, H - 8, int(W * p), H], fill=c.accent)
    if t < 0.5 and typ != 'hook':
        k = ease(t / 0.5); x = int(W * 1.3 * k) - int(W * 0.3)
        dr.polygon([(x, 0), (W + 400, 0), (W + 400, H), (x - 300, H)], fill=c.accent)
    if typ == 'hook' and t < 0.4: cv = Image.blend(cv, Image.new('RGB', (W, H), (0, 0, 0)), 1 - t / 0.4)
    if typ == 'outro' and t > c.dur - 0.8: cv = Image.blend(cv, Image.new('RGB', (W, H), (0, 0, 0)), min(1, (t - (c.dur - 0.8)) / 0.8))
    return cv

def contexts(spec, timing):
    scenes = spec['scenes']; total = sum(timing[s['id']]['dur'] for s in scenes); out = []; before = 0; num = 0
    for i, s in enumerate(scenes):
        if s['type'] not in ('hook', 'outro'): num += 1
        out.append((Ctx(spec, s, i, timing[s['id']], total, before), num)); before += timing[s['id']]['dur']
    return out

def render(c, num, out_dir, stills=False):
    bg = make_bg(c.th)
    if stills:
        os.makedirs(f'{out_dir}/stills', exist_ok=True)
        for k, tt in enumerate([c.en[-1] - 0.1, (c.st[c.n // 2] + c.en[c.n // 2]) / 2]):
            frame(c, tt, bg, num).save(f"{out_dir}/stills/{c.sidx:02d}_{c.scene['id']}_{k}.jpg", quality=85)
        return
    n = int(round(c.dur * FPS)); os.makedirs(f'{out_dir}/scenes', exist_ok=True)
    out = f"{out_dir}/scenes/{c.scene['id']}.mp4"; tmp = out.replace('.mp4', '.tmp.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(c, i / FPS, bg, num).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    else: sys.exit(f'ffmpeg failed for {out}')
    print('scene', c.scene['id'], 'done', flush=True)

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8')); timing = json.load(open(sys.argv[2])); out_dir = sys.argv[3]
    set_lang(spec)
    args = sys.argv[4:]; stills = '--stills' in args; only = [a for a in args if a != '--stills']
    for c, num in contexts(spec, timing):
        if only and c.scene['id'] not in only: continue
        render(c, num, out_dir, stills)
