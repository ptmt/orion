#!/bin/sh
# The original model output opens with a multi-frame reference mosaic.
set -eu
cd "$(dirname "$0")/../../renders/lunar/zenith"
shot=telescope-kling45.mp4
# Kling starts with a reference montage. Keep time with 27 more wide frames.
ffmpeg -v error -y -i wide-tail.mp4 -i ../zenith-kling.mp4 -an \
  -filter_complex '[1:v]trim=start_frame=27:end_frame=264,setpts=PTS-STARTPTS,setsar=1[clean];[0:v][clean]concat=n=2:v=1:a=0' \
  -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p "$shot"
