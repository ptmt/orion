# Flyby 02

[Watch the 960 × 400 review clip](../references/Orion-Flyby2.mp4) · 10 seconds · 24 fps · silent

The camera follows the [70.3 m film hull](../docs/film.md) for ten seconds at 24 fps. It tracks across the shield, holds the rim in the foreground as the crew module appears, then slows into the wide view. The camera stays ahead of the shield plane throughout.

![Frame 19. Brushed metal, graphite and locking marks](../references/Flyby2-019.jpg)

![Frame 115. Foil and feed lines at the habitat shoulder](../references/Flyby2-115.jpg)

![Frame 232. Full ship with Earth below](../references/Flyby2-232.jpg)

## Timing comparison

| Measured at 24 fps | First cut | Second cut |
|---|---:|---:|
| Duration | 5 s | 10 s |
| Peak angular speed | 42.46°/s | 16.88°/s |
| Peak horizontal travel of a visible rim point per frame | 4.23% | 1.74% |
| Camera speed at cut | 16.34 m/s | 2.24 m/s |

[Scene checks](check_flyby.py) measure the camera relative to the ship. The rim measurement projects a fixed point at (−0.38, −7.95, 1) m into the frame.

## Shot construction

- [Camera](shots/flyby_02.py) uses a fixed 34 mm lens, animated focus and a 0.42-frame shutter for motion. The stills freeze the same poses with motion blur off.
- [Surface treatment](geometry/finishes.py) separates brushed metal, ceramic, graphite and insulation. Curved blanket panels, looms and clips cast shadows across the forward shell. A warm grazing sun and a broad blue light below the ship replace the earlier three-light setup.
- [Close detail](geometry/hardware.py) adds socket screws, inspection markings, roughness, feeds, clamps and radiator edge strips to the existing Blender film model. These are visual details only.
- [Earth](environments/orbit.py) uses a 6,371 km sphere, a separate cloud shell 7 km above it and a view-dependent atmospheric tint on an 80 km shell. The camera and ship stay in a local metre-scale frame at a nominal altitude of 420 km. The map rotates to suggest orbital ground motion. Lighting uses a fixed sun and broad blue fill. The atmosphere and motion are artistic approximations.
- Earth day and cloud maps by [Solar System Scope](https://www.solarsystemscope.com/textures/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The scene adjusts surface saturation and brightness and adds procedural cloud detail. Retain the credit with published renders.

## Reproduce

Run from the repository root with Blender 5.2, curl, shasum and FFmpeg. The map script downloads and verifies two 8K images in the ignored render directory. The saved Blender scene packs both textures. To use the macOS app directly, set `B=/Applications/Blender.app/Contents/MacOS/Blender`.

```sh
B=${B:-blender}
sh film/get_maps.sh
"$B" -b models/integration-r1/Orion-Integration-R1.blend --python-exit-code 1 \
  -P tools/render_film.py -- flyby2 --width 2400 --samples 24 --cpu --frames 19 115 232 --save
"$B" -b renders/flyby2/Orion.blend --python-exit-code 1 -P film/check_flyby.py
"$B" -b --factory-startup --python-exit-code 1 -P film/export_stills.py -- flyby2
```

The check samples all camera poses and checks the closing composition. To render the lighter 1440 × 600 motion review, run the following. On a Mac with Metal, optionally set `export ORION_METAL=1` first.

```sh
"$B" -b renders/flyby2/Orion.blend --python-exit-code 1 -P film/preview.py -a
sh film/encode.sh flyby2
sh film/encode.sh flyby2 review
```

The silent H.264 preview lands at `renders/flyby2/Orion-Flyby.mp4`. The 240 PNG frames in `renders/flyby2/preview/` can be regenerated in ranges with `-s 31 -e 60 -a`. The review command exports the compact MP4 to `references/`. The packed scene, maps, PNGs and 1440 × 600 movie stay local.

To regenerate the earlier cut, substitute `flyby` for `flyby2` and use frames `17 65 120`. Omit the review command for the first cut. Both versions share the cached Earth maps in `renders/flyby/`.
