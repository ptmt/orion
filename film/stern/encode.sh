#!/bin/sh
# Run from the repository root after compositing all 144 frames.
set -eu
for pass in ions optical; do
    for frame in $(seq 1 144); do
        test -s "$(printf 'renders/stern/%s/%04d.png' "$pass" "$frame")" || {
            echo "Missing $pass frame $frame" >&2
            exit 1
        }
    done
    ffmpeg -loglevel error -y -framerate 24 -start_number 1 \
        -i "renders/stern/$pass/%04d.png" -frames:v 144 -c:v libx264 -crf 15 \
        -vf scale=out_color_matrix=bt709 -colorspace bt709 -pix_fmt yuv420p \
        -movflags +faststart "references/Orion-stern-$pass.mp4"
done
