#!/bin/sh
# Extract the eight full panels from the 1200 x 1310 ImageGen sheet, excluding gutters.
set -eu
cd "$(dirname "$0")/../../renders/watch-handover/anime"
panel() {
  ffmpeg -v error -y -i sheet.png -vf "crop=590:318:$2:$3" -frames:v 1 "$1.png"
}
panel profile 5 4
panel face 605 4
panel shaft 5 332
panel grip 605 332
panel wing 5 660
panel tap 605 660
panel port 5 988
panel starboard 605 988
