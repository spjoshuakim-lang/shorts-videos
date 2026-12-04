"""Narrated 'what if you had invested' Shorts renderer with illustrated scenes.
usage: python3 render_story.py spec.json voice_dir out_dir
Writes out_dir/video.mp4 (silent 1080x1920 30fps), out_dir/timeline.json (scene starts, voice files, sfx cues)
and preview stills out_dir/p1.png ... p8.png (one per scene).

spec keys:
  hook_tag, hook_l1, hook_l2, hook_big, years ["2016","2026"], year_labels ["10년 전","오늘"],
  buy_label ("2016년 말"), invest_man (amount in 만원, e.g. 1000)
  voice: {v1: [spoken text in Hangul words, ASR reference text with digits], ... v8}  (used by tts_best.py)
  stocks: [{name, emoji, p0, p1, p0_text, p1_text}]  (order = reveal order, last one is the big reveal)
  lineup_title, suspense_text, compare_title, compare_note,
  cta_top, cta_lines [3], source, disclaimer
  captions: {v1: "...", ... v8: "..."}  on-screen subtitle per narration line
  format: classic | quiz | ranking | spoiler (default classic) - story structure:
         classic  hook(calendar) -> lineup -> 1st -> 2nd -> suspense -> big reveal -> compare -> cta
         quiz     hook "Q." with A/B/C options; lineup shows letters (lineup_order, default [0,2,1] so the answer
                  isn't C); reveal pills "A번"/"정답! B번"; captions/voice should play the quiz (guess, 오답, 정답)
         ranking  stocks must be ordered worst -> best (3위, 2위, 1위); medal podium hook, medals on reveals,
                  podium compare
         spoiler  hook shows the big result first ("1,000만원 -> X, 어떤 종목?"); reveals "후보 1/2" then
                  "정답 공개"; slope-chart compare (same start, different endings)
  compare: optional override of the compare chart: bars | columns | podium | slope
  theme: one of night, paper, neon, forest, sunset, kstock, ocean, gold, cherry, retro, mono, matrix, royal, pop,
         space, autumn, blueprint, chalk (default night) - colors, background
         pattern, fonts, caption style, compare-chart layout and hook emoji all change with it.
         Rotate it every upload (see log.md). Quick preview without encoding: STILLS_ONLY=1 python3 render_story.py ...
Scenes / voice files: s1 hook(v1) s2 lineup(v2) s3 stock0(v3) s4 stock1(v4) s5 suspense(v5)
                      s6 big reveal(v6) s7 compare(v7) s8 cta(v8)
"""
import json, math, os, random, subprocess, sys, wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FE = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
FSB = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"
FSR = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Medium.ttc"
SERIF = False
_fc = {}
def font(size, bold=True):
    k = (size, bold, SERIF)
    if k not in _fc:
        f = (FSB if bold else FSR) if SERIF else (FB if bold else FR)
        _fc[k] = ImageFont.truetype(f, size, index=1)
    return _fc[k]

WHITE, GRAY, GOLD, RED, MINT = (250, 250, 255), (175, 180, 205), (255, 202, 58), (255, 84, 98), (60, 230, 170)
NAVY = (14, 18, 40)
DARK = (14, 18, 40)  # always-dark text on white calendar chips

