#!/bin/sh
# Extract full-bleed keyframes from the 1086 x 1448 illustrated sheet.
set -eu
cd "$(dirname "$0")/../../renders/lunar-watch"
panel() {
  ffmpeg -v error -y -i sheet.png -vf "crop=534:352:$2:$3" -frames:v 1 "$1.png"
}
panel approach 4 5
panel seats 548 5
panel yan 4 367
panel ilya 548 367
panel portrait 4 729
panel monitor 548 729
panel night 4 1091
panel friends 548 1091
