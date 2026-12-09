#!/usr/bin/env bash
# Append the 'how to subscribe' outro to a finished vertical short.
# usage: tools/add_outro.sh IN.mp4 OUT.mp4 [ko|en]   (OUT may equal IN; en = English outro)
set -euo pipefail
IN="$1"; OUT="$2"; LANG_="${3:-ko}"
DIR="$(cd "$(dirname "$0")" && pwd)"; OUTRO="$DIR/assets/subscribe_outro.mp4"; [ "$LANG_" = "en" ] && OUTRO="$DIR/assets/subscribe_outro_en.mp4"
TMP="$(mktemp -d)/joined.mp4"
ffmpeg -y -loglevel error -i "$IN" -i "$OUTRO" -filter_complex \
  "[0:v]fps=30,scale=1080:1920,setsar=1[v0];[1:v]fps=30,scale=1080:1920,setsar=1[v1];[0:a]aresample=44100,aformat=channel_layouts=mono[a0];[1:a]aresample=44100,aformat=channel_layouts=mono[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k "$TMP"
mv "$TMP" "$OUT"
echo "outro added: $OUT"
