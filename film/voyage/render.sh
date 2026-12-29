#!/bin/sh
# Use the animated sets produced by film/cinema and film/assembly.
set -eu
cd "$(dirname "$0")/../.."
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
render() {
  setfile=$1
  shift
  "$B" -b --factory-startup --offline-mode --disable-autoexec "renders/$setfile.blend" \
    --python-exit-code 1 -P film/voyage/exterior.py -- "$@"
}
render cinema/shield/Orion-shield factory --save --width 1152 --samples 5 --cameras socket "$@"
render cinema/shield/Orion-shield factory --width 1152 --samples 5 --cameras gantry --span 1 36 "$@"
render assembly/seat/Orion-seat orbit --save --width 1152 --samples 6 --cameras tender --span 53 120 "$@"
render cinema/burn/Orion-burn moon --save --width 1056 --samples 5 --cameras limb --span 11 76 "$@"
render cinema/burn/Orion-burn moon --width 1056 --samples 5 --cameras nadir --span 69 134 "$@"
render cinema/burn/Orion-burn cruise --save --width 1152 --samples 6 --cameras bow --span 33 120 "$@"
fresh() {
  "$B" -b --factory-startup --offline-mode --disable-autoexec \
    --python-exit-code 1 -P film/voyage/exterior.py -- "$@"
}
fresh transfer --save --width 1152 --samples 6 --cameras pair --span 1 92 "$@"
fresh transfer --width 1152 --samples 6 --cameras line --span 89 144 "$@"
fresh transfer --width 1152 --samples 6 --cameras fleet "$@"
fresh station --save --width 1440 --samples 24 --span 1 1 "$@"
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/voyage/tailor.py
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/voyage/portrait.py
"$B" -b --factory-startup --offline-mode --disable-autoexec renders/voyage/moon.blend \
  --python-exit-code 1 -P film/voyage/daylight.py
# Stationary heads and the coasting exterior for cut 4.
fixed_set() {
  setfile=$1
  shift
  "$B" -b --factory-startup --offline-mode --disable-autoexec "renders/$setfile.blend" \
    --python-exit-code 1 -P film/voyage/locked.py -- --all "$@"
}
for setfile in voyage/factory voyage/orbit voyage/moon voyage/cruise voyage2/transfer; do
  fixed_set "$setfile" "$@"
done
"$B" -b --factory-startup --offline-mode --disable-autoexec renders/voyage4/pass.blend \
  --python-exit-code 1 -P film/voyage/daylight.py
