#!/bin/sh
# Use the local V5 media and the shared lunar daylight plates.
set -eu
cd "$(dirname "$0")/../.."
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
BP=${BLENDER_PYTHON:-/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13}
scene() {
  model=$1
  script=$2
  shift 2
  "$B" -b --factory-startup --offline-mode --disable-autoexec "$model" --python-exit-code 1 -P "$script" -- "$@"
}
if [ "${1:-}" = "--sets" ]; then
  shift
  scene models/current/Orion.blend film/outbound/hull.py
  scene renders/voyage/moon.blend film/voyage/locked.py --all --wide "$@"
  scene renders/voyage6/pass.blend film/voyage/daylight.py
  "$BP" film/outbound/moon.py
  set --
fi
python3 film/outbound/render.py "$@"
"$BP" film/outbound/sound.py
python3 film/outbound/conform.py
python3 film/outbound/review.py
