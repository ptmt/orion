# Orion · Cut 9

[Selected scenes](../../references/Orion-scenes-v9.mp4) · [Film](../../references/Orion-voyage-v9.mp4) · [Portrait comparison](../../renders/voyage9/Orion-faces-compare.mp4) · [Camera comparison](../../renders/voyage9/Orion-lunar-compare.mp4) · [Close-up stills](../../renders/voyage9/faces.jpg)

[Yan and Ilya](../../references/Orion-portraits-v9.mp4) · [Mara](../../references/Orion-awakening-v9.mp4) · [Lunar flyby](../../references/Orion-lunar-v9.mp4) · [Shot board](../../renders/voyage9/boards.jpg) · [Edit archive](../../renders/voyage9/Orion-edit-v9.zip)

The edit keeps all 6,660 frames and the 48 kHz stereo mix of [cut 8](../reaction/README.md). The 35-second reel includes the Moon, the two observers and the med bay. The portrait comparison puts cut 8 above cut 9 for 167 frames, with matching frame numbers and no audio. Open **Orion · 3D → V00** in Orion Player for the edits. The local Blender files appear in V03 and V06.

| Film time at 24 fps | Set | Work |
| --- | --- | --- |
| 00:20:21 | [Apron](../../renders/voyage9/base.blend) | Fixed camera at eye level. Dish trusses, cable runs, pressure hatch, service masts, rocks and wheel ruts. |
| 00:27:09 | [Telescope optics](optics.py) | The same spacecraft crosses a wider, stable field. The first focus adjustment takes under two seconds. |
| 00:36:09 | [Exterior from cut 8](../../renders/voyage8/orbit.blend) | Cut to the camera alongside Orion. |
| 00:44:11 | [Portraits](../../renders/voyage9/portrait.blend) | Yan on frames 1–56, then Ilya on frames 57–120. |
| 04:19:21 | [Macro](../../renders/voyage9/awake.blend) | Mara tries to focus. The pupil contracts under the reflection of the bedside monitor. |

## Look development

[Portraits](portrait.py) modifies the facial proportions and expression keys of the animated mesh. The new hair follows the scalp and falls from a part in layered locks. The eyebrow roots are sampled on the rest mesh. Tapered lash curves follow the upper and lower lids. Ilya has separate stubble geometry. Yan has a thinner metal rim and lower lens reflectance.

[Skin](dermis.py) builds two packed maps per actor. They carry pigment, surface relief and roughness. The maps use the mesh in its rest pose so the details follow the face. The [eye insert](awake.py) adds iris fibres, a limbal ring, scleral vessels and a separate wet edge on the lower lid. The portraits use the existing stylized character rigs. All surface maps are procedural.

[Base](base.py) renders a 3072 × 1728 Cycles still. The [terrain](regolith.py) has a finer grid close to the observer. [Optics](optics.py) projects the distant light and stars over this fixed view. There is a time cut between the wide view and the telescope. The telescope reuses the 216 daylight Cycles EXRs. It compensates for the original sensor roll in linear light and uses one image scale throughout. The ship travels diagonally through the frame. Its size changes with range and foreshortening. Maximum bright hull length is about 10% of the screen width, compared with about 30% in cut 8. This is a staged optical shot.

## Rebuild

Run from the repository root after [cut 8](../reaction/README.md). Keep the original three .blend files, daylight EXRs, V8 cache, clean reels and mix. Use Blender 5.2, its bundled Python, FFmpeg, ffprobe and a Python installation with Pillow. The outputs stay in renders/voyage9 and references. No remote service is required.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13
"$B" -b --factory-startup --offline-mode --disable-autoexec renders/voyage8/base.blend -t 8 --python-exit-code 1 -P film/close/base.py -- --keep --metal --samples 22
"$PY" film/close/optics.py
"$PY" film/close/optics.py scope
"$PY" film/close/check_optics.py
"$B" -b --factory-startup --offline-mode --disable-autoexec renders/voyage8/portrait.blend -t 8 --python-exit-code 1 -P film/close/portrait.py -- --keep --metal --samples 9
"$B" -b --factory-startup --offline-mode --disable-autoexec renders/voyage8/awake.blend -t 8 --python-exit-code 1 -P film/close/awake.py -- --keep --metal --samples 6
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/close/check9.py
python3 film/close/cut9.py
python3 film/close/compare.py
```

Omit `--metal` for CPU rendering. Use `--proof 4 51 61 114` on the portrait command for trial frames. Use `--start N` to resume a render. The [scene checks](check9.py) reopen the saved sets and test the camera, textures, hair, gaze, expressions and blinks. The [optics check](check_optics.py) measures the station and the bright hull in decoded video. [Assembly](cut9.py) checks duration, chapters, audio, excerpt alignment and the edit archive.
