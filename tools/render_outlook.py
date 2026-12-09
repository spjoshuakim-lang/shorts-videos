"""'주식 전망' (stock outlook) narrated Shorts renderer - one stock, what analysts expect, pros/risks, checkpoints.
Uses the visual themes and helpers of render_story.py.
usage: python3 render_outlook.py spec.json voice_dir out_dir      (STILLS_ONLY=1 for preview stills only)
Writes out_dir/video.mp4 (silent), out_dir/timeline.json, stills out_dir/p0.png (first frame), p1..p8 (scene ends).

spec keys (see example_spec_outlook.json):
  theme, name, emoji, asof ("2026.12.4 종가"), price (int won), ytd_pct (float, this year %), low52, high52 (won)
  hook_tag ("주식 전망"), hook_title ("삼성전자"), hook_q ("2027년, 증권사 전망은?")
  targets: {avg, high, low, n, label?}   (won; n = analysts in the consensus; label overrides "애널리스트 n명 평균")
  earnings: {title ("영업이익 전망"), unit ("조원"), note? (subtitle: whose estimates), rows: [[label, value, is_estimate(bool)], ...]}
            2-4 rows, values > 0
  bulls: [3 short strings]  bears: [3 short strings]   (each <= ~16 chars so it fits one line)
  checks: [[when, what], ...]  2-3 upcoming events (e.g. ["1월 말", "4분기 실적 발표"])
  cta_top, vote: ["오른다", "내린다"], source, disclaimer
  -- market / index outlooks ('1월 주식 전망', '2027년 주식 전망'): same 8 scenes, all optional keys --
  unit ("원" default; "pt" for an index), decimals (0 default; 2 for an index level)
  labels: {hook_price ("현재가"), now ("지금 주가는?"), ytd ("올해"), range ("52주 범위에서 지금 위치"),
           targets ("증권사 목표주가"), low ("최저 목표"), high ("최고 목표"), gap ("현재가보다"),
           note ("애널리스트 의견일 뿐, 실제 주가와 다를 수 있어요")}
  e.g. KOSPI 2027 band: unit "pt", decimals 2, labels {now: "지금 코스피는?", targets: "증권사 2027 코스피 밴드",
       low: "밴드 하단", high: "밴드 상단", gap: "현재보다"}, targets {avg, high, low, n, label: "증권사 9곳 상단 평균"}
  thumb_chips: [[emoji, text] x3] overrides the thumbnail chips (default 목표주가?/호재는?/리스크는?)
  lang: "en" -> English fixed words (X_EN, L_EN), prices as ₩161,800 / "4,950.12 pt"; ui{key: text} overrides X_EN keys
  captions: {v1..v8}, voice: {v1..v8: [spoken, asr_ref]}   (same rules as render_story.py)
Scenes / voice: s1 hook(v1) s2 where it is now(v2) s3 analyst targets(v3) s4 earnings(v4) s5 positives(v5)
                s6 risks(v6) s7 checkpoints(v7) s8 vote+cta(v8)
Never write a prediction or advice of your own: targets/estimates are what brokers published (say so), and both
positives and risks must be shown.
"""
import json, math, os, subprocess, sys, wave
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_story as R

W, H, FPS = R.W, R.H, R.FPS
ease, pop, emoji, paste_c, txt, text_im, card, pill = R.ease, R.pop, R.emoji, R.paste_c, R.txt, R.text_im, R.card, R.pill

UNIT, DEC, EN = "원", 0, False
def won(v):
    num = f"{v:,.{DEC}f}" if DEC else f"{int(round(v)):,}"
    if EN: return f"₩{num}" if UNIT in ("원", "₩", "KRW") else f"{num} {UNIT}"
    return f"{num}{UNIT}"

