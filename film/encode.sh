#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
case "${1:-flyby}" in
  flyby) frames=120; shot=flyby ;;
  flyby2) frames=240; shot=flyby2 ;;
  *) exit 2 ;;
esac
out="renders/$shot/Orion-Flyby.mp4"
ffmpeg -loglevel error -y -framerate 24 -start_number 1 -i "renders/$shot/preview/%04d.png" \
    -frames:v "$frames" -vf 'scale=out_color_matrix=bt709,format=yuv420p' \
    -c:v libx264 -preset slow -crf 15 -colorspace bt709 -color_primaries bt709 \
    -color_trc bt709 -movflags +faststart \
    -metadata comment="Earth textures adapted from Solar System Scope, https://www.solarsystemscope.com/textures/ (CC BY 4.0)" \
    "$out"
actual=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$out")
test "$actual" = "$frames" || { echo "Expected $frames frames, got $actual" >&2; exit 1; }
