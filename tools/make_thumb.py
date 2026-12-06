"""Spoiler-free YouTube thumbnail (1080x1920 JPG, < 2MB) for any of the three series.
usage: python3 tools/make_thumb.py SPEC.json OUT.jpg [theme]
- whatif (spec has "stocks"): "<기간> 1,000만원 넣었다면?" + the 3 candidates with "?" - never shows results/answer.
  quiz format shows the question + A/B/C options in lineup order.
- outlook (spec has "targets"): stock name + "주가 전망" + 목표주가?/호재/리스크 chips - no numbers.
- top10 (spec has "items"): topic + "TOP 10" + blank ranking bars with "?" - never shows #1.
Optional spec overrides: thumb_l1, thumb_l2 (headline lines), thumb_big (bottom call-out), thumb_tag (top pill).
Theme = spec theme (whatif/outlook) or argv[3] (top10 has no theme; default 'night').
Upload with Zapier YouTube action upload_video_thumbnail after the video upload (needs a raw URL of the JPG).
"""
import json, os, sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_story as R  # noqa: E402

W, H = R.W, R.H


def outlined(img, cx, cy, text, size, fill, maxw=W - 90):
    R.txt(img, cx, cy, text, size, fill, stroke=10, sfill=R.T["big_stroke"] if R.T["big_stroke"] else (0, 0, 0),
          maxw=maxw)


def qmark_card(img, cx, cy, w, h, em, name, letter=None):
    R.card(img, [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], r=46)
    R.paste_c(img, R.emoji(em, 150), cx, cy - h / 2 + 120)
    R.txt(img, cx, cy + 40, name, 58, R.WHITE, maxw=w - 30)
    R.txt(img, cx, cy + h / 2 - 85, "?", 120, R.GOLD, stroke=6, sfill=R.T["big_stroke"])
    if letter:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([cx - w / 2 - 10, cy - h / 2 - 10, cx - w / 2 + 80, cy - h / 2 + 80],
                                    fill=R.GOLD + (255,))
        img.alpha_composite(lay)
        R.txt(img, cx - w / 2 + 35, cy - h / 2 + 35, letter, 56, R.NAVY)


def brand(img):
    R.pill(img, W / 2, H - 150, "주식의 원리", 50, R.T["cta"] + (255,), (255, 255, 255))


def whatif(S, img):
    fmt = S.get("format", "classic")
    st = S["stocks"]
    period = S.get("year_labels", ["그때", "오늘"])[0]
    inv = S.get("invest_man", 1000)
    R.pill(img, W / 2, 170, S.get("thumb_tag") or ("퀴즈" if fmt == "quiz" else "만약 그때 샀다면?"), 54,
           R.GOLD + (255,), R.NAVY)
    if fmt == "quiz":
        l1 = S.get("thumb_l1") or f"{period} {inv:,}만원"
        l2 = S.get("thumb_l2") or S.get("hook_l2", "가장 많이 오른 종목은?")
        big = S.get("thumb_big") or "정답은?"
        order = S.get("lineup_order") or [0, 2, 1]
        cards = [(st[i], "ABC"[k]) for k, i in enumerate(order)]
    else:
        l1 = S.get("thumb_l1") or f"{period} {inv:,}만원"
        l2 = S.get("thumb_l2") or "넣었다면 지금은?"
        big = S.get("thumb_big") or "결과는?"
        cards = [(x, None) for x in sorted(st, key=lambda x: x["name"])]  # 가나다순: reveal order would hint the answer
    outlined(img, W / 2, 360, l1, 140, R.WHITE)
    outlined(img, W / 2, 520, l2, 92, R.GOLD)
    cw, ch, gap = 310, 520, 30
    x0 = W / 2 - (cw * 3 + gap * 2) / 2 + cw / 2
    for k, (x, let) in enumerate(cards):
        qmark_card(img, x0 + k * (cw + gap), 950, cw, ch, x["emoji"], x["name"], let)
    outlined(img, W / 2, 1420, big, 190, R.GOLD)
    brand(img)


def outlook(S, img):
    R.pill(img, W / 2, 170, S.get("thumb_tag") or "증권사 전망 정리", 54, R.GOLD + (255,), R.NAVY)
    R.paste_c(img, R.emoji(S.get("emoji", "📈"), 260), W / 2, 450)
    outlined(img, W / 2, 720, S.get("thumb_l1") or S["name"], 170, R.WHITE)
    outlined(img, W / 2, 900, S.get("thumb_l2") or "앞으로 어떻게 될까?", 100, R.GOLD)
    chips = [("🎯", "목표주가 ?"), ("📈", "호재"), ("📉", "리스크")]
    for k, (em, t) in enumerate(chips):
        y = 1110 + k * 140
        R.card(img, [200, y - 55, W - 200, y + 55], r=55)
        R.paste_c(img, R.emoji(em, 70), 290, y)
        R.txt(img, W / 2 + 30, y, t, 62, R.WHITE)
    outlined(img, W / 2, 1560, S.get("thumb_big") or "오른다 vs 내린다", 110, R.GOLD)
    brand(img)


def top10(S, img):
    R.pill(img, W / 2, 170, S.get("thumb_tag") or "주식 순위", 54, R.GOLD + (255,), R.NAVY)
    topic = S.get("thumb_l1") or S.get("topic") or S.get("hook_top", "")
    outlined(img, W / 2, 360, topic, 120, R.WHITE)
    outlined(img, W / 2, 560, "TOP 10", 210, R.GOLD)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(5):  # blank ranking bars, longest first
        y = 800 + k * 120
        w = 760 - k * 120
        d.rounded_rectangle([150, y - 40, 150 + w, y + 40], 40, fill=(R.GOLD if k == 0 else R.MINT) + (230 if k == 0 else 150,))
    img.alpha_composite(lay)
    for k in range(5):
        y = 800 + k * 120
        R.txt(img, 110, y, str(k + 1), 56, R.WHITE)
        R.txt(img, 150 + 760 - k * 120 + 60, y, "?", 72, R.GOLD if k == 0 else R.WHITE, stroke=5,
              sfill=R.T["big_stroke"])
    outlined(img, W / 2, 1530, S.get("thumb_big") or "1위는?", 190, R.GOLD)
    brand(img)


def main(spec, out, theme=None):
    S = json.load(open(spec, encoding="utf-8"))
    R.apply_theme(S.get("theme") or theme or "night")
    img = R.make_bg(R.T["bg1"], seed=7)
    if "stocks" in S: whatif(S, img)
    elif "targets" in S: outlook(S, img)
    elif "items" in S: top10(S, img)
    else: sys.exit("unknown spec type")
    img.convert("RGB").save(out, "JPEG", quality=90, optimize=True)
    print("thumb:", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
