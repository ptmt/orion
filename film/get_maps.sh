#!/bin/sh
# Solar System Scope, CC BY 4.0. Keep full-size textures out of Git.
set -eu
cd "$(dirname "$0")/.."
mkdir -p renders/flyby
cd renders/flyby
fetch_map() {
    if [ ! -f "$1" ]; then
        curl --retry 3 -fLsS "https://www.solarsystemscope.com/textures/download/$1" -o "$1.part"
        echo "$2  $1.part" | shasum -a 256 -c -
        mv "$1.part" "$1"
    fi
    echo "$2  $1" | shasum -a 256 -c -
}
fetch_map 8k_earth_clouds.jpg c792eca228989d36ebb45d3ea6ff1198be5e21a25d70d2fbcb2124ffd14ba7f5
fetch_map 8k_earth_daymap.jpg 88ab060b6e7d241cfc590c69f528fab2b3247b738d40124cb590999a6fe44abc