# ---------------- visual themes (spec["theme"]) ----------------
# fg/sub: main/secondary text, hi: big-reveal & highlight, up: normal gain, dn: loss, cta: subscribe pill,
# ink: text drawn on hi/up-colored pills, bg1 hook+compare, bg2 lineup/reveals/cta, bgr big reveal, bgs suspense
# (each bg = top, bottom, [(x, y, r, color, alpha)]), pattern: chart|grid|dots|neon|rays|candles,
# cap: stroke|box|tape, compare: bars|columns, hook_emoji: two emoji for the hook scene
THEMES = {
    "night": dict(fg=(250, 250, 255), sub=(175, 180, 205), hi=(255, 202, 58), up=(60, 230, 170), dn=(255, 84, 98),
        cta=(255, 84, 98), ink=(14, 18, 40), third=(150, 170, 255),
        bg1=((22, 16, 58), (8, 10, 28), [(240, 380, 300, (120, 70, 255), 110), (900, 1250, 340, (255, 170, 40), 110)]),
        bg2=((10, 26, 52), (6, 10, 24), [(880, 300, 280, (40, 140, 255), 110), (150, 1300, 300, (60, 230, 170), 110)]),
        bgr=((44, 24, 6), (12, 8, 4), [(540, 760, 460, (255, 190, 40), 110), (180, 1500, 260, (255, 90, 60), 110)]),
        bgs=((6, 6, 14), (2, 2, 6), [(540, 760, 260, (90, 90, 140), 110)]),
        pattern="chart", pat_col=(255, 255, 255), cap="stroke", compare="bars", serif=False,
        hook_emoji=("💰", "💸"), chip=(255, 255, 255, 40), panel=(0, 0, 0, 90), card=(255, 255, 255, 22),
        card_line=(255, 255, 255, 50), num_stroke=(0, 0, 0), big_stroke=(60, 30, 0), cap_fg=(250, 250, 255),
        cap_bg=(10, 10, 25)),
    "paper": dict(fg=(28, 30, 48), sub=(100, 100, 115), hi=(212, 36, 48), up=(18, 128, 96), dn=(40, 92, 205),
        cta=(212, 36, 48), ink=(255, 255, 255), third=(120, 110, 160),
        bg1=((250, 245, 232), (234, 224, 204), [(880, 300, 300, (255, 190, 120), 70)]),
        bg2=((246, 242, 234), (228, 222, 210), [(150, 1300, 300, (150, 200, 190), 60)]),
        bgr=((255, 238, 205), (240, 214, 168), [(540, 760, 460, (255, 170, 90), 90)]),
        bgs=((214, 206, 190), (184, 176, 160), [(540, 760, 260, (255, 255, 255), 90)]),
        pattern="grid", pat_col=(60, 60, 80), cap="box", compare="columns", serif=True,
        hook_emoji=("📰", "💵"), chip=(28, 30, 48, 30), panel=(255, 255, 255, 215), card=(255, 255, 255, 170),
        card_line=(28, 30, 48, 45), num_stroke=(255, 255, 255), big_stroke=(255, 255, 255), cap_fg=(255, 255, 255),
        cap_bg=(28, 30, 48)),
    "neon": dict(fg=(255, 255, 255), sub=(165, 172, 215), hi=(0, 238, 255), up=(200, 130, 255), dn=(255, 70, 110),
        cta=(255, 40, 200), ink=(6, 4, 22), third=(255, 120, 220),
        bg1=((10, 4, 26), (2, 2, 8), [(200, 350, 280, (255, 40, 200), 120), (900, 1200, 320, (0, 200, 255), 110)]),
        bg2=((6, 8, 26), (0, 0, 6), [(900, 300, 260, (0, 200, 255), 100), (150, 1250, 300, (160, 60, 255), 110)]),
        bgr=((30, 0, 36), (6, 0, 12), [(540, 760, 460, (255, 40, 200), 120), (540, 1450, 300, (0, 230, 255), 90)]),
        bgs=((4, 2, 10), (0, 0, 2), [(540, 760, 260, (150, 60, 255), 90)]),
        pattern="neon", pat_col=(255, 60, 220), cap="tape", compare="columns", serif=False,
        hook_emoji=("🚀", "💎"), chip=(255, 255, 255, 36), panel=(0, 0, 0, 140), card=(255, 255, 255, 18),
        card_line=(0, 238, 255, 90), num_stroke=(0, 0, 0), big_stroke=(40, 0, 60), cap_fg=(6, 4, 22),
        cap_bg=(0, 238, 255)),
    "forest": dict(fg=(245, 255, 248), sub=(165, 205, 188), hi=(190, 255, 90), up=(90, 215, 255), dn=(255, 112, 100),
        cta=(26, 168, 100), ink=(8, 34, 22), third=(255, 214, 120),
        bg1=((8, 44, 32), (2, 14, 10), [(240, 380, 300, (60, 230, 140), 100), (900, 1250, 320, (200, 255, 120), 80)]),
        bg2=((8, 34, 42), (2, 12, 14), [(880, 300, 280, (40, 200, 200), 90), (150, 1300, 300, (60, 230, 140), 90)]),
        bgr=((36, 48, 8), (8, 14, 4), [(540, 760, 460, (190, 255, 90), 100), (180, 1500, 260, (255, 210, 60), 90)]),
        bgs=((4, 12, 8), (1, 4, 3), [(540, 760, 260, (60, 140, 100), 100)]),
        pattern="dots", pat_col=(200, 255, 220), cap="box", compare="bars", serif=False,
        hook_emoji=("🌱", "💵"), chip=(255, 255, 255, 36), panel=(0, 0, 0, 100), card=(255, 255, 255, 20),
        card_line=(190, 255, 90, 60), num_stroke=(0, 0, 0), big_stroke=(20, 50, 0), cap_fg=(255, 255, 255),
        cap_bg=(4, 20, 12)),
    "sunset": dict(fg=(255, 255, 255), sub=(255, 222, 232), hi=(255, 236, 110), up=(140, 255, 220), dn=(130, 205, 255),
        cta=(255, 70, 110), ink=(70, 20, 60), third=(255, 190, 150),
        bg1=((246, 110, 84), (86, 30, 104), [(540, 520, 360, (255, 210, 90), 120)]),
        bg2=((126, 52, 146), (40, 18, 70), [(880, 300, 280, (255, 120, 150), 100), (150, 1300, 300, (255, 170, 80), 80)]),
        bgr=((255, 140, 60), (140, 36, 70), [(540, 760, 460, (255, 230, 120), 130)]),
        bgs=((40, 14, 40), (10, 4, 14), [(540, 760, 260, (200, 80, 120), 100)]),
        pattern="rays", pat_col=(255, 255, 255), cap="stroke", compare="columns", serif=False,
        hook_emoji=("⏰", "💰"), chip=(255, 255, 255, 50), panel=(40, 10, 40, 120), card=(255, 255, 255, 30),
        card_line=(255, 255, 255, 70), num_stroke=(70, 20, 60), big_stroke=(90, 20, 60), cap_fg=(255, 255, 255),
        cap_bg=(70, 16, 60)),
    "kstock": dict(fg=(240, 242, 246), sub=(150, 156, 168), hi=(255, 72, 80), up=(255, 140, 110), dn=(70, 145, 255),
        cta=(255, 72, 80), ink=(255, 255, 255), third=(200, 205, 215),
        bg1=((22, 24, 30), (8, 9, 12), [(900, 300, 260, (255, 72, 80), 60)]),
        bg2=((18, 20, 26), (7, 8, 11), [(150, 1300, 300, (70, 145, 255), 50)]),
        bgr=((44, 10, 14), (12, 4, 6), [(540, 760, 460, (255, 60, 70), 110)]),
        bgs=((6, 6, 8), (2, 2, 3), [(540, 760, 260, (120, 120, 140), 80)]),
        pattern="candles", pat_col=(255, 255, 255), cap="box", compare="bars", serif=False,
        hook_emoji=("📈", "🕰️"), chip=(255, 255, 255, 30), panel=(0, 0, 0, 120), card=(255, 255, 255, 16),
        card_line=(255, 255, 255, 40), num_stroke=(0, 0, 0), big_stroke=(60, 0, 0), cap_fg=(255, 255, 255),
        cap_bg=(0, 0, 0)),
    "ocean": dict(fg=(12, 36, 80), sub=(80, 100, 140), hi=(255, 84, 56), up=(0, 140, 200), dn=(70, 100, 220),
        cta=(0, 118, 220), ink=(255, 255, 255), third=(120, 140, 190),
        bg1=((236, 246, 255), (196, 222, 250), [(880, 320, 300, (255, 255, 255), 140), (180, 1300, 320, (120, 200, 255), 80)]),
        bg2=((240, 248, 255), (206, 228, 250), [(150, 300, 260, (255, 255, 255), 140)]),
        bgr=((255, 240, 230), (255, 208, 186), [(540, 760, 460, (255, 255, 255), 150)]),
        bgs=((190, 210, 232), (156, 178, 206), [(540, 760, 260, (255, 255, 255), 110)]),
        pattern="waves", pat_col=(0, 100, 200), cap="stroke", compare="bars", serif=False,
        hook_emoji=("🧭", "💵"), chip=(12, 36, 80, 28), panel=(255, 255, 255, 220), card=(255, 255, 255, 170),
        card_line=(12, 36, 80, 40), num_stroke=(255, 255, 255), big_stroke=(255, 255, 255), cap_fg=(12, 36, 80),
        cap_bg=(255, 255, 255)),
    "gold": dict(fg=(250, 244, 225), sub=(182, 170, 142), hi=(232, 192, 92), up=(214, 216, 222), dn=(222, 92, 82),
        cta=(186, 146, 56), ink=(24, 18, 8), third=(196, 136, 90),
        bg1=((24, 21, 16), (4, 4, 3), [(540, 300, 320, (232, 192, 92), 60)]),
        bg2=((18, 17, 15), (3, 3, 3), [(900, 1300, 300, (232, 192, 92), 45)]),
        bgr=((40, 32, 14), (6, 5, 2), [(540, 760, 460, (240, 200, 100), 110)]),
        bgs=((6, 6, 5), (1, 1, 1), [(540, 760, 260, (120, 100, 60), 80)]),
        pattern="diagonal", pat_col=(232, 192, 92), cap="stroke", compare="columns", serif=True,
        hook_emoji=("👑", "💰"), chip=(232, 192, 92, 40), panel=(0, 0, 0, 140), card=(232, 192, 92, 16),
        card_line=(232, 192, 92, 90), num_stroke=(0, 0, 0), big_stroke=(50, 36, 0), cap_fg=(250, 244, 225),
        cap_bg=(0, 0, 0)),
    "cherry": dict(fg=(74, 30, 52), sub=(150, 100, 124), hi=(226, 46, 108), up=(30, 146, 128), dn=(80, 110, 220),
        cta=(226, 46, 108), ink=(255, 255, 255), third=(190, 130, 200),
        bg1=((255, 242, 247), (250, 212, 228), [(880, 320, 300, (255, 255, 255), 150), (160, 1300, 320, (255, 170, 200), 90)]),
        bg2=((255, 246, 250), (246, 222, 234), [(150, 300, 260, (255, 200, 220), 90)]),
        bgr=((255, 232, 240), (255, 196, 216), [(540, 760, 460, (255, 255, 255), 160)]),
        bgs=((226, 196, 210), (196, 166, 182), [(540, 760, 260, (255, 255, 255), 110)]),
        pattern="petals", pat_col=(255, 140, 180), cap="box", compare="columns", serif=False,
        hook_emoji=("🌸", "💰"), chip=(120, 40, 80, 26), panel=(255, 255, 255, 220), card=(255, 255, 255, 170),
        card_line=(226, 46, 108, 60), num_stroke=(255, 255, 255), big_stroke=(255, 255, 255), cap_fg=(255, 255, 255),
        cap_bg=(120, 40, 80)),
    "retro": dict(fg=(255, 240, 212), sub=(214, 186, 150), hi=(255, 176, 40), up=(120, 206, 176), dn=(236, 84, 60),
        cta=(226, 92, 40), ink=(50, 26, 10), third=(236, 130, 90),
        bg1=((70, 40, 22), (30, 17, 9), [(540, 500, 340, (255, 140, 40), 80)]),
        bg2=((58, 36, 22), (26, 16, 9), [(880, 300, 260, (255, 176, 40), 60)]),
        bgr=((96, 48, 14), (34, 16, 6), [(540, 760, 460, (255, 176, 40), 120)]),
        bgs=((20, 12, 6), (6, 4, 2), [(540, 760, 260, (140, 90, 40), 90)]),
        pattern="stripes", pat_col=(255, 176, 40), cap="tape", compare="bars", serif=True,
        hook_emoji=("📺", "💵"), chip=(255, 240, 212, 36), panel=(0, 0, 0, 110), card=(255, 240, 212, 20),
        card_line=(255, 176, 40, 80), num_stroke=(40, 20, 6), big_stroke=(60, 24, 0), cap_fg=(50, 26, 10),
        cap_bg=(255, 176, 40)),
    "mono": dict(fg=(20, 22, 28), sub=(105, 110, 120), hi=(255, 92, 0), up=(40, 44, 56), dn=(40, 100, 230),
        cta=(20, 22, 28), ink=(255, 255, 255), third=(150, 155, 165),
        bg1=((250, 250, 251), (228, 230, 235), []), bg2=((246, 247, 249), (232, 234, 238), []),
        bgr=((255, 246, 238), (250, 228, 210), [(540, 760, 420, (255, 200, 150), 70)]),
        bgs=((210, 212, 218), (180, 182, 190), []),
        pattern="minimal", pat_col=(20, 22, 28), cap="box", compare="columns", serif=False,
        hook_emoji=("🧊", "💵"), chip=(20, 22, 28, 22), panel=(255, 255, 255, 230), card=(255, 255, 255, 200),
        card_line=(20, 22, 28, 40), num_stroke=(255, 255, 255), big_stroke=(255, 255, 255), cap_fg=(255, 255, 255),
        cap_bg=(20, 22, 28)),
    "matrix": dict(fg=(214, 255, 224), sub=(96, 176, 118), hi=(0, 255, 120), up=(170, 255, 210), dn=(255, 96, 96),
        cta=(0, 170, 80), ink=(0, 20, 8), third=(110, 200, 150),
        bg1=((0, 14, 6), (0, 0, 0), [(540, 400, 300, (0, 200, 90), 50)]), bg2=((0, 10, 4), (0, 0, 0), []),
        bgr=((0, 30, 12), (0, 2, 1), [(540, 760, 460, (0, 255, 120), 80)]), bgs=((0, 4, 2), (0, 0, 0), []),
        pattern="code", pat_col=(0, 255, 120), cap="tape", compare="bars", serif=False,
        hook_emoji=("🖥️", "💸"), chip=(0, 255, 120, 30), panel=(0, 0, 0, 170), card=(0, 255, 120, 14),
        card_line=(0, 255, 120, 90), num_stroke=(0, 0, 0), big_stroke=(0, 40, 10), cap_fg=(0, 20, 8),
        cap_bg=(0, 255, 120)),
    "royal": dict(fg=(255, 250, 255), sub=(200, 180, 225), hi=(255, 212, 80), up=(130, 220, 255), dn=(255, 104, 124),
        cta=(150, 60, 220), ink=(40, 10, 60), third=(230, 160, 255),
        bg1=((48, 14, 82), (14, 4, 28), [(540, 300, 320, (170, 80, 255), 90)]),
        bg2=((40, 12, 70), (12, 4, 24), [(150, 1300, 300, (255, 212, 80), 45)]),
        bgr=((70, 20, 90), (18, 4, 26), [(540, 760, 460, (255, 212, 80), 110)]),
        bgs=((14, 4, 22), (4, 1, 8), [(540, 760, 260, (120, 60, 180), 90)]),
        pattern="diamonds", pat_col=(255, 212, 80), cap="stroke", compare="columns", serif=True,
        hook_emoji=("🏆", "💎"), chip=(255, 255, 255, 34), panel=(20, 0, 40, 140), card=(255, 255, 255, 18),
        card_line=(255, 212, 80, 80), num_stroke=(30, 0, 50), big_stroke=(60, 20, 0), cap_fg=(255, 255, 255),
        cap_bg=(40, 8, 60)),
    "pop": dict(fg=(20, 20, 24), sub=(90, 70, 30), hi=(230, 30, 90), up=(0, 120, 200), dn=(120, 60, 200),
        cta=(230, 30, 90), ink=(255, 255, 255), third=(40, 40, 50),
        bg1=((255, 222, 40), (255, 170, 0), []), bg2=((255, 236, 120), (255, 200, 60), []),
        bgr=((255, 120, 170), (240, 60, 120), [(540, 760, 460, (255, 230, 120), 120)]),
        bgs=((236, 196, 70), (196, 146, 36), []),
        pattern="halftone", pat_col=(20, 20, 24), cap="box", compare="bars", serif=False,
        hook_emoji=("🎯", "💵"), chip=(20, 20, 24, 40), panel=(255, 255, 255, 235), card=(255, 255, 255, 190),
        card_line=(20, 20, 24, 255), num_stroke=(255, 255, 255), big_stroke=(255, 255, 255), cap_fg=(255, 255, 255),
        cap_bg=(20, 20, 24)),
    "space": dict(fg=(245, 248, 255), sub=(160, 172, 210), hi=(255, 186, 84), up=(130, 200, 255), dn=(255, 104, 124),
        cta=(90, 90, 255), ink=(10, 10, 30), third=(200, 160, 255),
        bg1=((10, 10, 34), (0, 0, 6), [(260, 420, 320, (110, 60, 220), 90), (860, 1150, 300, (40, 120, 255), 80)]),
        bg2=((6, 8, 28), (0, 0, 6), [(860, 300, 260, (80, 60, 200), 70)]),
        bgr=((26, 14, 46), (2, 2, 8), [(540, 760, 460, (255, 170, 80), 90), (200, 400, 220, (120, 80, 255), 80)]),
        bgs=((2, 2, 8), (0, 0, 2), []),
        pattern="stars", pat_col=(255, 255, 255), cap="box", compare="columns", serif=False,
        hook_emoji=("🪐", "💰"), chip=(255, 255, 255, 30), panel=(0, 0, 20, 140), card=(255, 255, 255, 16),
        card_line=(130, 200, 255, 70), num_stroke=(0, 0, 0), big_stroke=(60, 30, 0), cap_fg=(255, 255, 255),
        cap_bg=(16, 16, 50)),
    "autumn": dict(fg=(255, 246, 232), sub=(230, 196, 170), hi=(255, 204, 72), up=(186, 232, 124), dn=(255, 112, 92),
        cta=(214, 80, 30), ink=(60, 24, 6), third=(240, 150, 90),
        bg1=((128, 54, 22), (42, 16, 8), [(880, 320, 300, (255, 150, 40), 90)]),
        bg2=((96, 44, 22), (34, 14, 8), [(160, 1300, 300, (255, 120, 40), 70)]),
        bgr=((150, 70, 16), (46, 18, 6), [(540, 760, 460, (255, 204, 72), 120)]),
        bgs=((26, 10, 4), (8, 3, 1), [(540, 760, 260, (150, 70, 30), 90)]),
        pattern="leaves", pat_col=(255, 255, 255), cap="stroke", compare="bars", serif=False,
        hook_emoji=("🍁", "💰"), chip=(255, 255, 255, 36), panel=(30, 10, 0, 120), card=(255, 255, 255, 22),
        card_line=(255, 204, 72, 70), num_stroke=(50, 20, 0), big_stroke=(70, 30, 0), cap_fg=(255, 255, 255),
        cap_bg=(60, 20, 4)),
    "blueprint": dict(fg=(255, 255, 255), sub=(176, 206, 245), hi=(255, 230, 80), up=(140, 232, 255), dn=(255, 128, 128),
        cta=(255, 120, 60), ink=(8, 34, 90), third=(200, 220, 255),
        bg1=((22, 72, 156), (8, 36, 96), []), bg2=((18, 64, 146), (8, 32, 88), []),
        bgr=((30, 82, 170), (10, 40, 104), [(540, 760, 460, (120, 190, 255), 90)]),
        bgs=((8, 30, 76), (4, 16, 44), []),
        pattern="blueprint", pat_col=(255, 255, 255), cap="box", compare="columns", serif=False,
        hook_emoji=("📐", "💵"), chip=(255, 255, 255, 36), panel=(4, 24, 70, 150), card=(255, 255, 255, 18),
        card_line=(255, 255, 255, 90), num_stroke=(4, 24, 70), big_stroke=(4, 24, 70), cap_fg=(255, 255, 255),
        cap_bg=(4, 24, 70)),
    "chalk": dict(fg=(244, 244, 236), sub=(180, 184, 176), hi=(255, 232, 120), up=(150, 222, 255), dn=(255, 156, 150),
        cta=(230, 110, 90), ink=(40, 44, 40), third=(255, 190, 220),
        bg1=((54, 60, 62), (32, 36, 38), []), bg2=((50, 56, 58), (30, 34, 36), []),
        bgr=((62, 66, 60), (34, 36, 32), [(540, 760, 420, (255, 232, 120), 60)]),
        bgs=((24, 26, 28), (10, 11, 12), []),
        pattern="chalk", pat_col=(255, 255, 255), cap="stroke", compare="bars", serif=False,
        hook_emoji=("✏️", "💰"), chip=(255, 255, 255, 30), panel=(0, 0, 0, 80), card=(255, 255, 255, 16),
        card_line=(255, 255, 255, 70), num_stroke=(30, 34, 36), big_stroke=(30, 34, 36), cap_fg=(255, 255, 255),
        cap_bg=(30, 34, 36)),
}
T = THEMES["night"]
def apply_theme(name):
    global T, WHITE, GRAY, GOLD, RED, MINT, NAVY, SERIF
    if name not in THEMES: sys.exit(f"unknown theme {name}; choose from {', '.join(THEMES)}")
    T = THEMES[name]
    WHITE, GRAY, GOLD, MINT, RED, NAVY, SERIF = T["fg"], T["sub"], T["hi"], T["up"], T["dn"], T["ink"], T["serif"]
    _fc.clear(); _tc.clear()

