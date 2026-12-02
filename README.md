# shorts-videos

'주식의 원리' 유튜브 쇼츠 자동 제작용 저장소입니다.

- `tools/render.py` — 순위 쇼츠 영상 렌더러 (spec JSON → 1080×1920 영상)
- `tools/music.py` — 직접 합성하는 트렌드 스타일 비트 + 효과음 (phonk / lofi / trap / house / jersey, 저작권 걱정 없음)
- `tools/make_short.sh` — 위 두 개를 묶어 최종 mp4 생성
- `tools/example_spec.json` — spec 예시 (한국어)
- `tools/example_spec_en.json` — spec 예시 (영어, 해외 시청자용)
- `log.md` — 업로드 기록 (주제 중복 방지용)
- 영상 파일은 `videos` 브랜치의 `YYYY-MM/` 폴더에 저장되고, raw.githubusercontent.com 주소로 Zapier가 가져가 YouTube에 업로드합니다.
