"""Colorful, spoiler-free YouTube thumbnail (1080x1920 JPG, < 2MB) for any of the three series.
usage: python3 tools/make_thumb.py SPEC.json OUT.jpg [palette]
Poster style: vivid 2-colour gradient + sunburst + confetti, white headline with thick outline, tilted ribbon,
white shadowed cards with "?" badges, giant yellow call-out. Palette rotates by output file name (or argv[3]):
  sunset, candy, grape, ocean, mint, berry, fire, lagoon
- whatif (spec has "stocks"): "<기간> 1,000만원" + question + the 3 candidates with "?" - never the results/answer.
  quiz shows A/B/C in lineup order; other formats list the candidates 가나다순 (reveal order would hint the answer).
- outlook (spec has "targets"): stock name + "주가 전망" + 목표주가?/호재/리스크 chips - no numbers.
- top10 (spec has "items"): topic + "TOP 10" + blank ranking bars with "?" - never shows #1.
Optional spec overrides: thumb_tag, thumb_l1, thumb_l2, thumb_big, thumb_palette. Never put the answer in them.
Upload with the Zapier YouTube action upload_video_thumbnail after the video upload (needs a raw URL of the JPG).
"""
import hashlib, json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_story as R  # noqa: E402  (fonts, emoji, text helpers)

W, H = R.W, R.H
INK = (24, 18, 40)
YEL = (255, 222, 40)
PALETTES = {  # top colour, bottom colour, accent (badges / bars), ribbon colour
    "sunset": ((255, 84, 112), (255, 170, 60), (124, 58, 237), (255, 255, 255)),
    "candy": ((255, 60, 172), (120, 75, 255), (0, 214, 200), YEL),
    "grape": ((110, 40, 220), (40, 130, 255), (255, 70, 140), YEL),
    "ocean": ((0, 150, 255), (0, 210, 170), (255, 80, 110), YEL),
    "mint": ((20, 200, 150), (30, 120, 240), (255, 110, 60), YEL),
    "berry": ((236, 40, 90), (140, 30, 200), (255, 170, 0), YEL),
    "fire": ((255, 60, 60), (255, 150, 0), (40, 90, 255), (255, 255, 255)),
    "lagoon": ((60, 60, 230), (0, 200, 230), (255, 60, 150), YEL),
}


def background(pal, seed):
    top, bot, acc, _ = pal
    g = Image.new("RGB", (1, H))
    for y in range(H):
        t = y / (H - 1)
        g.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    img = g.resize((W, H)).convert("RGBA")
    # sunburst rays from the card area
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy, n = W / 2, 980, 24
    for k in range(n):
        if k % 2: continue
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        d.polygon([(cx, cy), (cx + 2400 * math.cos(a0), cy + 2400 * math.sin(a0)),
                   (cx + 2400 * math.cos(a1), cy + 2400 * math.sin(a1))], fill=(255, 255, 255, 26))
    img.alpha_composite(lay)
    # soft glow + confetti
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse([cx - 420, cy - 420, cx + 420, cy + 420], fill=(255, 255, 255, 70))
    img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(160)))
    rnd = random.Random(seed); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cols = [YEL, (255, 255, 255), acc, (255, 120, 200), (120, 255, 220)]
    for _ in range(70):
        x, y, s = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(8, 22)
        c = rnd.choice(cols) + (rnd.randint(120, 230),)
        if rnd.random() < 0.5:
            d.ellipse([x - s / 2, y - s / 2, x + s / 2, y + s / 2], fill=c)
        else:
            ang = rnd.uniform(0, math.pi)
            dx, dy = math.cos(ang) * s, math.sin(ang) * s
            d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=c, width=7)
    img.alpha_composite(lay)
    return img


def shadow_box(img, box, r, fill, blur=22, off=(0, 16), alpha=110, outline=None, width=0):
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    b = [box[0] + off[0], box[1] + off[1], box[2] + off[0], box[3] + off[1]]
    ImageDraw.Draw(sh).rounded_rectangle(b, r, fill=(20, 10, 40, alpha))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=fill, outline=outline, width=width)
    img.alpha_composite(lay)