def ease(t): t = max(0., min(1., t)); return 1 - (1 - t) ** 3
def pop(t):
    t = max(0., min(1., t)); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

_ec = {}
def emoji(ch, size):
    k = (ch, size)
    if k not in _ec:
        f = ImageFont.truetype(FE, 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
        im = im.crop(im.getbbox())
        s = size / max(im.size)
        _ec[k] = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    return _ec[k]

def paste_c(img, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01: return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if alpha < 1.0:
        im = im.copy(); a = im.getchannel("A").point(lambda v: int(v * alpha)); im.putalpha(a)
    img.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)

def fit(d, text, size, maxw, bold=True):
    while size > 20 and d.textlength(text, font=font(size, bold)) > maxw: size -= 2
    return font(size, bold)

_tc = {}
def text_im(text, size, fill, maxw=W - 100, bold=True, stroke=0, sfill=(0, 0, 0)):
    k = (text, size, fill, maxw, bold, stroke, sfill)
    if k not in _tc:
        d0 = ImageDraw.Draw(Image.new("RGB", (1, 1)))
        f = fit(d0, text, size, maxw, bold)
        bb = d0.textbbox((0, 0), text, font=f, stroke_width=stroke)
        im = Image.new("RGBA", (bb[2] - bb[0] + 24, bb[3] - bb[1] + 24), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((12 - bb[0], 12 - bb[1]), text, font=f, fill=fill,
                                stroke_width=stroke, stroke_fill=sfill)
        _tc[k] = im
    return _tc[k]

def txt(img, cx, cy, text, size, fill, scale=1.0, alpha=1.0, **kw):
    paste_c(img, text_im(text, size, fill, **kw), cx, cy, scale, alpha)

def gradient(top, bot):
    g = Image.new("RGB", (1, H))
    for y in range(H):
        t = y / (H - 1)
        g.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    return g.resize((W, H))

def glow(img, cx, cy, r, col, a=110):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (a,))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(r / 2.2)))

