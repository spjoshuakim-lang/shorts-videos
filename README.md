# KRX 일별 종가 (자동 수집)
`prices/<종목코드>.csv` — date, close(네이버 일별 시세·KRX 정규장·수정주가), check_close/check_src(교차확인용 2차 출처: yahoo 또는 daum), open, high, low, volume.
`.github/workflows/prices.yml` (main 브랜치)가 평일 16:40 KST·매일 05:15 KST 에 갱신합니다. 종목 추가는 main 의 `.github/prices/tickers.csv`.