def big_text(img, cx, cy, text, size, fill, stroke=14, angle=0, maxw=W - 80, shadow=True):
    im = R.text_im(text, size, fill, maxw=maxw, stroke=stroke, sfill=INK)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    if shadow:
        a = im.getchannel("A").point(lambda v: int(v * 0.55))
        sh = Image.new("RGBA", im.size, INK + (0,)); sh.putalpha(a)
        R.paste_c(img, sh.filter(ImageFilter.GaussianBlur(6)), cx + 8, cy + 14)
    R.paste_c(img, im, cx, cy)


def ribbon(img, cx, cy, text, size, bg, fg=INK, angle=-3):
    t = R.text_im(text, size, fg, maxw=W - 200)
    w, h = t.width + 90, t.height + 40
    lay = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([30, 30, 30 + w, 30 + h], 26, fill=bg + (255,))
    lay.paste(t, (30 + (w - t.width) // 2, 30 + (h - t.height) // 2), t)
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([30, 30, 30 + w, 30 + h], 26, fill=(20, 10, 40, 120))
    sh = sh.rotate(angle, resample=Image.BICUBIC, expand=True).filter(ImageFilter.GaussianBlur(10))
    R.paste_c(img, sh, cx + 6, cy + 14)
    R.paste_c(img, lay.rotate(angle, resample=Image.BICUBIC, expand=True), cx, cy)


def tag(img, text, acc):
    t = R.text_im(text, 48, (255, 255, 255))
    w, h = t.width + 80, t.height + 30
    shadow_box(img, [W / 2 - w / 2, 120 - h / 2, W / 2 + w / 2, 120 + h / 2], h / 2, INK + (255,), blur=10,
               off=(0, 8), alpha=90)
    R.paste_c(img, t, W / 2, 120)


def badge(img, cx, cy, r, col, text, size, fg=(255, 255, 255)):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,), outline=(255, 255, 255, 255),
                                width=6)
    img.alpha_composite(lay)
    R.txt(img, cx, cy - 2, text, size, fg)


BRAND = ["주식의 원리"]
def brand(img):
    t = R.text_im(BRAND[0], 46, INK)
    w, h = t.width + 70, t.height + 26
    shadow_box(img, [W / 2 - w / 2, H - 130 - h / 2, W / 2 + w / 2, H - 130 + h / 2], h / 2, (255, 255, 255, 255),
               blur=10, off=(0, 8), alpha=80)
    R.paste_c(img, t, W / 2, H - 130)


def stock_card(img, cx, cy, w, h, x, acc, letter=None):
    shadow_box(img, [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 44, (255, 255, 255, 255))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))  # coloured top band
    ImageDraw.Draw(lay).rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 200], 44,
                                          fill=acc + (40,))
    img.alpha_composite(lay)
    R.paste_c(img, R.emoji(x["emoji"], 150), cx, cy - h / 2 + 110)
    R.txt(img, cx, cy + 20, x["name"], 56, INK, maxw=w - 30)
    badge(img, cx, cy + h / 2 - 95, 62, acc, "?", 80)
    if letter:
        badge(img, cx - w / 2 + 20, cy - h / 2 + 20, 46, INK, letter, 52, YEL)


def whatif(S, img, pal):
    acc = pal[2]
    fmt = S.get("format", "classic")
    st = S["stocks"]
    period = S.get("year_labels", ["그때", "오늘"])[0]
    inv = S.get("invest_man", 1000)
    tag(img, S.get("thumb_tag") or ("주식 퀴즈" if fmt == "quiz" else "만약 그때 샀다면?"), acc)
    l1 = S.get("thumb_l1") or f"{period} {inv:,}만원"
    if fmt == "quiz":
        l2 = S.get("thumb_l2") or S.get("hook_l2", "가장 많이 오른 종목은?")
        big = S.get("thumb_big") or "정답은?"
        order = S.get("lineup_order") or [0, 2, 1]
        cards = [(st[i], "ABC"[k]) for k, i in enumerate(order)]
    else:
        l2 = S.get("thumb_l2") or "넣었다면 지금 얼마?"
        big = S.get("thumb_big") or "결과는?"
        cards = [(x, None) for x in sorted(st, key=lambda x: x["name"])]
    big_text(img, W / 2, 330, l1, 150, (255, 255, 255))
    ribbon(img, W / 2, 510, l2, 70, pal[3])
    cw, ch, gap = 310, 500, 26
    x0 = W / 2 - (cw * 3 + gap * 2) / 2 + cw / 2
    for k, (x, let) in enumerate(cards):
        stock_card(img, x0 + k * (cw + gap), 960, cw, ch, x, acc, let)
    big_text(img, W / 2, 1420, big, 210, YEL, stroke=16, angle=4)
    R.paste_c(img, R.emoji("✨", 110), 150, 1330); R.paste_c(img, R.emoji("✨", 90), 940, 1520)
    brand(img)


