#!/bin/sh
# Use the existing Cut 13 and 15 sets, Cut 16 sequences and mix.
set -eu
cd "$(dirname "$0")/../.."
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
film_blender() {
  "$B" -b --factory-startup --offline-mode --disable-autoexec -t 8 --python-exit-code 1 "$@"
}
if [ "${1:-}" != "--conform" ]; then
  for scene in boom tank grip contact bedside flight
  do
    film_blender -P film/locked/shoot.py -- "$scene" "$@"
  done
fi
film_blender -P film/boom/check.py -- --locked
film_blender -P film/locked/check.py
film_blender -P film/check_ship_links.py -- renders/voyage17/boom.blend renders/voyage17/tank.blend renders/voyage17/flight.blend
film_blender renders/voyage17/flight.blend -P film/voyage/daylight.py
python3 film/locked/cut17.py
python3 film/locked/compare17.py
