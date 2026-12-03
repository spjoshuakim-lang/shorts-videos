#!/usr/bin/env bash
# One-time setup per session: offline Korean TTS voice + Korean ASR (to pick the clearest take).
set -euo pipefail
pip install --break-system-packages -q "sherpa-onnx<1.13" soundfile rapidfuzz 2>&1 | grep -v -i warn || true
mkdir -p /home/claude/tts && cd /home/claude/tts
R=https://github.com/k2-fsa/sherpa-onnx/releases/download
[ -d vits-mimic3-ko_KO-kss_low ] || { curl -sL -m 600 -o ko.tar.bz2 $R/tts-models/vits-mimic3-ko_KO-kss_low.tar.bz2 && tar xjf ko.tar.bz2 && rm ko.tar.bz2; }
[ -d sherpa-onnx-zipformer-korean-2024-06-24 ] || { curl -sL -m 900 -o asr.tar.bz2 $R/asr-models/sherpa-onnx-zipformer-korean-2024-06-24.tar.bz2 && tar xjf asr.tar.bz2 && rm asr.tar.bz2; }
ls /home/claude/tts/vits-mimic3-ko_KO-kss_low/ko_KO-kss_low.onnx /home/claude/tts/sherpa-onnx-zipformer-korean-2024-06-24/tokens.txt >/dev/null && echo "tts ready"
