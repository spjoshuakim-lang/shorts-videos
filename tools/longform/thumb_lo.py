"""16:9 YouTube thumbnail (1280x720 JPG) for the long-form outlook series.
usage: python3 tools/longform/thumb_lo.py SPEC.json OUT.jpg
spec["thumb"] = {tag: "2027 전망" (red badge), l1: "반도체" (white, huge), big: "더 오를까?" (yellow, huge),
                 strip: [{"t": "-12%", "tone": "down"}, ...] (≤3 boxes, optional), sub: "증권사 전망 총정리",
                 art: "candles" | "bars" | "line" (right-side chart art), palette: navy|sunset|emerald|royal|plum|teal|graphite}
Keep it to ~12 Korean characters per big line; numbers are fine (outlook, not a quiz).
"""
import json, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1280, 720
FD = '/usr/share/fonts/opentype/noto/'
def F(s, w='Black'): return ImageFont.truetype(FD + f'NotoSansCJK-{w}.ttc', s, index=1)
PAL = {  # bg top, bg bottom, glow A, glow B
    'navy': ((10, 14, 40), (30, 40, 95), (255, 60, 80), (60, 120, 255)),
    'sunset': ((40, 10, 30), (120, 40, 50), (255, 140, 40), (255, 60, 120)),
    'emerald': ((4, 30, 28), (10, 80, 64), (40, 230, 170), (255, 200, 60)),
    'royal': ((20, 8, 50), (60, 30, 130), (170, 90, 255), (255, 80, 160)),
    'plum': ((34, 6, 36), (100, 20, 90), (255, 80, 170), (255, 190, 60)),
    'teal': ((4, 24, 40), (10, 70, 100), (0, 210, 240), (255, 90, 120)),
    'graphite': ((14, 14, 18), (44, 46, 58), (255, 190, 60), (255, 70, 80)),
}
TONE = {'up': (255, 70, 90), 'down': (70, 150, 255), 'gold': (255, 205, 60), 'mint': (40, 220, 170)}

def fit(d, text, size, maxw, w='Black'):
    while size > 30 and d.textlength(text, font=F(size, w)) > maxw: size -= 4
    return F(size, w)

def main(spec_path, out):
    spec = json.load(open(spec_path, encoding='utf-8')); th = spec.get('thumb', {})
    if spec.get('lang') == 'en': TONE['up'], TONE['down'] = (40, 210, 120), (255, 70, 90)
    top, bot, ga, gb = PAL.get(th.get('palette', spec.get('theme', 'navy')), PAL['navy'])
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
    g.ellipse([700, -200, 1500, 600], fill=ga + (110,)); g.ellipse([-300, 400, 500, 1000], fill=gb + (90,))
    im = im.convert('RGBA'); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(120))); im = im.convert('RGB')
    d = ImageDraw.Draw(im, 'RGBA'); rnd = random.Random(hash(out) & 0xffff)
    art = th.get('art', 'candles')
    if art == 'candles':
        x, v = 690, 0.0
        for i in range(14):
            s = rnd.choice([-1, 1, 1]) if i > 3 else -1
            o = v; c = v - s * rnd.uniform(18, 36); hi = min(o, c) - rnd.uniform(8, 18); lo = max(o, c) + rnd.uniform(8, 18)
            col = TONE['up'] if s > 0 else TONE['down']
            d.line([(x + 16, hi + 300), (x + 16, lo + 300)], fill=col, width=4); d.rectangle([x, min(o, c) + 300, x + 32, max(o, c) + 300], fill=col)
            v = c; x += 40
    elif art == 'bars':
        for i in range(7):
            h = rnd.uniform(60, 330); x = 720 + i * 75; col = (255, 70, 90) if i % 3 else ga
            d.rounded_rectangle([x, 500 - h, x + 52, 500], 10, fill=col)
    else:
        pts = []; y = 420
        for i in range(30):
            y -= rnd.uniform(-14, 22); pts.append((690 + i * 19, y))
        d.line(pts, fill=(255, 205, 60), width=10, joint='curve'); d.ellipse([pts[-1][0] - 14, pts[-1][1] - 14, pts[-1][0] + 14, pts[-1][1] + 14], fill=(255, 255, 255))
    def txt(xy, s, f, fill, stroke=8, sf=(0, 0, 0), anchor='la'):
        d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sf, anchor=anchor)
    tag = th.get('tag', '')
    if tag:
        tf = F(46); tw = d.textlength(tag, font=tf)
        d.rounded_rectangle([40, 40, 40 + tw + 60, 120], 18, fill=(230, 30, 50)); txt((70 + tw / 2, 80), tag, tf, (255, 255, 255), 0, anchor='mm')
    l1 = th.get('l1', ''); big = th.get('big', '')
    txt((40, 150), l1, fit(d, l1, 150, 760), (255, 255, 255), 10)
    bf = fit(d, big, 150, 1200)
    bw = d.textlength(big, font=bf)
    d.rounded_rectangle([30, 370, min(W - 30, 70 + bw), 560], 26, fill=(255, 255, 255))
    txt((50, 465), big, bf, (230, 30, 50), 0, anchor='lm')
    strip = th.get('strip', [])[:3]
    for i, s in enumerate(strip):
        cx = 770 + i * 185; col = TONE.get(s.get('tone'), (255, 205, 60))
        d.rounded_rectangle([cx - 78, 585, cx + 78, 662], 16, fill=(10, 16, 40, 230), outline=col, width=5)
        txt((cx, 622), s['t'], fit(d, s['t'], 50, 140), col, 0, anchor='mm')
        if i < len(strip) - 1: txt((cx + 92, 622), '→', F(40), (255, 255, 255), 0, anchor='mm')
    if th.get('sub'): txt((40 if not strip else 940, 600 if not strip else 694), th['sub'], fit(d, th['sub'], 40 if not strip else 32, 600 if not strip else 600), (255, 255, 255), 5, anchor='lm' if not strip else 'mm')
    brand = spec.get('brand', 'Korea Stock Insight' if spec.get('lang') == 'en' else '주식의 원리')
    bw = max(210, int(F(28).getlength(brand)) + 56)
    d.rounded_rectangle([1250 - bw, 30, 1250, 84], 27, fill=(255, 255, 255, 40))
    txt((1250 - bw // 2, 57), brand, F(28), (255, 255, 255), 0, anchor='mm')
    im.save(out, quality=92); print('thumb ok', out)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
