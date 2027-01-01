#!/bin/sh
# Extract clean hardware views from the revised Outbound takes, without the camera UI.
set -eu
cd "$(dirname "$0")/../.."
out=renders/watch-handover
mkdir -p "$out"
ffmpeg -v error -y -ss 4.45 -i renders/voyage6/reels/dock.mp4 \
  -filter_complex "[0:v]crop=680:390:24:80[a];[0:v]crop=680:390:736:80[b]" \
  -map '[a]' -frames:v 1 "$out/port.png" -map '[b]' -frames:v 1 "$out/starboard.png"
ffmpeg -v error -y -ss 2 -i renders/voyage6/reels/wing.mp4 -frames:v 1 "$out/wing.png"
