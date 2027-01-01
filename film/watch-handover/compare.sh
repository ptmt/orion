#!/bin/sh
# First performance above, anime below. Keep the anime dialogue and both original clocks.
set -eu
cd "$(dirname "$0")/../.."
base=references/Orion-through-the-rail
dir=renders/watch-handover/anime
ffmpeg -v error -y -i "$base.mp4" -i "$base-anime.mp4" -filter_complex "
  [0:v]pad=iw:ih+6:0:0:color=0x0b121a[top];
  [top][1:v]vstack=shortest=1[v]
" -map '[v]' -map 1:a:0 -c:a copy -c:v libx264 -crf 15 -preset fast -pix_fmt yuv420p \
  -movflags +faststart "$dir/compare.part.mp4"
ffmpeg -v error -xerror -i "$dir/compare.part.mp4" -f null -
mv "$dir/compare.part.mp4" "$base-compare.mp4"
