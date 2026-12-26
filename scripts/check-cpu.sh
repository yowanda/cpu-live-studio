#!/usr/bin/env bash
# Benchmark: sanggupkah CPU ini encode 720x1280@30 x264 veryfast realtime?
set -euo pipefail
cd "$(dirname "$0")/.."
echo "Encode test 10 detik 720x1280@30 veryfast..."
time python3 stream.py --source test --duration 10 --test-out /tmp/cpu-live-test.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate \
  -of default=noprint_wrappers=1 /tmp/cpu-live-test.mp4
echo "Kalau waktu encode <= 10 detik, CPU sanggup live realtime."
