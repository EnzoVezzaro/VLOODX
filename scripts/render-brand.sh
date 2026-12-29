#!/usr/bin/env bash
# Native Blood renders the image stream; ffmpeg encodes the already-rendered frames.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build
blood build vloodx.brand_motion.main --release -o build/vloodx-brand-motion
build/vloodx-brand-motion | ffmpeg -hide_banner -loglevel error \
  -f image2pipe -framerate 24 -vcodec ppm -i - \
  -vf scale=960:480:flags=neighbor -c:v libx264 -pix_fmt yuv420p \
  -crf 23 -movflags +faststart -y docs/brand/crimson-native.mp4
