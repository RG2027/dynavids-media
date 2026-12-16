#!/usr/bin/env bash
# One-time voice setup for a fresh cloud workspace (Kokoro, offline TTS).
# Usage: bash scripts/setup_voice.sh
set -euo pipefail
python3 -m pip install -q --break-system-packages kokoro-onnx soundfile
mkdir -p ~/models
base=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s ~/models/$f ] || curl -fsSL -o ~/models/$f "$base/$f"
done
python3 -c "import kokoro_onnx, soundfile; print('voice ready: ~/models')"
