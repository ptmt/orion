# Orion · Cut 8

[Film](../../references/Orion-voyage-v8.mp4) · [Selected scenes · 46 s](../../references/Orion-scenes-v8.mp4) · [Yan and Ilya](../../references/Orion-portraits-v8.mp4) · [Mara](../../references/Orion-awakening-v8.mp4) · [Lunar flyby](../../references/Orion-lunar-v8.mp4) · [Scout capture](../../references/Orion-docking-v8.mp4)

[Shot board](../../renders/voyage8/boards.jpg) · [Edit archive](../../renders/voyage8/Orion-edit-v8.zip) · [Cut list](../../renders/voyage8/edit.csv) · [Stereo mix](../../renders/voyage8/mix.wav)

This edit runs 6,660 frames at 24 fps, 1440 × 600, with 48 kHz stereo. Times below are minutes, seconds and frames. In Orion Player, open **Orion · 3D → V00** for the film, a 46-second reel and four extracts. **V03** contains the lunar scenes and scouts. **V06** contains Mara's close-up. The MP4 files include sound.

| Film | Saved set | Action |
| --- | --- | --- |
| 00:20:21 | [Base](../../renders/voyage8/base.blend) | A streak climbs above the antennas. The observer hesitates before following it. |
| 00:27:09 | [Telescope](../../renders/lunar/zenith/Orion-zenith-daylight.blend) | The light resolves into a hull. A tank catches the sun. |
| 00:36:09 | [Exterior](../../renders/voyage8/orbit.blend) | Shadows cross the highlands below the tank struts and forward shield. |
| 00:39:21 | [Monitor](../../renders/voyage7/watch.blend) | The last sunlit rim leaves the display. |
| 00:44:11 | [Portraits](../../renders/voyage8/portrait.blend) | Yan glances to her right. Ilya answers at 00:46:19. |
| 02:21:11 | [Approach](../../renders/voyage8/rcs.blend) | The folded scouts trim their drift and brake before the pins seat. |
| 02:29:11 | Same set | Port and starboard bushings close in sequence. |
| 04:17:14 | [Med bay](../../references/Orion-awakening-v8.mp4) | Mara tries to open her eyes. |
| 04:19:21 | [Eye](../../renders/voyage8/awake.blend) | The pupil contracts as she finds the light, then she blinks. |

## Direction and continuity

The [portraits](portrait.py) share the seated crew rig with the [previous cut](../inserts/README.md). Camera markers switch at frames 1 and 57. The eye rotation leads the head, neck and torso. Shape keys lift the cheeks, corners of the mouth and brows. The tips of the hair settle after the turn. [Skin and eyes](detail.py) use rest coordinates for pigmentation and local eye coordinates for the iris.

[Mara's insert](awake.py) covers source frames 55–101 of the original 156-frame waking performance. The lash roots follow two rows on the eyelids. A rectangular reflection comes from a light card. The first and last shots retain the previous camera move, the mission day and the fade.

[The finder](sky.py) projects a 3840 × 2160 Cycles still from 1.62 m above the apron through a rotating camera at the same position. The telescope uses the existing daylight Cycles EXRs with an optical reflection to keep the direction of travel consistent across the cut. The [exterior](orbit.py) uses a procedural three-million-quad terrain at 10 scene units per kilometre, moving at 27.32 km/s relative to the camera. The hull uses metres. The ground is an artistic landscape. The visible engine plume is added after rendering with the saved camera projection.

The [scout shot](rcs.py) begins after both scouts have rounded the shield. The first starts 1.74 m out, the second 1.95 m. [Valve timings](motion.py) drive an analytic animation in cradle coordinates. Short pulses change the speed along three axes. Opposed pairs trim roll. Coasting segments separate the burns. Peak inward speed is 0.387 m/s, falling to 0.039 m/s before the last pulse. Gas visibility is exaggerated. This model omits gas dynamics and contact forces. The lamps go green on frames 213 and 229, with the original mechanical sounds 16 frames apart. The docking renders are 1200 × 500 before scaling to the master.

## Local build

Use the repository root, Blender 5.2, Blender's Python with NumPy and OpenImageIO, FFmpeg, ffprobe and a separate Python with Pillow. Build [cut 7](../inserts/README.md) first. Keep its source assets, the V2 station, V5 picture, V6 pass and source reels, the 216 daylight EXRs, and V7 mix, seats and ridge reels. The new takes use local files. No generated video service is involved.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13
"$B" -b --factory-startup --offline-mode --disable-autoexec renders/voyage2/station.blend --python-exit-code 1 -P film/reaction/base.py -- --keep --metal --samples 18
"$PY" film/reaction/sky.py
"$PY" film/reaction/sky.py scope
"$B" -b --factory-startup --offline-mode --disable-autoexec renders/voyage6/pass.blend --python-exit-code 1 -P film/reaction/orbit.py -- --keep --metal --samples 5
"$B" -b --factory-startup --offline-mode --disable-autoexec renders/voyage8/orbit.blend --python-exit-code 1 -P film/voyage/daylight.py
"$B" -b --factory-startup --python-exit-code 1 -P film/reaction/portrait.py -- --metal --samples 8
"$B" -b --factory-startup --python-exit-code 1 -P film/reaction/awake.py -- --metal --samples 8
"$B" -b --factory-startup --python-exit-code 1 -P film/reaction/rcs.py -- --metal --samples 4
python3 film/reaction/motion.py
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/reaction/check.py
python3 film/reaction/cut.py
```

Omit `--metal` for CPU rendering. Use `--proof 1 32 44` on a scene generator for individual trial frames or `--start N` to resume. Use `cut.py --lunar` for the lunar and portrait extracts alone. The [scene checks](check.py) reopen all five sets and inspect the cameras, face and hair keys, nozzle orientations, lock timing and terrain. [Assembly](cut.py) checks audio length, chapters, movement in each shot, correspondence between each excerpt and the film, and the archive contents.
