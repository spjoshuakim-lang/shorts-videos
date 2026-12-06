"""Look up KRX closing prices from the auto-collected 'prices' branch (GitHub Actions, see main/.github/workflows/prices.yml).
usage:
  python3 tools/price.py 현대차 2021-12-30 2026-12-04      # name or 6-digit code, one or more dates
  python3 tools/price.py 005380 last                       # most recent close
  python3 tools/price.py --list                            # available stocks (206 + KOSPI/KOSDAQ index) + last date
  python3 tools/price.py --status                          # when the data was last updated
For each date it prints the trading day ON OR BEFORE that date (e.g. 2021-12-31 -> 2021-12-30 last trading day),
close (Naver daily chart = KRX 정규장 종가, split-adjusted 수정주가 - NOT the NXT/after-market 통합 price that some
news/blogs quote) and check = OK yahoo|daum (independent 2nd source agrees within 0.5%) | MISMATCH(...) |
NO-2ND-SOURCE (only Naver -> cross-check that one number with a news/close article).
check meanings: OK = Yahoo agrees within 0.5% | OK-NXT = after 2025-03-04 Yahoo shows the KRX+NXT 통합가, small gap is
normal, use close | MISMATCH = before NXT and >0.5% apart: usually Naver's 수정주가 also adjusts for 유상증자/무상증자/합병
(Yahoo only for splits) -> a capital event happened later -> avoid that stock/period in whatif (or a data error).
Data is fetched into /tmp/prices on first use (git fetch origin prices). Set PRICES_DIR to override.
Remember: prices are split-adjusted; still avoid stocks with rights offerings/spin-offs in the period.
"""
import csv, json, os, subprocess, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.environ.get("PRICES_DIR", "/tmp/prices")
NXT_START = "2025-03-04"  # Nextrade launch; Yahoo closes after this are KRX+NXT 통합가, not the KRX 정규장 close


def ensure():
    if os.path.isdir(os.path.join(D, "prices")) and not os.environ.get("PRICES_REFRESH"):
        return
    os.makedirs(D, exist_ok=True)
    subprocess.run(["git", "-C", REPO, "fetch", "-q", "--depth", "1", "origin", "prices"], check=True)
    tar = subprocess.run(["git", "-C", REPO, "archive", "FETCH_HEAD"], check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", D], input=tar, check=True)


ALIAS = {}


def names():
    st = json.load(open(os.path.join(D, "prices", "_status.json"), encoding="utf-8"))
    ALIAS.update({c: v["naver_name"] for c, v in st["stocks"].items() if v.get("naver_name")})
    return st, {c: v.get("name", "") for c, v in st["stocks"].items()}


def resolve(q, nm):
    if q in nm:
        return q
    k = lambda x: x.replace(" ", "").replace("&amp;", "&").lower()
    al = {c: [n] + ([ALIAS[c]] if c in ALIAS else []) for c, n in nm.items()}
    hits = [c for c, ns in al.items() if any(k(n) == k(q) for n in ns)]
    hits = hits or [c for c, ns in al.items() if any(k(q) in k(n) for n in ns)]
    if len(hits) != 1:
        sys.exit(f"'{q}': {'not in list (add it to main/.github/prices/tickers.csv)' if not hits else 'ambiguous ' + str([nm[h] for h in hits])}")
    return hits[0]


def main():
    ensure()
    st, nm = names()
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__); return
    if a[0] == "--status":
        print("updated (KST):", st["updated_kst"])
        for c, v in st["stocks"].items():
            if v.get("error"):
                print("  ERROR", c, v["name"], v["error"])
        return
    if a[0] == "--list":
        for c, v in st["stocks"].items():
            print(c, v.get("name"), v.get("first"), "~", v.get("last"))
        return
    code = resolve(a[0], nm)
    rows = list(csv.DictReader(open(os.path.join(D, "prices", f"{code}.csv"), encoding="utf-8")))
    print(f"{code} {nm[code]}  (data updated {st['updated_kst']} KST)")
    for q in a[1:] or ["last"]:
        cand = rows if q == "last" else [r for r in rows if r["date"] <= q]
        if not cand:
            print(f"  {q}: no data on/before this date (first row {rows[0]['date']})"); continue
        r = cand[-1]
        c, y = float(r["close"]), r.get("check_close") or r.get("yahoo_close") or ""
        src = r.get("check_src") or "yahoo"
        idx = code in ("KOSPI", "KOSDAQ")
        if not y:
            chk = "NO-2ND-SOURCE -> 이 숫자는 마감 기사로 한 번 더 확인"
        else:
            diff = (float(y) - c) / c * 100
            if abs(float(y) - c) <= max(1.0, 0.005 * c):
                chk = f"OK ({src} {float(y):,.0f})"
            elif r["date"] >= NXT_START and abs(diff) <= 5:
                chk = (f"OK-NXT ({src} {float(y):,.0f}, {diff:+.1f}%: 야후는 NXT 포함 통합가. "
                       f"close 가 KRX 정규장 종가이니 close 를 쓰세요)")
            else:
                chk = (f"MISMATCH ({src} {float(y):,.0f}, {diff:+.1f}%) -> 이후 유상증자·무상증자·합병 등으로 수정주가가 "
                       f"다르거나 한쪽 데이터 오류. 이 종목·기간은 피하거나 기사로 확인")
        etf = nm[code].split()[0] in ("KODEX", "TIGER", "ACE", "SOL", "RISE", "PLUS", "KIWOOM", "HANARO")
        tick = 5 if etf else 1 if c < 1000 else 5 if c < 5000 else 10 if c < 10000 else 50 if c < 50000 else 100
        if not idx and (c != int(c) or int(c) % tick):
            chk += "  ※수정주가(호가 단위 아님): 이후 증자 등 이벤트 있음 -> whatif 에서 피하기"
        if etf and "MISMATCH" in chk:
            chk += "  ※ETF: 네이버·야후의 분배금 반영 방식 차이일 수 있음 -> 이 날짜 가격은 기사로 확인"
        cl = f"{c:,.2f}" if idx else (f"{int(c):,}원" if c == int(c) else f"{c:,.1f}원")
        print(f"  asked {q} -> trading day {r['date']}: close {cl}  [{chk}]")


if __name__ == "__main__":
    main()
