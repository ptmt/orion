# Orion · Bow laser · Cut 15

[Mechanism · 11 s](../../references/Orion-laser-v15.mp4) · [Three Pulses · 42 s](../../references/Orion-deflection-v15.mp4) · [Full cut](../../references/Orion-voyage-v15.mp4) · [Profile](../../renders/voyage15/L01.png) · [Camera board](../../renders/voyage15/laser.jpg) · [Blender set](../../renders/voyage15/boom.blend)

The forward face stays clear. L01 mounts on two collars around the axial structure, 4.8 m aft of the flight face. Its rectangular slide brings the optics above the upper edge. The final camera crosses towards the flight axis to let the shield cover the mechanism in one shot. The master includes the lunar window edit, the 06B installation and the D4 and B1 takes.

| Master at 24 fps | Set frames | Action |
| --- | --- | --- |
| 01:52:12 | 1–96 | The camera rounds the rim as the carriage rises 3.63 m. The head levels out. |
| 01:56:12 | 97–168 | Two covers slide into the bezel. A short reflection travels across the window. |
| 01:59:12 | Inserted replays | The three impacts and surface recoil run for 15 seconds. |
| 02:14:12 | 169–264 | The covers meet at frame 184. Descent starts after frame 186. At frame 256 the head is home. |
| 02:18:12 | Tracking | The updated solution and the passage replays follow the return. |

The short version cuts out the replays. The motor and catches represent vibration transmitted to the ship. The cut adds one second to the lunar window timeline. The [edit list](../../renders/voyage15/edit.csv) uses exclusive out points.

## Geometry

The [geometry check](check.py) reopens the scene. The bow points along negative X. The linked disk spans X = 0 to 0.22 m with a radius of 9.75 m. During operation the optical axis is 11.68 m above the ship axis, leaving 1.93 m above the nominal rim. The underside of the raised platform clears that radius by 0.647 m. The mast extends down behind the disk to the spine.

The check samples all 264 frames and tests the swept boxes of the slide and head against the linked meshes. The minimum axial separation of the moving equipment from the back of the disk is 3.014 m. Both parked endpoints have 0.579 m of reserve using the [project's one-degree incidence allowance](../../tools/check_split_layout.py) and the inscribed radius of the 96-sided screen. A separate projection check covers the last nine frames from the actual camera. The two leaves stay closed throughout travel.

The motion implies peak travel speed of 2.33 m/s and acceleration of 2.46 m/s². These are animation measurements. Load capacity, actuator design, heat rejection, available optical energy and the predicted deflection remain unvalidated. L01 is a local film assembly linked to the ship geometry. The master ship file is unchanged.

## Rebuild

Run from the repository root with the earlier reels, Cut 14 mix, outbound assets and local Chrome renderer in place. Use Blender 5.2, Python with Pillow and Playwright, FFmpeg and ffprobe. Omit `--metal` for CPU rendering.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/boom/shoot.py -- --metal --samples 6
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/boom/check.py
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/check_ship_links.py -- renders/voyage15/boom.blend
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/boom/profile.py
python3 film/boom/board.py
python3 film/outbound/render.py --clean-bow
python3 film/boom/cut15.py
```

[Photography](shoot.py) renders three Cycles takes and exports a lightweight parked mesh. The six earlier wide and scout shots use their original local WebGL renderer with that mesh added to the hull stream. The original V6 reels remain available. [Conform](cut15.py) checks the picture, stereo audio, chapter starts and correspondence between the two excerpts and the master. In Orion Player open **Orion · 3D → V00** for the films or **V03C** for the set and profile.
