#!/usr/bin/env bash
# usage: tools/make_short.sh SPEC.json STYLE SEED OUT.mp4
set -euo pipefail
SPEC="$1"; STYLE="$2"; SEED="$3"; OUT="$4"
DIR="$(cd "$(dirname "$0")" && pwd)"
WORK="$(mktemp -d)"
python3 "$DIR/render.py" "$SPEC" "$WORK"
python3 "$DIR/music.py" "$STYLE" "$SEED" "$WORK/cues.json" "$WORK/audio.wav"
ffmpeg -y -loglevel error -i "$WORK/video.mp4" -i "$WORK/audio.wav" -map 0:v -map 1:a \
  -c:v copy -c:a aac -b:a 192k -shortest "$OUT"
cp "$WORK"/p*.png "$(dirname "$OUT")/" 2>/dev/null || true
echo "done: $OUT"