def make_bg(spec, chart=True, seed=0):
    top, bot, glows = spec
    img = gradient(top, bot).convert("RGBA")
    for x, y, r, c, a in glows: glow(img, x, y, r, c, a)
    if not chart: return img
    pat, pc = T["pattern"], T["pat_col"]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rnd = random.Random(seed)
    if pat == "chart":  # faint rising chart line + grid
        for y in range(0, H, 120): d.line([(0, y), (W, y)], fill=pc + (10,))
        pts = []; y = 1500
        for x in range(-20, W + 60, 60):
            y -= rnd.uniform(-35, 70); pts.append((x, y))
        d.line(pts, fill=pc + (28,), width=8, joint="curve")
    elif pat == "grid":  # graph paper + hand-drawn trend line
        for y in range(0, H, 54): d.line([(0, y), (W, y)], fill=pc + (16 if y % 270 else 30,))
        for x in range(0, W, 54): d.line([(x, 0), (x, H)], fill=pc + (16 if x % 270 else 30,))
        pts = []; y = 1650
        for x in range(-20, W + 80, 80):
            y -= rnd.uniform(-30, 80); pts.append((x, y))
        d.line(pts, fill=(212, 36, 48, 40), width=6, joint="curve")
    elif pat == "dots":
        for yy in range(30, H, 60):
            for xx in range(30 + (30 if (yy // 60) % 2 else 0), W, 60):
                d.ellipse([xx - 4, yy - 4, xx + 4, yy + 4], fill=pc + (22,))
    elif pat == "neon":  # synthwave perspective floor + horizon
        hy = 1380
        d.line([(0, hy), (W, hy)], fill=pc + (90,), width=3)
        for i in range(-12, 13): d.line([(W / 2 + i * 30, hy), (W / 2 + i * 260, H)], fill=pc + (55,), width=2)
        k = 0
        while True:
            yy = hy + 8 * (1.45 ** k); k += 1
            if yy > H: break
            d.line([(0, yy), (W, yy)], fill=pc + (55,), width=2)
        for i in range(40):
            x, y = rnd.uniform(0, W), rnd.uniform(0, hy - 100); s = rnd.choice([2, 3, 4])
            d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 255, 255, rnd.randint(40, 120)))
    elif pat == "rays":  # soft sunburst
        cx, cy = W / 2, 760
        for i in range(24):
            if i % 2: continue
            a0, a1 = i * math.pi / 12, (i + 1) * math.pi / 12
            d.polygon([(cx, cy), (cx + 2600 * math.cos(a0), cy + 2600 * math.sin(a0)),
                       (cx + 2600 * math.cos(a1), cy + 2600 * math.sin(a1))], fill=pc + (14,))
    elif pat == "waves":
        for k in range(9):
            y0 = 1200 + k * 90; pts = [(x, y0 + 26 * math.sin(x / 120 + k)) for x in range(-20, W + 40, 20)]
            d.line(pts, fill=pc + (18 + k * 3,), width=4, joint="curve")
    elif pat == "diagonal":  # thin art-deco diagonals + frame
        for x in range(-H, W, 90): d.line([(x, H), (x + H, 0)], fill=pc + (12,), width=2)
        d.rectangle([30, 30, W - 30, H - 30], outline=pc + (70,), width=3)
        d.rectangle([44, 44, W - 44, H - 44], outline=pc + (35,), width=1)
    elif pat == "petals":
        for i in range(70):
            x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(6, 16)
            d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=pc + (rnd.randint(30, 70),))
        for i in range(6):
            x, y = rnd.uniform(60, W - 60), rnd.uniform(1600, H - 40)
            for k in range(5):
                a = k * 2 * math.pi / 5; px, py = x + 18 * math.cos(a), y + 18 * math.sin(a)
                d.ellipse([px - 14, py - 14, px + 14, py + 14], fill=pc + (60,))
    elif pat == "stripes":  # 70s rainbow stripes
        for k, c in enumerate([(255, 176, 40), (236, 120, 40), (214, 70, 40), (140, 60, 30)]):
            d.rectangle([0, 1800 + k * 28, W, 1822 + k * 28], fill=c + (120,))
            d.rectangle([0, 60 + k * 18, W, 70 + k * 18], fill=c + (70,))
    elif pat == "minimal":
        d.line([(60, 60), (60, H - 60)], fill=pc + (40,), width=2); d.line([(60, H - 60), (W - 60, H - 60)], fill=pc + (40,), width=2)
        for y in range(160, H - 60, 100): d.line([(60, y), (78, y)], fill=pc + (40,), width=2)
    elif pat == "code":  # falling digits
        fm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 26)
        for x in range(12, W, 34):
            y0 = rnd.uniform(-400, H); n = rnd.randint(8, 26)
            for k in range(n):
                d.text((x, y0 + k * 30), rnd.choice("0123456789$%+-"), font=fm, fill=pc + (int(10 + 60 * k / n),))
    elif pat == "diamonds":
        for yy in range(0, H + 120, 120):
            for xx in range(0, W + 120, 120):
                cx = xx + (60 if (yy // 120) % 2 else 0)
                d.polygon([(cx, yy - 50), (cx + 50, yy), (cx, yy + 50), (cx - 50, yy)], outline=pc + (44,), width=2)
    elif pat == "halftone":  # pop-art dots, bigger toward bottom-right
        for yy in range(0, H, 34):
            for xx in range(0, W, 34):
                r = 2 + 9 * max(0, (xx / W + yy / H) - 0.9)
                if r > 2.2: d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=pc + (40,))
    elif pat == "stars":
        for i in range(160):
            x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice([1, 1, 2, 2, 3])
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rnd.randint(50, 170)))
        d.ellipse([-120, 1640, 260, 2020], fill=(140, 110, 220, 70))
        d.ellipse([-260, 1790, 400, 1870], outline=(220, 200, 255, 80), width=5)
    elif pat == "leaves":
        for i in range(14):
            paste_c(lay, emoji(rnd.choice(["🍁", "🍂"]), rnd.randint(50, 90)), rnd.uniform(0, W), rnd.uniform(0, H), alpha=0.5)
    elif pat == "blueprint":
        for y in range(0, H, 40): d.line([(0, y), (W, y)], fill=pc + (40 if y % 200 == 0 else 16,))
        for x in range(0, W, 40): d.line([(x, 0), (x, H)], fill=pc + (40 if x % 200 == 0 else 16,))
        d.ellipse([W - 260, 1600, W + 100, 1960], outline=pc + (50,), width=3)
        d.line([(80, 1820), (520, 1820)], fill=pc + (60,), width=2)
        for x in (80, 520): d.line([(x, 1800), (x, 1840)], fill=pc + (60,), width=2)
    elif pat == "chalk":
        for i in range(10):
            x, y = rnd.uniform(0, W), rnd.uniform(0, H); glow(img, x, y, rnd.uniform(80, 200), (255, 255, 255), 14)
        for i in range(60):
            x, y = rnd.uniform(0, W), rnd.uniform(0, H); a = rnd.uniform(0, math.pi)
            d.line([(x, y), (x + 40 * math.cos(a), y + 40 * math.sin(a))], fill=pc + (rnd.randint(22, 48),), width=3)
    elif pat == "candles":  # faint candlestick chart (KR colors: red up, blue down)
        for y in range(0, H, 160): d.line([(0, y), (W, y)], fill=pc + (8,))
        p = 1500
        for x in range(30, W, 46):
            o = p; c = o - rnd.uniform(-60, 85); hi_, lo_ = min(o, c) - rnd.uniform(10, 50), max(o, c) + rnd.uniform(10, 50)
            col = (255, 72, 80, 46) if c < o else (70, 145, 255, 46)
            d.line([(x, hi_), (x, lo_)], fill=col, width=3)
            d.rectangle([x - 13, min(o, c), x + 13, max(o, c) + 2], fill=col)
            p = c
    img.alpha_composite(lay)
    return img