# fixed on-screen words; spec "lang": "en" switches to English (spec "labels" can still override L keys)
X_KO = dict(lo="최저", hi="최고", vs_hi="최고가 대비", vs_lo="최저가 대비", avg_n="애널리스트 {n}명 평균", cur="현재", avg="평균",
            est="전망", act="실적", unit_note="단위: {u} · 전망은 증권사 컨센서스", bulls="긍정 요인", bears="리스크",
            dates="체크할 일정", date="일정", vote=["오른다", "내린다"], comment="댓글로 남겨주세요!",
            sub="구독하고 매일 받아보기", blog="자세한 차트 분석: 네이버 '주식의 원리'")
X_EN = dict(lo="52w low", hi="52w high", vs_hi="vs high", vs_lo="vs low", avg_n="Average of {n} analysts", cur="Now", avg="Avg",
            est="Est.", act="Actual", unit_note="Unit: {u} · estimates = broker consensus", bulls="Tailwinds", bears="Risks",
            dates="Key dates", date="DATE", vote=["Bullish", "Bearish"], comment="Tell us in the comments!",
            sub="Subscribe for daily Korea stocks", blog="More charts: blog.naver.com/spjoshuakim")
L_EN = {"hook_price": "Price", "now": "Where is it now?", "ytd": "YTD", "range": "Where it sits in its 52-week range",
        "targets": "Analyst price targets", "low": "Lowest target", "high": "Highest target", "gap": "vs now",
        "note": "Analyst views only - actual prices may differ"}

