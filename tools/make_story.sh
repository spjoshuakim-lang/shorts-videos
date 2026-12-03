#!/usr/bin/env bash
# usage: tools/make_story.sh SPEC.json VOICE_DIR STYLE SEED OUT.mp4   (run tts_best.py first to fill VOICE_DIR)
set -euo pipefail
SPEC="$1"; VD="$2"; STYLE="$3"; SEED="$4"; OUT="$5"
DIR="$(cd "$(dirname "$0")" && pwd)"; WORK="$(mktemp -d)"
python3 "$DIR/render_story.py" "$SPEC" "$VD" "$WORK"
python3 "$DIR/mix_story.py" "$STYLE" "$SEED" "$WORK/timeline.json" "$WORK/audio.wav"
ffmpeg -y -loglevel error -i "$WORK/video.mp4" -i "$WORK/audio.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "$OUT"
cp "$WORK"/p*.png "$(dirname "$OUT")/" 2>/dev/null || true
echo "done: $OUT"