def card(img, box, fill=None, outline=None, r=44, width=3):
    fill = T["card"] if fill is None else fill; outline = T["card_line"] if outline is None else outline
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=fill, outline=outline, width=width)
    img.alpha_composite(lay)

def pill(img, cx, cy, text, size, bg, fg, padx=40, pady=18):
    im = text_im(text, size, fg)
    w, h = im.width + padx * 2, im.height + pady
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], h / 2, fill=bg)
    img.alpha_composite(lay); paste_c(img, im, cx, cy)

def money_man(v):  # v in 만원 -> "2억 9,911만원" / "5,577만원"
    v = int(round(v))
    if v >= 10000:
        e, m = divmod(v, 10000)
        return f"{e}억 {m:,}만원" if m else f"{e}억원"
    return f"{v:,}만원"

def caption(img, text, t):
    if not text: return
    a = ease(t / 0.15)
    lines = text.split("\n"); st = T["cap"]
    for i, ln in enumerate(lines):
        y = 1490 + i * 78 - (len(lines) - 1) * 39
        if st == "stroke":
            txt(img, W / 2, y, ln, 56, T["cap_fg"], alpha=a, stroke=7, sfill=T["cap_bg"], maxw=W - 120)
        else:  # box: dark rounded box per line / tape: accent highlighter strip per line
            im = text_im(ln, 56, T["cap_fg"], maxw=W - 160)
            w2, h2 = im.width / 2 + 22, 40
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).rounded_rectangle([W / 2 - w2, y - h2, W / 2 + w2, y + h2], 16 if st == "box" else 4,
                                                  fill=T["cap_bg"] + (int((215 if st == "box" else 255) * a),))
            img.alpha_composite(lay); paste_c(img, im, W / 2, y, alpha=a)