def outlook(S, img, pal):
    acc = pal[2]; en = S.get("lang") == "en"
    if en or S.get("brand"): BRAND[0] = S.get("brand") or "Korea Stock Insight"
    tag(img, S.get("thumb_tag") or ("KOREA STOCK OUTLOOK" if en else "증권사 전망 정리"), acc)
    shadow_box(img, [W / 2 - 170, 250, W / 2 + 170, 590], 80, (255, 255, 255, 255))
    R.paste_c(img, R.emoji(S.get("emoji", "📈"), 220), W / 2, 420)
    big_text(img, W / 2, 760, S.get("thumb_l1") or S["name"], 170, (255, 255, 255))
    ribbon(img, W / 2, 930, S.get("thumb_l2") or ("What's next?" if en else "앞으로 어떻게 될까?"), 72, pal[3])
    chips = S.get("thumb_chips") or ([("🎯", "Price target?"), ("📈", "Tailwinds?"), ("📉", "Risks?")] if en else [("🎯", "목표주가 ?"), ("📈", "호재는?"), ("📉", "리스크는?")])
    for k, (em, t) in enumerate(chips):
        y = 1135 + k * 150
        shadow_box(img, [190, y - 58, W - 190, y + 58], 58, (255, 255, 255, 255), blur=14, off=(0, 10))
        R.paste_c(img, R.emoji(em, 74), 280, y)
        R.txt(img, W / 2 + 40, y, t, 62, INK)
    big_text(img, W / 2, 1610, S.get("thumb_big") or ("Bull or Bear?" if en else "오른다 vs 내린다"), 120, YEL, stroke=14, angle=3)
    brand(img)


def top10(S, img, pal):
    acc = pal[2]
    tag(img, S.get("thumb_tag") or "주식 순위", acc)
    topic = S.get("thumb_l1") or S.get("topic") or S.get("hook_top", "")
    big_text(img, W / 2, 320, topic, 120, (255, 255, 255))
    big_text(img, W / 2, 530, "TOP 10", 230, YEL, stroke=16, angle=-3)
    for k in range(5):  # blank ranking bars, longest first
        y = 800 + k * 125; w = 720 - k * 110
        shadow_box(img, [170, y - 44, 170 + w, y + 44], 44, (255, 255, 255, 255) if k else YEL + (255,), blur=12,
                   off=(0, 8))
        badge(img, 120, y, 44, INK if k else acc, str(k + 1), 50, YEL if k else (255, 255, 255))
        R.txt(img, 170 + w - 60, y, "?", 66, acc if k else INK)
    big_text(img, W / 2, 1510, S.get("thumb_big") or "1위는?", 210, YEL, stroke=16, angle=4)
    R.paste_c(img, R.emoji("🏆", 120), 930, 1350)
    brand(img)


def main(spec, out, palette=None):
    S = json.load(open(spec, encoding="utf-8"))
    R.apply_theme("night")  # sans fonts
    names = list(PALETTES)
    name = palette or S.get("thumb_palette") or names[int(hashlib.md5(os.path.basename(out).encode()).hexdigest(), 16) % len(names)]
    if name not in PALETTES: sys.exit(f"unknown palette {name}; choose from {', '.join(names)}")
    pal = PALETTES[name]
    img = background(pal, seed=len(out))
    if "stocks" in S: whatif(S, img, pal)
    elif "targets" in S: outlook(S, img, pal)
    elif "items" in S: top10(S, img, pal)
    else: sys.exit("unknown spec type")
    img.convert("RGB").save(out, "JPEG", quality=90, optimize=True)
    print("thumb:", out, "palette", name, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
