# shorts-videos

'주식의 원리' 유튜브 쇼츠 자동 제작용 저장소입니다.

- `tools/render.py` — 순위 쇼츠 영상 렌더러 (spec JSON → 1080×1920 영상)
- `tools/music.py` — 직접 합성하는 트렌드 스타일 비트 + 효과음 (phonk / lofi / trap / house / jersey, 저작권 걱정 없음)
- `tools/make_short.sh` — 위 두 개를 묶어 최종 mp4 생성
- `tools/example_spec.json` — spec 예시 (한국어)
- `tools/example_spec_en.json` — spec 예시 (영어, 해외 시청자용)
- `log.md` — 업로드 기록 (주제 중복 방지용)
- 영상 파일은 `videos` 브랜치의 `YYYY-MM/` 폴더에 저장되고, raw.githubusercontent.com 주소로 Zapier가 가져가 YouTube에 업로드합니다.

## 롱폼 '주식 전망' 시리즈 (가로 16:9, 매일 1편)
- `tools/longform/make_lo.py SPEC.json OUT_DIR` — 신경망 음성(GitHub Actions) → 장면 렌더링 → 배경음악 → final.mp4, thumb.jpg, chapters.txt
- `tools/longform/render_lo.py` 상단에 장면 유형(hook, cards, line_chart, range_bars, bars, flow, timeline, pros_cons, checklist, big_number, outro)과 테마 설명
- 예시: `tools/longform/example_spec_lo.json`
- 음성: `tools/tts_cloud.py` + `.github/workflows/tts.yml` (edge-tts, ko-KR-SunHiNeural 등)

## 롱폼 '감동 사연 모음' (가로 16:9, 2026-12-29부터)
- 새 감동 쇼츠 4편이 모이면 가로 화면으로 다시 그려 한 편으로 묶어 올림. 만드는 법: `tools/story/WIDE.md`
- `tools/story/collect.py` — 새 이야기 세기·복사·음성·렌더·인코딩·썸네일·기록 / `tools/story/wide.py` — 가로 엔진
- 어떤 이야기를 이미 묶었는지: `longform/story_collections.json`. 예시 원본: `longform/20261229_story_collection1_src/`

## 인스타그램 릴스 (2026-12-26부터 공용 워크플로)
- 규칙: 비공개 저장소 beauty-daily-shorts 의 CLAUDE_REELS.md. 게시: Shared Instagram Reel 워크플로
- `tools/ig_publish.py BODY.mp4 COVER.jpg CAPTION.txt NAME` = 검사만, 승인된 영상만 끝에 `--publish`. 기록은 `reels_shared/NAME.json`
- 예전 `ig_queue/` → `.github/workflows/instagram.yml` 방식은 중단(실행되지 않음). 실패했던 영상을 다시 보내지 않음