def main(spec_path, vdir, out):
    S = json.load(open(spec_path, encoding="utf-8")); os.makedirs(out, exist_ok=True)
    global UNIT, DEC, EN
    UNIT, DEC = S.get("unit", "원"), int(S.get("decimals", 0)); EN = S.get("lang") == "en"
    Xs = dict(X_EN if EN else X_KO); Xs.update(S.get("ui", {}))
    L = {"hook_price": "현재가", "now": "지금 주가는?", "ytd": "올해", "range": "52주 범위에서 지금 위치",
         "targets": "증권사 목표주가", "low": "최저 목표", "high": "최고 목표", "gap": "현재가보다",
         "note": "애널리스트 의견일 뿐, 실제 주가와 다를 수 있어요"}
    if EN: L.update(L_EN)
    L.update(S.get("labels", {}))
    CAP = S["captions"]
    vlen = {}
    for k in ["v1", "v2", "v3", "v4", "v5", "v6", "v7", "v8"]:
        with wave.open(f"{vdir}/{k}.wav") as w: vlen[k] = w.getnframes() / w.getframerate()
    R.apply_theme(S.get("theme", "night")); T = R.T
    C = lambda k: getattr(R, k)  # live theme colors: WHITE GRAY GOLD MINT RED NAVY
    BG1, BG2 = R.make_bg(T["bg1"], seed=1), R.make_bg(T["bg2"], seed=2)
    BGR, BGS = R.make_bg(T["bgr"], seed=3), R.make_bg(T["bgs"], chart=False)
    price = S["price"]; tg = S["targets"]

    def header(img, label, y=170):
        pill(img, W / 2, y, label, 44, C("GOLD") + (255,), C("NAVY"))

    def s1(t):  # hook: full content at frame 0
        img = BG1.copy()
        pill(img, W / 2, 230, S["hook_tag"], 48, C("GOLD") + (255,), C("NAVY"))
        paste_c(img, emoji(S["emoji"], 300), W / 2, 560 + 10 * math.sin(t * 4))
        paste_c(img, emoji("🔮", 120), W / 2 + 230, 420 - 8 * math.sin(t * 5))
        txt(img, W / 2, 830, S["hook_title"], 130, C("WHITE"), scale=0.94 + 0.06 * ease(t / 0.3),
            stroke=6, sfill=T["big_stroke"])
        txt(img, W / 2, 990, S["hook_q"], 76, C("GOLD"), scale=1 + 0.04 * math.sin(t * 6))
        txt(img, W / 2, 1110, f"{L['hook_price']} {won(price)} · {S['asof']}", 42, C("GRAY"), bold=False)
        R.caption(img, CAP["v1"], t + 1)
        return img

    def s2(t):  # where the price is now: YTD + 52-week range
        img = BG2.copy(); header(img, L["now"])
        card(img, [70, 260, W - 70, 1290])
        txt(img, W / 2, 380, won(price), 120, C("WHITE"), stroke=3, sfill=T["num_stroke"])
        y = S["ytd_pct"]; col = C("MINT") if y >= 0 else C("RED")
        pill(img, W / 2, 530, f"{L['ytd']} {y:+.1f}%", 60, col + (255,), C("NAVY") if y >= 0 else (255, 255, 255))
        lo, hi = S["low52"], S["high52"]; x0, x1, yb = 160, W - 160, 830
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([x0, yb - 16, x1, yb + 16], 16, fill=C("GRAY") + (110,))
        f = ease((t - 0.3) / 1.0); xp = x0 + (x1 - x0) * (price - lo) / max(1, hi - lo) * f
        d.rounded_rectangle([x0, yb - 16, max(x0 + 32, xp), yb + 16], 16, fill=col + (255,))
        img.alpha_composite(lay)
        txt(img, W / 2, 660, L["range"], 44, C("GRAY"))
        paste_c(img, emoji("📍", 90), xp, yb - 70)
        txt(img, x0 + 40, 920, Xs["lo"], 38, C("GRAY"), bold=False); txt(img, x0 + 40, 980, won(lo), 42, C("WHITE"))
        txt(img, x1 - 40, 920, Xs["hi"], 38, C("GRAY"), bold=False); txt(img, x1 - 40, 980, won(hi), 42, C("WHITE"))
        pos = (price - lo) / max(1, hi - lo) * 100
        txt(img, W / 2, 1150, f"{Xs['vs_hi']} {(price / hi - 1) * 100:+.0f}%  ·  {Xs['vs_lo']} {(price / lo - 1) * 100:+.0f}%",
            44, C("WHITE"), maxw=W - 180)
        R.caption(img, CAP["v2"], t)
        return img

    def s3(t):  # broker target prices
        img = BG2.copy(); header(img, L["targets"])
        card(img, [70, 260, W - 70, 1290])
        txt(img, W / 2, 330, tg.get("label", Xs["avg_n"].format(n=tg["n"])), 44, C("GRAY"))
        f = ease((t - 0.2) / 1.2); avg = price + (tg["avg"] - price) * f
        txt(img, W / 2, 450, won(avg), 120, C("GOLD"), stroke=3, sfill=T["num_stroke"])
        gap = (tg["avg"] / price - 1) * 100
        if f >= 1:
            pill(img, W / 2, 590, f"{L['gap']} {gap:+.0f}%", 56, (C("MINT") if gap >= 0 else C("RED")) + (255,),
                 C("NAVY") if gap >= 0 else (255, 255, 255))
        # horizontal scale: low .. high with current and avg markers
        lo, hi = min(tg["low"], price) * 0.95, max(tg["high"], price) * 1.03
        x0, x1, yb = 150, W - 150, 860
        X = lambda v: x0 + (x1 - x0) * (v - lo) / (hi - lo)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([X(tg["low"]), yb - 14, X(tg["high"]), yb + 14], 14, fill=C("GOLD") + (120,))
        for v, c in ((price, C("WHITE")), (tg["avg"], C("GOLD"))):
            d.ellipse([X(v) - 20, yb - 20, X(v) + 20, yb + 20], fill=c + (255,), outline=T["num_stroke"] + (255,), width=4)
        img.alpha_composite(lay)
        txt(img, X(price), yb - 75, Xs["cur"], 38, C("WHITE")); txt(img, X(tg["avg"]), yb + 75, Xs["avg"], 38, C("GOLD"))
        txt(img, W / 2 - 230, 1060, L["low"], 38, C("GRAY"), bold=False); txt(img, W / 2 - 230, 1120, won(tg["low"]), 46, C("WHITE"))
        txt(img, W / 2 + 230, 1060, L["high"], 38, C("GRAY"), bold=False); txt(img, W / 2 + 230, 1120, won(tg["high"]), 46, C("WHITE"))
        txt(img, W / 2, 1225, L["note"], 32, C("GRAY"), bold=False)
        R.caption(img, CAP["v3"], t)
        return img

    def s4(t):  # earnings estimates
        E = S["earnings"]; img = BG1.copy(); header(img, E["title"])
        rows = E["rows"]; vmax = max(r[1] for r in rows); n = len(rows)
        base, top = 1180, 430; bw = 170; gap = (W - 160 - n * bw) / max(1, n - 1) if n > 1 else 0
        for i, (lab, v, est) in enumerate(rows):
            x = 80 + i * (bw + gap) + bw / 2; a = ease((t - 0.25 * i) / 0.7)
            h = (base - top) * v / vmax * a
            col = C("GOLD") if est else C("GRAY")
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle([x - bw / 2, base - h, x + bw / 2, base], 22, fill=col + (255 if est else 200,))
            if est:  # dashed outline marks an estimate
                for yy in range(int(base - h), int(base), 24):
                    d.line([(x - bw / 2 - 8, yy), (x - bw / 2 - 8, yy + 12)], fill=col + (255,), width=4)
            img.alpha_composite(lay)
            if a > 0.6: txt(img, x, base - h - 50, f"{v:,.1f}", 50, C("WHITE"))
            txt(img, x, base + 50, lab, 42, C("WHITE")); txt(img, x, base + 105, Xs["est"] if est else Xs["act"], 34,
                                                             C("GOLD") if est else C("GRAY"), bold=False)
        txt(img, W / 2, 300, E.get("note", Xs["unit_note"].format(u=E["unit"])), 36, C("GRAY"), bold=False, maxw=W - 120)
        R.caption(img, CAP["v4"], t)
        return img

    def plist(img, t, items, icon, col, title):
        header(img, title)
        for i, s in enumerate(items):
            a = ease((t - 0.25 - 0.45 * i) / 0.4)
            if a <= 0: continue
            y = 420 + i * 260 + (1 - a) * 50
            card(img, [70, y - 105, W - 70, y + 105], outline=col + (160,), width=4)
            paste_c(img, emoji(icon, 100), 170, y, alpha=a)
            im = text_im(s, 58, C("WHITE"), maxw=W - 400)
            paste_c(img, im, 260 + im.width / 2, y, alpha=a)

    def s5(t):
        img = BG2.copy(); plist(img, t, S["bulls"], "✅", C("MINT"), Xs["bulls"]); R.caption(img, CAP["v5"], t); return img
    def s6(t):
        img = BGS.copy(); plist(img, t, S["bears"], "⚠️", C("RED"), Xs["bears"]); R.caption(img, CAP["v6"], t); return img

    def s7(t):
        img = BG1.copy(); header(img, Xs["dates"])
        for i, (when, what) in enumerate(S["checks"]):
            a = ease((t - 0.25 - 0.4 * i) / 0.4)
            if a <= 0: continue
            y = 430 + i * 280
            card(img, [70, y - 115, W - 70, y + 115])
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle([110, y - 85, 330, y + 85], 26, fill=(255, 255, 255, 240))
            d.rounded_rectangle([110, y - 85, 330, y - 30], 26, fill=R.RED + (255,)); d.rectangle([110, y - 55, 330, y - 30], fill=R.RED + (255,))
            img.alpha_composite(lay)
            txt(img, 220, y - 57, Xs["date"], 30, (255, 255, 255))
            txt(img, 220, y + 25, when, 44, R.DARK, maxw=200)
            im = text_im(what, 56, C("WHITE"), maxw=W - 460)
            paste_c(img, im, 380 + im.width / 2, y, alpha=a)
        R.caption(img, CAP["v7"], t)
        return img

    def s8(t):
        img = BGR.copy()
        txt(img, W / 2, 300, S["cta_top"], 90, C("WHITE"), scale=0.92 + 0.08 * ease(t / 0.4))
        up, dn = S.get("vote", Xs["vote"])
        for i, (lab, icon, col) in enumerate(((up, "📈", C("MINT")), (dn, "📉", C("RED")))):
            x = W / 2 + (i * 2 - 1) * 240; sc = 1 + 0.05 * math.sin(t * 5 + i * 3)
            card(img, [x - 200, 470, x + 200, 830], outline=col + (200,), width=6)
            paste_c(img, emoji(icon, 150), x, 600, scale=sc)
            txt(img, x, 750, lab, 60, col)
        txt(img, W / 2, 920, Xs["comment"], 60, C("GOLD"))
        pill(img, W / 2, 1060, Xs["sub"], 56, R.T["cta"] + (255,), (255, 255, 255), padx=50, pady=34)
        txt(img, W / 2, 1200, Xs["blog"], 40, C("GRAY"))
        txt(img, W / 2, 1720, S["source"], 30, C("GRAY"), bold=False, maxw=W - 80)
        txt(img, W / 2, 1770, S["disclaimer"], 30, C("GRAY"), bold=False, maxw=W - 80)
        R.caption(img, CAP["v8"], t)
        return img

    plan = [("s1", s1, "v1", 0.15, 0.35), ("s2", s2, "v2", 0.15, 0.4), ("s3", s3, "v3", 0.15, 0.5),
            ("s4", s4, "v4", 0.15, 0.45), ("s5", s5, "v5", 0.15, 0.45), ("s6", s6, "v6", 0.15, 0.45),
            ("s7", s7, "v7", 0.15, 0.45), ("s8", s8, "v8", 0.15, 0.8)]
    cues = {"s1": [(0, "impact")], "s3": [(0, "tick"), (1.4, "impact")], "s5": [(0.25, "tick"), (0.7, "tick"), (1.15, "tick")],
            "s6": [(0.25, "tick"), (0.7, "tick"), (1.15, "tick")]}
    total = sum(vlen[v] + a + b for _, _, v, a, b in plan)
    tl = {"voices": [], "cues": []}; t0 = 0.0; files = []
    for name, fn, v, pre, post in plan:
        dur = vlen[v] + pre + post
        tl["voices"].append([t0 + pre, f"{vdir}/{v}.wav"])
        tl["cues"] += [[t0 + a, k] for a, k in cues.get(name, [(0, "tick")])]
        files.append(f"{name}.mp4")
        if os.environ.get("STILLS_ONLY"):
            fn(dur - 0.05).convert("RGB").save(f"{out}/p{len(files)}.png"); t0 += dur; continue
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                              "-pix_fmt", "yuv420p", f"{out}/{name}.mp4"], stdin=subprocess.PIPE)
        nfr = int(round(dur * FPS))
        for i in range(nfr):
            img = fn(i / FPS).convert("RGB")
            ImageDraw.Draw(img).rectangle([0, 0, int(W * (t0 + i / FPS) / total), 10], fill=R.GOLD)
            p.stdin.write(img.tobytes())
        p.stdin.close()
        if p.wait() != 0: sys.exit("encode failed " + name)
        fn(dur - 0.05).convert("RGB").save(f"{out}/p{len(files)}.png")
        t0 += nfr / FPS
    s1(0).convert("RGB").save(f"{out}/p0.png")
    if os.environ.get("STILLS_ONLY"): print("stills only"); return
    with open(f"{out}/list.txt", "w") as f: f.writelines(f"file '{x}'\n" for x in files)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt", "-c", "copy",
                    f"{out}/video.mp4"], check=True)
    tl["duration"] = t0; json.dump(tl, open(f"{out}/timeline.json", "w"), ensure_ascii=False)
    print(f"ok duration={t0:.1f}s")

if __name__ == "__main__":
    main(*sys.argv[1:4])
