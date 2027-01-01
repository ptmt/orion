# Orion · Cut 13

[Full film](../../references/Orion-voyage-v13.mp4) · [Tank 06B](../../references/Orion-tank-v13.mp4) · [Lunar flyby](../../references/Orion-lunar-v13.mp4) · [Emergency and med bay](../../references/Orion-incident-v13.mp4) · [Cuts 12 and 13](../../renders/voyage13/Orion-camera-compare.mp4)

The master runs for 6,892 frames at 24 fps and has 93 shots. The new assembly takes 48 more frames than the old one. The lunar pass gives those two seconds back. The watch starts at the same frame as in Cut 12. Minutes, seconds and frames below refer to the full film.

| Time | Set | What changes |
| --- | --- | --- |
| 00:09:14 | [Tank](../../renders/voyage13/tank.blend) | The camera catches up with the pair of handlers. The nearer manipulator passes in front of the second tank. |
| 00:11:15 | Tank, frame 50 | The angle drops to the identifier on the receiving side of the near tug. |
| 00:12:14 | Tank, frame 73 | Looking down the gap from inside the cradle, the orange witness stripe approaches the sensor. |
| 00:14:10 | Tank, frame 117 | The load comes to rest. Three frames later the sensor changes colour. Both handlers stay attached. |
| 00:26:14 | [Surface](../../renders/voyage9/base.blend) | A light climbs above the ridge between the masts. |
| 00:28:04 | [Tracking optics](../../renders/lunar/zenith/Orion-zenith-daylight.blend) | The shield leads the flight. The apparent length of the hull grows from about 10% to 35% of the frame width. |
| 00:35:04 | [Highlands](../../renders/voyage13/flight.blend) | An 8.42-second arc takes the viewer from behind the engine to a close pass along the tanks and out ahead of the shield. |
| 03:53:14 | [Descent](../../renders/voyage13/grip.blend), frame 111 | The fingers start to slip before the camera accelerates down the post. |
| 03:56:22 | [Call](../../renders/voyage13/contact.blend) | A focus pull from Yan's glasses to the switch precedes the cut to her hand. |
| 03:59:05 | Call, frame 56 | The camera descends as the tilt catches up with Yan. The view at deck level picks up the movement on frame 83. |
| 04:01:10 | Call, frame 109 | A short settling movement ends in a hold on the stored request. |
| 04:16:12 | [Bedside](../../renders/voyage13/bedside.blend) | The move around the pump begins before the focus shifts. |
| 04:22:23 | Bedside, frame 109 | The light warms along the tubing. The camera rounds the near loop and focuses on the sleeve coupling. |

## How to read the moves

[Measured curves](../../renders/voyage13/motion.svg) · [Full board](../../renders/voyage13/boards.jpg) · [Assembly](../../renders/voyage13/tank.jpg) · [Flight](../../renders/voyage13/lunar.jpg) · [Emergency](../../renders/voyage13/incident.jpg)

[The camera rig](shoot.py) separates travel, aim, local roll and focus. Spatial Bézier controls define the track. A separate time function controls how the camera covers it. The orientation uses a continuous choice of quaternion sign. The subject's depth is measured along the optical axis. Blender keys are laid down every three frames and at each boundary. Adjacent Bézier handles share a derivative. They can be edited in the Graph Editor.

The [curve study](curves.py) reads the exposed frames back from the saved scenes. Each row spans the duration of that shot in each cut. The dashed trace is Cut 12. The two exterior shots have different lengths and a stationary camera in Cut 12. Travel is measured relative to the set. Turn includes tilt, pan and roll. The [silent comparison](compare13.py) starts each pair on the same action and plays both at native speed. The earlier edit sometimes reaches the next shot first.

## Physical assumptions

- The [saved yard](../../renders/assembly/seat/Orion-seat.blend) supplied the original approach and the [linked hull](../../models/current/Orion.blend). The saved set had simple block handlers. [Fittings](fittings.py) rebuilds the two machines, the casing on the aft boom and the tank identifiers with the original [detail kit](../assembly/closeup.py). Keep the hull library in place when opening the files.
- At 0.052 m/s² braking over 4.8 s, the radial displacement begins at 599.04 mm and the speed at 0.2496 m/s. A small axial correction equals 5% of the remaining radial travel. Frames 73–144 show the last 84.24 mm and a hold. The first sampled frame with zero travel remaining is 117. Four load shoes meet four liners on two supporting bands. The green lamp means seated. Permanent retention, line hookup, leak checks and filling happen later. The older insert showing a welder is omitted. The fixtures are film hardware. Their strength, compliance, thermal isolation and the tug impulse budget have not been qualified.
- The [surface and telescope views](pass_optics.py) use the Cycles ground plate and the first 168 linear daylight EXRs. The surface shot begins 18.2 s before closest approach and lasts 38 frames. The telescope starts at −6 s, after a time cut. The angular scale stays fixed as the range and aspect change. The [local flight solution](../lunar/zenith.py) gives a closest altitude of 100 km and a speed of 27.317 km/s. The next view begins at +1 s. The virtual camera passes the side of the ship. Its path is a staging choice, with no physical chase craft implied.
- The lunar terrain is procedural. Its mesh uses 10 scene units per kilometre, while the hull uses metres. Every frame scales the terrain about the optical centre by 0.01 to preserve its angular projection during the move. The tangent approximation advances at 27.32 km/s. The plume is [projected](../voyage/daylight.py) from the current camera and its brightness is artistic. The [sound edit](effects.py) uses structural contact, the sound of the tracking mount and cabin ambience. The exterior has no airborne engine roar.
- The interior retains the [Cut 12 motion and medical assumptions](../tension/README.md), including 0.10 g under thrust, the reserve bus and the fictional therapy. The log and Mara's view from the bunk are held over. No new diagnosis or outcome is implied. The timing of all calls and replies is unchanged.

## Rebuild

Use the local Cut 12 working copy including its source reels, the original yard, the Cut 8 exterior and the Cut 9 ground and zenith plates. Run from the repository root with Blender 5.2, its bundled Python, a separate Python with Pillow, FFmpeg and ffprobe.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13
orion_blender() {
  "$B" -b --factory-startup --offline-mode --disable-autoexec "$@"
}
orion_shoot() {
  orion_blender "$1" -t 8 --python-exit-code 1 -P film/motion/shoot.py -- "$2"
}
orion_shoot renders/assembly/seat/Orion-seat.blend tank
orion_shoot renders/voyage8/orbit.blend flight
for scene in grip contact bedside
do
  orion_shoot "renders/voyage12/$scene.blend" "$scene"
done
"$PY" film/motion/pass_optics.py
orion_blender renders/voyage13/flight.blend --python-exit-code 1 -P film/voyage/daylight.py
orion_blender --python-exit-code 1 -P film/motion/check.py
python3 film/motion/cut13.py
orion_blender --python-exit-code 1 -P film/motion/curves.py
python3 film/motion/compare13.py
```

Append `--cpu` after the set name to render on CPU. Add `--test 1 36 49` for preview frames, `--save` for setup only or `--start N` to resume. The [conform](cut13.py) writes a [frame list](../../renders/voyage13/edit.csv) and [edit archive](../../renders/voyage13/Orion-edit-v13.zip). Earlier shots retain their original overlay process. [Scene checks](check.py) measure slopes, sampled clearance, contact timing and lunar projection. The conform decodes the final films, checks chapters and audio duration, then compares each excerpt to the corresponding frames of the master at review resolution.
