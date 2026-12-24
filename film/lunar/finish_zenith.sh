#!/bin/sh
# The tracked daylight pass is the master. Keep the Kling take separate.
set -eu
cd "$(dirname "$0")/../../renders/lunar/zenith"
case "${1:-daylight}" in
    daylight)
        shot=finder-daylight.mp4
        suffix=""
        ;;
    kling)
        shot=finder-kling.mp4
        suffix=-kling45
        ;;
    *) echo "Usage: $0 [daylight|kling]" >&2; exit 1 ;;
esac
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$shot")" = 264
printf 'file opening.mp4\nfile %s\n' "$shot" > "shots$suffix.txt"
movie="../../../references/Orion-zenith$suffix.mp4"
ffmpeg -v error -y -f concat -i "shots$suffix.txt" -c copy -movflags +faststart "$movie"
ffmpeg -v error -y -i "$movie" -vf \
    'select=eq(n\,0)+eq(n\,125)+eq(n\,172)+eq(n\,236)+eq(n\,300)+eq(n\,405),scale=800:-2,tile=2x3' \
    -frames:v 1 "sequence$suffix.png"
