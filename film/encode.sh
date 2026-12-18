#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
case "${1:-flyby}" in
  flyby) frames=120; shot=flyby ;;
  flyby2) frames=240; shot=flyby2 ;;
  flyby3) frames=624; shot=flyby3 ;;
  flyby4) frames=768; shot=flyby4 ;;
  *) exit 2 ;;
esac
out="renders/$shot/Orion-Flyby.mp4"
scale=out_color_matrix=bt709
crf=15
if [ "$shot" != flyby ] && [ "${2:-}" = review ]; then
    out="references/Orion-Flyby${shot#flyby}.mp4"
    scale=960:400:flags=lanczos:out_color_matrix=bt709
    crf=21
fi
test -s "renders/$shot/preview/$(printf '%04d' "$frames").png"
ffmpeg -loglevel error -y -framerate 24 -start_number 1 -i "renders/$shot/preview/%04d.png" \
    -frames:v "$frames" -vf "scale=$scale,format=yuv420p" \
    -c:v libx264 -preset slow -crf "$crf" -colorspace bt709 -color_primaries bt709 \
    -color_trc bt709 -movflags +faststart \
    -metadata comment="Earth textures adapted from Solar System Scope, https://www.solarsystemscope.com/textures/ (CC BY 4.0)" \
    "$out"
actual=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$out")
test "$actual" = "$frames" || { echo "Expected $frames frames, got $actual" >&2; exit 1; }
