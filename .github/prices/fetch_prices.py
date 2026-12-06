"""Daily KRX closing-price collector for the '주식의 원리' shorts pipeline.
usage: python3 fetch_prices.py tickers.csv out_dir
Writes out_dir/<code>.csv  (date,close,yahoo_close,open,high,low,volume)  and out_dir/_status.json.
  close        = Naver daily chart close (KRX regular session, split-adjusted 수정주가)
  yahoo_close  = Yahoo Finance daily close (split-adjusted, NOT dividend-adjusted) - independent second source,
                 blank when Yahoo has no row / was unreachable
Only uses the Python standard library.
"""
import csv, json, os, re, sys, time, urllib.request
from datetime import datetime, timezone, timedelta

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
KST = timezone(timedelta(hours=9))
YFAIL = 0  # consecutive Yahoo failures; after 3 we stop asking Yahoo this run


def get(url, tries=3, timeout=20):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa
            err = e
            time.sleep(3 * (i + 1))
    raise err


def naver(code, count=3200):
    raw = get(f"https://fchart.stock.naver.com/sise.nhn?symbol={code}&timeframe=day&count={count}&requestType=0")
    txt = raw.decode("euc-kr", errors="replace")
    m = re.search(r'name="([^"]*)"', txt)
    rows = {}
    for d in re.findall(r'<item data="([^"]+)"', txt):
        p = d.split("|")
        date = f"{p[0][:4]}-{p[0][4:6]}-{p[0][6:8]}"
        rows[date] = dict(open=p[1], high=p[2], low=p[3], close=p[4], volume=p[5])
    return (m.group(1) if m else ""), rows


def yahoo(code, market):
    sym = {"KOSPI": "^KS11", "KOSDAQ": "^KQ11"}.get(code) or f"{code}.{market}"
    sym = urllib.request.quote(sym)
    p2 = int(time.time()) + 86400
    out = {}
    global YFAIL
    if YFAIL >= 3:
        return out
    for host in ("query1", "query2"):
        try:
            j = json.loads(get(f"https://{host}.finance.yahoo.com/v8/finance/chart/{sym}?period1=946684800&period2={p2}"
                               f"&interval=1d&events=split", tries=1, timeout=15))
            res = j["chart"]["result"][0]
            ts, cl = res.get("timestamp") or [], res["indicators"]["quote"][0].get("close") or []
            for t, c in zip(ts, cl):
                if c is None:
                    continue
                d = datetime.fromtimestamp(t, KST).strftime("%Y-%m-%d")
                out[d] = f"{c:.2f}" if code in ("KOSPI", "KOSDAQ") else str(int(round(c)))
            YFAIL = 0
            return out
        except Exception as e:  # noqa
            print("  yahoo", host, "fail:", repr(e)[:120], flush=True)
            continue
    YFAIL += 1
    return out


def main():
    tick, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    status = {"updated_kst": datetime.now(KST).strftime("%Y-%m-%d %H:%M"), "stocks": {}}
    for t in csv.DictReader(open(tick, encoding="utf-8")):
        code, name, mkt = t["code"], t["name"], t["market"]
        st = {"name": name}
        try:
            nname, rows = naver(code)
        except Exception as e:  # noqa
            st["error"] = f"naver: {e}"
            status["stocks"][code] = st
            print(code, name, "NAVER FAIL", repr(e)[:200], flush=True)
            continue
        y = yahoo(code, mkt)
        st.update(naver_name=nname, rows=len(rows), first=min(rows) if rows else None,
                  last=max(rows) if rows else None, yahoo_rows=len(y))
        # keep older rows from a previous file if Naver's window no longer covers them
        path = os.path.join(out, f"{code}.csv")
        old = {}
        if os.path.exists(path):
            for r in csv.DictReader(open(path, encoding="utf-8")):
                old[r["date"]] = r
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["date", "close", "yahoo_close", "open", "high", "low", "volume"])
            for d in sorted(set(rows) | set(old)):
                if d in rows:
                    r = rows[d]
                    w.writerow([d, r["close"], y.get(d, ""), r["open"], r["high"], r["low"], r["volume"]])
                else:
                    o = old[d]
                    w.writerow([d, o["close"], o.get("yahoo_close", ""), o["open"], o["high"], o["low"], o["volume"]])
        mism = [d for d in rows if d in y and d >= "2016-01-01" and code not in ("KOSPI", "KOSDAQ")
                and abs(float(y[d]) - float(rows[d]["close"])) > max(1.0, 0.005 * float(rows[d]["close"]))]
        st["yahoo_mismatch_since_2016"] = len(mism)
        status["stocks"][code] = st
        print(code, name, nname, len(rows), st["last"], "yahoo", len(y), "mismatch", len(mism), flush=True)
        time.sleep(0.5)
    json.dump(status, open(os.path.join(out, "_status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
