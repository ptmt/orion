#!/bin/sh
# Preserve the ship clock across the cut, six seconds before cutoff.
set -eu
ffmpeg -v error -y -t 14 -i references/Orion-stern-4K.mp4 \
  -ss 14 -i references/Orion-console.mp4 \
  -filter_complex '[0:v]scale=2400:1000:out_color_matrix=bt709,setsar=1[hull];[1:v]scale=2400:1000:in_color_matrix=bt601:out_color_matrix=bt709,setsar=1[bridge];[hull][bridge]concat=n=2:v=1:a=0' \
  -c:v libx264 -preset veryfast -crf 15 -pix_fmt yuv420p -colorspace bt709 \
  -movflags +faststart references/Orion-cutoff.mp4
