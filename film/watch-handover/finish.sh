#!/bin/sh
# Both drafts cut to the ladder on frame 108. Retain the original sound clock.
set -eu
cd "$(dirname "$0")/../.."
dir=renders/watch-handover
case "${1:-}" in
  --anime)
    dir="$dir/anime"
    out=references/Orion-through-the-rail-anime.mp4
    # Keep the ink contours sharp by holding whole drawings.
    lead="trim=start_frame=36:end_frame=108,settb=1/48,setpts=N*3,fps=24,fade=in:0:24"
    ;;
  "")
    out=references/Orion-through-the-rail.mp4
    lead="trim=start_frame=60:end_frame=108,setpts=PTS-STARTPTS,
      tpad=stop_mode=clone:stop=1,setpts=2*PTS,framerate=fps=24,
      trim=end_frame=96,tpad=start_mode=clone:start=12,fade=in:0:24"
    ;;
  *) echo "Usage: $0 [--anime]" >&2; exit 2 ;;
esac
ffmpeg -v error -y -i "$dir/through-the-rail.mp4" -filter_complex "
  [0:v]split[lead][body];
  [lead]$lead,settb=1/24,setpts=N[first];
  [body]trim=start_frame=108:end_frame=1080,settb=1/24,setpts=N[rest];
  [first][rest]concat=n=2:v=1:a=0[v]
" -map '[v]' -map 0:a:0 -r 24 -c:v libx264 -preset fast -crf 15 -pix_fmt yuv420p \
  -colorspace bt709 -color_trc bt709 -color_primaries bt709 -af 'atrim=end=45' \
  -c:a aac -b:a 192k -movflags +faststart "$dir/view.part.mp4"
ffmpeg -v error -xerror -i "$dir/view.part.mp4" -f null -
python3 - "$dir/view.part.mp4" <<'PY'
import json, subprocess, sys
streams = json.loads(subprocess.check_output([
    "ffprobe", "-v", "error", "-show_streams", "-of", "json", sys.argv[1]
]))["streams"]
video, audio = streams
assert video["nb_frames"] == "1080" and video["avg_frame_rate"] == "24/1"
assert audio["channels"] == 2 and audio["codec_type"] == "audio"
assert all(abs(float(s["duration"]) - 45) < .01 for s in streams)
PY
mv "$dir/view.part.mp4" "$out"
