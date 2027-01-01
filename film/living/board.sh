#!/bin/sh
# Nine frames in deck order. The middle row pairs supper with the quiet side of D3.
set -eu
mkdir -p docs/evidence/living
for shot in watch cabin evening pillow table lounge ward run bench
do
    cat "renders/living/$shot.png"
done | ffmpeg -y -v error -f image2pipe -c:v png -i pipe:0 \
    -vf "scale=672:378:flags=lanczos,tile=3x3:padding=10:margin=10:color=0x131b1c" \
    -frames:v 1 docs/evidence/living/board.png
