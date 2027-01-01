# Orion · Lunar telephoto views

## Cut 20 · 1,200 mm

[Prime](../../references/Orion-prime-v20.mp4) · [400 vs 1,200 mm](../../references/Orion-lenses-v20.mp4) · [Surface views](../../references/Orion-surface-v20.mp4) · [Lunar flyby](../../references/Orion-lunar-v20.mp4) · [Tracking alternate](../../references/Orion-tracking-v20.mp4) · [Full film](../../references/Orion-voyage-v20.mp4) · [Blender camera](../../renders/voyage20/prime.blend)

Only frames 854 through 1,021 change in the Cut 19 master. The tracking alternate replaces the same seven seconds in the Cut 18 lunar excerpt. The comparison stacks identical 1,440 × 352 regions of the two recordings at their original pixel scale.

The 1,200 mm prime has a 1.72 degree horizontal field on the same 36 mm sensor. The operator makes finer pan corrections and starts focused near 720 m. The exposure uses f/8 and 1/1,000 s. Range and viewing angle account for the change in projected length from 15.3 to 55.2 pixels and back to 51.4 pixels. The composite samples the original daylight EXRs again, protects the sunlit tanks and reduces scatter around the hull.

Run these commands from the repository root with the Cut 18 and 19 reels, the original daylight plates and the Cut 15 mix. Omitting `--1200mm` selects the original 400 mm setup and writes to the Cut 18 directory.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13
mkdir -p renders/voyage20/reels
"$B" -b --factory-startup --offline-mode --disable-autoexec renders/lunar/zenith/Orion-zenith-daylight.blend -t 6 --python-exit-code 1 -P film/telephoto/rig.py -- --1200mm
"$PY" film/telephoto/surface.py --1200mm
python3 film/telephoto/cut20.py
"$PY" film/telephoto/verify.py --1200mm
```

## Cut 18 · 400 mm

[Lunar flyby](../../references/Orion-lunar-v18.mp4) · [Surface views](../../references/Orion-surface-v18.mp4) · [With the crew reaction](../../references/Orion-watch-v18.mp4) · [Full film](../../references/Orion-voyage-v18.mp4) · [Shot board](../../renders/voyage18/lunar.jpg)

Cut 18 replaces frames 638 through 1,223 of [Cut 16](../crossing/README.md). The film keeps its original 7,094 frames at 24 fps and the Cut 15 stereo mix at 48 kHz. In Orion Player, V00 contains the edits and V03 contains the two camera scenes.

| Start in excerpt | View | Action |
| --- | --- | --- |
| 0 s | Outpost | A light enters from the left above the station. |
| 3 s | [Window](../../renders/voyage16/deck.blend) | The observer leans in and follows the light through the glass. |
| 9 s | [400 mm](../../renders/voyage18/prime.blend) | The operator catches the ship on the left, pulls focus and follows it past closest approach. |
| 16 s | [Port pass](../../renders/voyage18/flight.blend) | A separate 38 mm camera travels along the ship from aft to forward. |

The [station views](station.py) reuse the Cut 16 backgrounds, glass and staged screen path. The projected hull is smaller than one pixel in those views. The unresolved light and jet use the range and aspect of the ship to keep the size change plausible at the cut.

The [tripod camera](lens.py) uses a 36 mm sensor width, a fixed 400 mm focal length, f/4 and a 1/500 s exposure. The horizontal field is 5.15 degrees. At 1,440 pixels across, the focal length is 16,000 pixels. Range falls from 191.5 km to 100 km. Including foreshortening, the 115 m ship grows from 5.1 to 18.4 pixels, then recedes to 17.1 pixels. The operator corrects the pointing angle and pulls focus from a near mark to the ship over 0.91 s.

The [sensor composite](surface.py) reprojects the 168 original linear Cycles hull plates onto the new focal plane. It uses a local perspective approximation across the small hull, with a positive image determinant. It integrates the jet, defocus and flare in linear light and derives stellar streaks from angular motion during the exposure. The [Blender rig](rig.py) checks the bow, centre and engine against this projection at every frame.

The [exterior](pass.py) is a new Cycles render from the positive Y side of the linked model. A cool area light approximates reflected light on this side. The terrain is rotated by half a turn to keep its long edge in view. The plume is projected again from the new camera. All four views retain their native handedness.

### Rebuild Cut 18

Run from the repository root with the Cut 16 station plates and rim sequence, the lunar daylight EXRs, the Cut 13 flight scene, the linked ship model and the earlier edit reels and mix. Use Blender 5.2, its bundled Python, FFmpeg, ffprobe and a Python installation with Pillow. Append `--cpu` to the pass command for CPU rendering.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13
D=renders/voyage18
mkdir -p "$D/reels"
"$B" -b --factory-startup --offline-mode --disable-autoexec renders/lunar/zenith/Orion-zenith-daylight.blend -t 6 --python-exit-code 1 -P film/telephoto/rig.py
"$PY" film/telephoto/station.py
"$PY" film/telephoto/surface.py
"$B" -b --factory-startup --offline-mode --disable-autoexec renders/voyage13/flight.blend -t 6 --python-exit-code 1 -P film/telephoto/pass.py -- --start 1
"$B" -b --factory-startup --offline-mode --disable-autoexec "$D/flight.blend" -t 6 --python-exit-code 1 -P film/telephoto/check_pass.py
"$B" -b --factory-startup --offline-mode --disable-autoexec "$D/flight.blend" -t 6 --python-exit-code 1 -P film/voyage/daylight.py
python3 film/telephoto/cut18.py
"$PY" film/telephoto/verify.py
```

For a surface preview before the exterior finishes, run the last two commands with `--surface`. The full assembly checks the chapters, audio format and excerpt alignment. The decoded picture checks cover the position of the moving light, the projected length, the side of the jet and a frame-by-frame luma comparison with the port reel.
