#!/usr/bin/env bash
# Strict external hardware output test. Physical model Hz is independent.
set -euo pipefail
cd "$(dirname "$0")/.."
w="${1:-1920}"
h="${2:-1080}"
output="${3:-/tmp/vloodx-external-output.mp4}"
if [[ "$(uname -s)" != Darwin ]]; then echo "This hardware encoder gate is for Apple Silicon"; exit 2; fi
if [[ "$w" != 1920 || "$h" != 1080 ]]; then echo "Strict FHD gate requires a native 1920x1080 source, no scaling" >&2; exit 2; fi
cc -std=c11 -Wall -Wextra -Werror -Ibuild examples/sdk/external_capture.c -Lbuild -lvloodx -Wl,-rpath,@loader_path -pthread -o build/external-capture
build/external-capture "$w" "$h" | ffmpeg -hide_banner -loglevel warning -y -f rawvideo -pixel_format rgb24 -video_size "${w}x${h}" -framerate 60 -i - -c:v h264_videotoolbox -realtime 1 -pix_fmt yuv420p -b:v 8M -movflags +faststart "$output"
python3 - "$output" <<'PYCODE'
import json, subprocess, sys
from fractions import Fraction
p=sys.argv[1]
data=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=width,height,avg_frame_rate,nb_read_frames:format=duration:frame=best_effort_timestamp_time','-show_frames','-of','json',p]))
s=data['streams'][0]; pts=[float(f['best_effort_timestamp_time']) for f in data['frames']]
assert (s['width'],s['height'])==(1920,1080),s
assert Fraction(s['avg_frame_rate'])==60 and int(s['nb_read_frames'])==420 and len(pts)==420,s
assert abs(float(data['format']['duration'])-7.0)<0.018,data['format']
assert all(abs((b-a)-1/60)<0.00001 for a,b in zip(pts,pts[1:])), 'decoded frame timing is irregular'
md5=subprocess.check_output(['ffmpeg','-v','error','-i',p,'-map','0:v:0','-f','framemd5','-'],text=True)
hashes=[line.rsplit(',',1)[1].strip() for line in md5.splitlines() if line and not line.startswith('#')]
assert len(hashes)==420 and len(set(hashes))>1,'stale or incomplete decoded video'
print(json.dumps({'native_source':'1920x1080 (no scaling)','output':s,'duration_s':float(data['format']['duration']),'pts_interval_s':1/60,'decoded_distinct_hashes':len(set(hashes)),'note':'lossy decoded hashes are diagnostic; native source RGB transitions and actual model ticks are gated separately'},indent=2))
PYCODE