def main(spec_path, vdir, out):
    S = json.load(open(spec_path, encoding="utf-8")); os.makedirs(out, exist_ok=True)
    ST = S["stocks"]; inv = S["invest_man"]; CAP = S["captions"]
    val = lambda s: inv * s["p1"] / s["p0"]
    mult = lambda s: s["p1"] / s["p0"]
    vlen = {}
    for k in ["v1", "v2", "v3", "v4", "v5", "v6", "v7", "v8"]:
        with wave.open(f"{vdir}/{k}.wav") as w: vlen[k] = w.getnframes() / w.getframerate()

    apply_theme(S.get("theme", "night")); print("theme", S.get("theme", "night"))
    BG1 = make_bg(T["bg1"], seed=1)
    BG2 = make_bg(T["bg2"], seed=2)
    BGR = make_bg(T["bgr"], seed=3)
    BGS = make_bg(T["bgs"], chart=False)

    # ---- s1 hook (full content at frame 0) ----
    FMT = S.get("format", "classic")
    if FMT not in ("classic", "quiz", "ranking", "spoiler"): sys.exit(f"unknown format {FMT}")
    print("format", FMT)
    HL = ST[-1]
    lineup = S.get("lineup_order") or ([0, 2, 1] if FMT == "quiz" else [0, 1, 2])  # quiz: answer not last
    LINE = [ST[i] for i in lineup]
    LET = {id(x): "ABC"[i] for i, x in enumerate(LINE)}
    RANK = {id(x): r + 1 for r, x in enumerate(sorted(ST, key=val, reverse=True))}
    MEDAL = {1: "🥇", 2: "🥈", 3: "🥉"}
    COMP = S.get("compare") or {"ranking": "podium", "spoiler": "slope"}.get(FMT, T["compare"])
    def label_for(x, k):  # pill over reveal cards; k = 0,1 (normal) or 2 (big reveal)
        if FMT == "quiz": return f"정답! {LET[id(x)]}번" if k == 2 else f"{LET[id(x)]}번"
        if FMT == "ranking": return f"{RANK[id(x)]}위"
        if FMT == "spoiler": return "정답 공개" if k == 2 else f"후보 {k + 1}"
        return ["첫 번째", "두 번째", "마지막"][k]

    def s1(t):
        return {"quiz": s1_quiz, "ranking": s1_rank, "spoiler": s1_spoiler}.get(FMT, s1_classic)(t)

    def s1_quiz(t):  # big "Q." + question + A/B/C options
        img = BG1.copy()
        pill(img, W / 2, 200, S["hook_tag"], 46, GOLD + (255,), NAVY)
        txt(img, W / 2, 380, "Q.", 170, GOLD, scale=0.9 + 0.1 * ease(t / 0.3), stroke=6, sfill=T["big_stroke"])
        txt(img, W / 2, 560, S["hook_l1"], 80, WHITE)
        txt(img, W / 2, 665, S["hook_l2"], 66, GRAY)
        for i, x in enumerate(LINE):
            y = 820 + i * 150
            card(img, [150, y - 60, W - 150, y + 60], r=60)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).ellipse([175, y - 45, 265, y + 45], fill=GOLD + (255,)); img.alpha_composite(lay)
            txt(img, 220, y, "ABC"[i], 54, NAVY)
            paste_c(img, emoji(x["emoji"], 80), 340, y)
            txt(img, 420 + text_im(x["name"], 58, WHITE).width / 2, y, x["name"], 58, WHITE)
        s_ = 1 + 0.06 * math.sin(t * 7)
        txt(img, W / 2, 1300, S["hook_big"], 104, GOLD, scale=s_, stroke=6, sfill=T["big_stroke"])
        caption(img, CAP["v1"], t + 1)
        return img

    def s1_rank(t):  # podium with medals
        img = BG1.copy()
        pill(img, W / 2, 200, S["hook_tag"], 46, GOLD + (255,), NAVY)
        txt(img, W / 2, 340, S["hook_l1"], 92, WHITE, scale=0.92 + 0.08 * ease(t / 0.3))
        txt(img, W / 2, 450, S["hook_l2"], 62, GRAY)
        base = 1150
        for cx, hh, m in [(W / 2 - 280, 220, 2), (W / 2, 330, 1), (W / 2 + 280, 150, 3)]:
            col = [GOLD, T["third"], MINT][m - 1]
            card(img, [cx - 130, base - hh, cx + 130, base], fill=col + (235,), outline=(0, 0, 0, 0), r=18)
            txt(img, cx, base - hh / 2, str(m), 110, NAVY)
            paste_c(img, emoji(MEDAL[m], 130), cx, base - hh - 85 + 10 * math.sin(t * 4 + m))
            txt(img, cx, base - hh - 190, "?", 90, WHITE)
        s_ = 1 + 0.06 * math.sin(t * 7)
        txt(img, W / 2, 1300, S["hook_big"], 120, GOLD, scale=s_, stroke=6, sfill=T["big_stroke"])
        caption(img, CAP["v1"], t + 1)
        return img

    def s1_spoiler(t):  # result first: 1,000만원 -> X, which stock?
        img = BG1.copy()
        pill(img, W / 2, 200, S["hook_tag"], 46, GOLD + (255,), NAVY)
        txt(img, W / 2, 350, f"{S.get('buy_label', S['years'][0] + '년 말')}에 넣은", 54, GRAY)
        txt(img, W / 2, 450, f"{inv:,}만원", 110, WHITE)
        paste_c(img, emoji("⬇️", 110), W / 2, 590 + 12 * math.sin(t * 6))
        sc = 1 + 0.05 * math.sin(t * 6)
        txt(img, W / 2, 760, money_man(val(HL)), 150, GOLD, scale=sc, stroke=6, sfill=T["big_stroke"])
        pill(img, W / 2, 900, f"약 {mult(HL):.1f}배" if mult(HL) >= 1 else f"{(mult(HL) - 1) * 100:.0f}%", 56,
             GOLD + (255,), NAVY)
        sil = emoji(HL["emoji"], 220).copy(); sil.putalpha(sil.getchannel("A").point(lambda v: int(v * 0.22)))
        paste_c(img, sil, W / 2, 1090)
        txt(img, W / 2, 1090, "?", 150, WHITE)
        txt(img, W / 2, 1300, S["hook_big"], 104, GOLD, stroke=6, sfill=T["big_stroke"])
        caption(img, CAP["v1"], t + 1)
        return img

    def s1_classic(t):
        img = BG1.copy()
        pill(img, W / 2, 230, S["hook_tag"], 46, GOLD + (255,), NAVY)
        y0, y1 = S["years"]
        # calendar chips
        for i, (yr, x) in enumerate([(y0, 300), (y1, 780)]):
            card(img, [x - 150, 330, x + 150, 520], fill=(255, 255, 255, 235), outline=(255, 255, 255, 0), r=30)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).rounded_rectangle([x - 150, 330, x + 150, 392], 30, fill=RED + (255,))
            ImageDraw.Draw(lay).rectangle([x - 150, 362, x + 150, 392], fill=RED + (255,))
            img.alpha_composite(lay)
            txt(img, x, 362, S.get("year_labels", ["그때", "오늘"])[i], 30, WHITE)
            txt(img, x, 458, yr, 78, DARK)
        arrow_x = 540 + 14 * math.sin(t * 6)
        paste_c(img, emoji("➡️", 90), arrow_x, 425)
        txt(img, W / 2, 650, S["hook_l1"], 96, WHITE, scale=0.92 + 0.08 * ease(t / 0.3))
        # money stack illustration
        bob = 10 * math.sin(t * 4)
        e1, e2 = T["hook_emoji"]
        paste_c(img, emoji(e1, 300), W / 2 - 170, 900 + bob)
        paste_c(img, emoji(e2, 210), W / 2 + 190, 930 - bob)
        txt(img, W / 2, 1150, S["hook_l2"], 74, GRAY)
        s = 1 + 0.06 * math.sin(t * 7)
        txt(img, W / 2, 1290, S["hook_big"], 130, GOLD, scale=s, stroke=6, sfill=T["big_stroke"])
        caption(img, CAP["v1"], t + 1)
        return img

    # ---- s2 lineup ----
    def s2(t):
        img = BG2.copy()
        txt(img, W / 2, 200, S["lineup_title"], 72, WHITE)
        txt(img, W / 2, 285, f"{S.get('buy_label', S['years'][0] + '년 말')} · 각 {inv:,}만원씩 매수", 42, GRAY, bold=False)
        for i, s in enumerate(LINE):
            a = ease((t - 0.35 * i) / 0.35); y = 470 + i * 300 + (1 - a) * 80
            if a <= 0: continue
            card(img, [70, y - 120, W - 70, y + 120])
            paste_c(img, emoji(s["emoji"], 150), 200, y, alpha=a)
            if FMT == "quiz":
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(lay).ellipse([90, y - 115, 160, y - 45], fill=GOLD + (255,)); img.alpha_composite(lay)
                txt(img, 125, y - 80, LET[id(s)], 42, NAVY)
            txt(img, 300 + text_im(s["name"], 70, WHITE).width / 2, y - 40, s["name"], 70, WHITE, alpha=a)
            line = f"매수가 {s['p0_text']}"
            txt(img, 300 + text_im(line, 44, GRAY, bold=False).width / 2, y + 48, line, 44, GRAY, alpha=a, bold=False)
            txt(img, W - 160, y, "?위" if FMT == "ranking" else "?", 100 if FMT == "ranking" else 120, GOLD, alpha=a)
        caption(img, CAP["v2"], t)
        return img

    # ---- reveal card used by s3/s4/s6 ----
    def reveal(img, s, t, big=False, rank_label=""):
        v = val(s); m = mult(s)
        col = (GOLD if big else MINT) if v >= inv else RED
        done_at = 0.3 + (1.6 if big else 1.2)
        if big and t >= done_at and val(s) >= inv:  # confetti, drawn behind everything else
            k = t - done_at
            for j in range(16):
                rnd = random.Random(j); x = rnd.choice([rnd.uniform(40, 230), rnd.uniform(W - 230, W - 40)])
                y = -60 + (k * rnd.uniform(450, 800) + rnd.uniform(0, 1500)) % 1650
                if 820 < y < 1350: continue  # keep the amount card clear
                paste_c(img, emoji(rnd.choice(["🎉", "✨", "💵", "🚀"]), rnd.randint(60, 95)), x, y)
        if rank_label: pill(img, W / 2, 190, rank_label, 44, T["chip"], WHITE)
        if FMT == "ranking": paste_c(img, emoji(MEDAL[RANK[id(s)]], 110), W / 2 + 260, 300, scale=pop(t / 0.45))
        sc = pop(t / 0.45)
        paste_c(img, emoji(s["emoji"], 300 if big else 250), W / 2, 450 + 8 * math.sin(t * 5), scale=sc)
        txt(img, W / 2, 680, s["name"], 104, WHITE, scale=sc)
        txt(img, W / 2, 790, f"{s['p0_text']}  →  {s['p1_text']}", 50, GRAY, bold=False)
        card(img, [70, 870, W - 70, 1300], fill=T["panel"], outline=col + (160,), width=5)
        txt(img, W / 2, 950, f"{inv:,}만원이 지금은", 50, GRAY)
        p = ease((t - 0.3) / (1.6 if big else 1.2))
        cur = inv + (v - inv) * p
        txt(img, W / 2, 1080, money_man(cur), 132 if big else 118, col, stroke=4, sfill=T["num_stroke"])
        if p >= 1:
            pill(img, W / 2, 1220, f"약 {m:.1f}배" if m >= 1 else f"{(m - 1) * 100:.0f}%", 60, col + (255,), NAVY if m >= 1 else (255, 255, 255))

    def s3(t):
        img = BG2.copy(); reveal(img, ST[0], t, rank_label=label_for(ST[0], 0)); caption(img, CAP["v3"], t); return img
    def s4(t):
        img = BG2.copy(); reveal(img, ST[1], t, rank_label=label_for(ST[1], 1)); caption(img, CAP["v4"], t); return img

    def s5(t):
        img = BGS.copy()
        txt(img, W / 2, 330, S["suspense_text"], 96, WHITE, scale=0.9 + 0.1 * ease(t / 0.3))
        sil = emoji(ST[2]["emoji"], 360).copy()
        sil.putalpha(sil.getchannel("A").point(lambda v: int(v * 0.25)))
        paste_c(img, sil, W / 2, 760, scale=1 + 0.04 * math.sin(t * 10))
        txt(img, W / 2, 1080, "? ? ?", 150, GOLD if int(t * 6) % 2 else tuple(int(c * 0.45) for c in GOLD))
        caption(img, CAP["v5"], t)
        return img

    def s6(t):
        img = BGR.copy(); reveal(img, ST[2], t, big=True, rank_label=label_for(ST[2], 2)); caption(img, CAP["v6"], t); return img

    def s7(t):
        img = BG1.copy()
        txt(img, W / 2, 210, S["compare_title"], 76, WHITE)
        txt(img, W / 2, 300, S["compare_note"], 40, GRAY, bold=False)
        vmax = max(val(s) for s in ST)
        order = sorted(ST, key=val, reverse=True)
        colof = lambda s: (GOLD if s is order[0] else (MINT if s is order[1] else T["third"])) if val(s) >= inv else RED
        if COMP == "podium":  # 2nd - 1st - 3rd podium, medals, amounts
            base = 1250
            for slot, (cx, hh) in zip([2, 1, 3], [(W / 2 - 300, 330), (W / 2, 480), (W / 2 + 300, 230)]):
                x = order[slot - 1]; col = colof(x); a = ease((t - 0.25 * (3 - slot)) / 0.6)
                if a <= 0: continue
                top = base - hh * a
                card(img, [cx - 135, top, cx + 135, base], fill=col + (255,), outline=(0, 0, 0, 0), r=18)
                txt(img, cx, top + 70, f"{slot}위", 64, NAVY)
                paste_c(img, emoji(x["emoji"], 90), cx - 60, top - 210)
                paste_c(img, emoji(MEDAL[slot], 90), cx + 60, top - 210)
                txt(img, cx, top - 120, x["name"], 48, WHITE, maxw=290)
                txt(img, cx, top - 55, money_man(val(x)), 48, col, maxw=290, stroke=3, sfill=T["num_stroke"])
            caption(img, CAP["v7"], t)
            return img
        if COMP == "slope":  # same start, different endings
            xl, xr, ytop, ybot = 200, 700, 470, 1250
            vmin = min([inv] + [val(x) for x in ST]); vtop = max(val(x) for x in ST)
            ymap = lambda v: ybot - (v - vmin) / max(1e-9, vtop - vmin) * (ybot - ytop) if vtop > vmin else ybot
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            for xx in (xl, xr): d.line([(xx, ytop - 40), (xx, ybot + 20)], fill=WHITE + (70,), width=3)
            img.alpha_composite(lay)
            txt(img, xl, ybot + 70, S.get("year_labels", ["그때", "오늘"])[0], 40, GRAY)
            txt(img, xr, ybot + 70, S.get("year_labels", ["그때", "오늘"])[1], 40, GRAY)
            y0 = ymap(inv); p = ease(t / 1.0)
            ends = sorted(((ymap(val(x)), x) for x in ST), key=lambda z: z[0])
            labs = []; last = -1e9
            for ye, x in ends:  # de-overlap labels, min 120px apart
                ly = max(ye, last + 120); labs.append((ye, ly, x)); last = ly
            shift = max(0, labs[-1][1] - (ybot + 10)); labs = [(ye, ly - shift, x) for ye, ly, x in labs]
            for ye, ly, x in labs:
                col = colof(x); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
                xe, yy = xl + (xr - xl) * p, y0 + (ye - y0) * p
                d.line([(xl, y0), (xe, yy)], fill=col + (255,), width=12)
                d.ellipse([xe - 16, yy - 16, xe + 16, yy + 16], fill=col + (255,))
                if p >= 1: d.line([(xr + 18, ye), (xr + 40, ly)], fill=col + (200,), width=3)
                img.alpha_composite(lay)
                if p >= 1:
                    txt(img, xr + 50 + text_im(x["name"], 40, WHITE, maxw=300).width / 2, ly - 26, x["name"], 40, WHITE, maxw=300)
                    lab = money_man(val(x))
                    txt(img, xr + 50 + text_im(lab, 44, col, maxw=300).width / 2, ly + 22, lab, 44, col, maxw=300)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse([xl - 18, y0 - 18, xl + 18, y0 + 18], fill=WHITE + (255,))
            img.alpha_composite(lay)
            txt(img, xl - 105, y0 - 50, "원금", 32, GRAY, bold=False)
            txt(img, xl - 105, y0, f"{inv:,}만원", 36, WHITE, maxw=190)
            caption(img, CAP["v7"], t)
            return img
        if COMP == "columns":  # vertical columns in reveal order, highlight last
            base, hmax = 1250, 680
            yb = base - hmax * inv / vmax
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            for xx in range(60, W - 60, 30): d.line([(xx, yb), (xx + 15, yb)], fill=WHITE + (130,), width=3)
            d.line([(60, base), (W - 60, base)], fill=WHITE + (90,), width=3)
            img.alpha_composite(lay)
            txt(img, 955, yb - 62, "원금", 28, GRAY, bold=False)
            txt(img, 955, yb - 28, f"{inv:,}만원", 28, GRAY, bold=False)
            for i, s in enumerate(ST):
                cx = 190 + i * 280; v = val(s); col = colof(s)
                hh = max(20, hmax * v / vmax * ease((t - 0.2 * i) / 0.8)); top = base - hh
                card(img, [cx - 90, top, cx + 90, base], fill=col + (255,), outline=(0, 0, 0, 0), r=22)
                paste_c(img, emoji(s["emoji"], 96), cx, top - 150)
                txt(img, cx, top - 60, money_man(v), 46, col, maxw=270, stroke=3, sfill=T["num_stroke"])
                txt(img, cx, base + 50, s["name"], 44, WHITE, maxw=270)
            caption(img, CAP["v7"], t)
            return img
        xb = 230 + int(700 * inv / vmax)  # principal marker
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for yy in range(420, 480 + 290 * len(ST) - 120, 26): d.line([(xb, yy), (xb, yy + 13)], fill=WHITE + (140,), width=3)
        img.alpha_composite(lay)
        txt(img, xb, 400, f"원금 {inv:,}만원", 30, GRAY, bold=False)
        for i, s in enumerate(order):
            y = 480 + i * 290; v = val(s); col = colof(s)
            paste_c(img, emoji(s["emoji"], 110), 140, y + 40)
            txt(img, 230 + text_im(s["name"], 56, WHITE).width / 2, y, s["name"], 56, WHITE)
            bw = max(30, int(700 * v / vmax * ease((t - 0.15 * i) / 0.8)))
            card(img, [230, y + 50, 230 + bw, y + 120], fill=col + (255,), outline=(0, 0, 0, 0), r=24)
            lab = money_man(v)
            txt(img, 230 + text_im(lab, 50, col).width / 2, y + 170, lab, 50, col)
        caption(img, CAP["v7"], t)
        return img

    def s8(t):
        img = BG2.copy()
        txt(img, W / 2, 330, S["cta_top"], 96, WHITE, scale=0.9 + 0.1 * ease(t / 0.4))
        paste_c(img, emoji("💬", 170), W / 2 - 120, 540 + 8 * math.sin(t * 5))
        paste_c(img, emoji("👇", 150), W / 2 + 120, 560 + 12 * math.sin(t * 6))
        a = ease((t - 0.3) / 0.4)
        pill(img, W / 2, 760 + (1 - a) * 40, "구독하고 매일 순위 받기", 62, T["cta"] + (255,), (255, 255, 255), padx=60, pady=40)
        l1, l2, l3 = S["cta_lines"]
        txt(img, W / 2, 940, l1, 48, GRAY, bold=False)
        txt(img, W / 2, 1020, l2, 56, WHITE)
        txt(img, W / 2, 1120, l3, 96, GOLD)
        txt(img, W / 2, 1720, S["source"], 32, GRAY, bold=False)
        txt(img, W / 2, 1770, S["disclaimer"], 32, GRAY, bold=False)
        caption(img, CAP["v8"], t)
        return img

    plan = [("s1", s1, "v1", 0.15, 0.35), ("s2", s2, "v2", 0.1, 0.3), ("s3", s3, "v3", 0.2, 0.35),
            ("s4", s4, "v4", 0.2, 0.35), ("s5", s5, "v5", 0.1, 0.45), ("s6", s6, "v6", 0.25, 0.9),
            ("s7", s7, "v7", 0.15, 0.6), ("s8", s8, "v8", 0.15, 0.7)]
    sfx_map = {"s1": [(0, "impact")], "s2": [(0, "tick"), (0.35, "tick"), (0.7, "tick")], "s3": [(0, "tick")],
               "s4": [(0, "tick")], "s5": [(0, "tick")], "s6": [(0, "impact")], "s7": [(0, "tick")], "s8": [(0, "tick")]}
    total = sum(vlen[v] + a + b for _, _, v, a, b in plan)
    tl = {"voices": [], "cues": []}; t0 = 0.0; files = []
    for name, fn, v, pre, post in plan:
        dur = vlen[v] + pre + post
        tl["voices"].append([t0 + pre, f"{vdir}/{v}.wav"])
        tl["cues"] += [[t0 + a, k] for a, k in sfx_map[name]]
        tmp = f"{out}/{name}.mp4"
        if os.environ.get("STILLS_ONLY"):  # quick look: preview stills only, no video
            files.append(f"{name}.mp4"); fn(dur - 0.05).convert("RGB").save(f"{out}/p{len(files)}.png"); t0 += dur; continue
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                              f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                              "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        nfr = int(round(dur * FPS))
        for i in range(nfr):
            img = fn(i / FPS).convert("RGB")
            ImageDraw.Draw(img).rectangle([0, 0, int(W * (t0 + i / FPS) / total), 10], fill=GOLD)
            p.stdin.write(img.tobytes())
        p.stdin.close()
        if p.wait() != 0: sys.exit("encode failed " + name)
        files.append(f"{name}.mp4")
        fn(dur - 0.05).convert("RGB").save(f"{out}/p{len(files)}.png")
        t0 += nfr / FPS
    if os.environ.get("STILLS_ONLY"):
        s1(0).convert("RGB").save(f"{out}/p0.png"); print("stills only"); return
    with open(f"{out}/list.txt", "w") as f: f.writelines(f"file '{x}'\n" for x in files)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt",
                    "-c", "copy", f"{out}/video.mp4"], check=True)
    tl["duration"] = t0
    json.dump(tl, open(f"{out}/timeline.json", "w"), ensure_ascii=False)
    s1(0).convert("RGB").save(f"{out}/p0.png")
    print(f"ok duration={t0:.1f}s")

if __name__ == "__main__":
    main(*sys.argv[1:4])
