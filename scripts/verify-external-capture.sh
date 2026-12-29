#!/usr/bin/env bash
# Hardware output test; physics uses its own native physical tick rate.
set -euo pipefail
cd "$(dirname "$0")/.."
w="${1:-1280}"
h="${2:-720}"
output="${3:-/tmp/vloodx-external-output.mp4}"
if [[ "$(uname -s)" != Darwin ]]; then echo "This hardware encoder gate is for Apple Silicon"; exit 2; fi
cc -std=c11 -Wall -Wextra -Werror -Ibuild examples/sdk/external_capture.c -Lbuild -lvloodx -Wl,-rpath,@loader_path -pthread -o build/external-capture
build/external-capture "$w" "$h" | ffmpeg -hide_banner -loglevel warning -y -f rawvideo -pixel_format rgb24 -video_size "${w}x${h}" -framerate 60 -i - -vf scale=1920:1080:flags=neighbor -c:v h264_videotoolbox -realtime 1 -pix_fmt yuv420p -b:v 8M -movflags +faststart "$output"
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=width,height,avg_frame_rate,nb_read_frames -show_entries format=duration -of json "$output"
