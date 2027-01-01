#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
dir=renders/lunar-watch
out=references/Orion-lunar-watch.mp4
mkdir -p references

# Copy both streams intact. End the last AAC packet at sample 45 * 44100.
ffmpeg -v error -y -i "$dir/lunar-watch.mp4" -map 0:v:0 -map 0:a:0 \
  -c copy -frames:v 1080 -bsf:a "setts=duration='min(DURATION,45*44100-PTS)'" \
  -t 45 -movflags +faststart "$dir/view.part.mp4"
ffmpeg -v error -xerror -i "$dir/view.part.mp4" -f null -
python3 - "$dir/view.part.mp4" <<'PY'
import json, subprocess, sys

video, audio = json.loads(subprocess.check_output([
    "ffprobe", "-v", "error", "-show_streams", "-of", "json", sys.argv[1]
]))["streams"]
assert video["nb_frames"] == "1080" and video["avg_frame_rate"] == "24/1"
assert audio["channels"] == 2 and audio["sample_rate"] == "44100"
assert all(float(s["duration"]) == 45 for s in (video, audio))
PY
mv "$dir/view.part.mp4" "$out"
