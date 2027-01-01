# Orion · Cut 19 · Inspection lights

[Scout 02 replay](../../references/Orion-inspection-v19.mp4) · [Three Pulses](../../references/Orion-deflection-v19.mp4) · [Full film](../../references/Orion-voyage-v19.mp4) · [Blender set](../../renders/voyage19/inspection.blend) · [Edit list](../../renders/voyage19/edit.csv)

## Where the light comes from

The encounter follows the Moon and precedes the outbound time lapse. The [flight sequence](../outbound/shots.js) establishes mission day 01. The replay clock measures screen time in seconds and frames. The script gives no exact heliocentric coordinates for M-17.

[Near Earth's orbit](https://science.nasa.gov/earth/earth-observatory/climate-and-earths-energy-budget/) a surface normal to sunlight receives about 1,360 W/m² above the atmosphere. [Solar irradiance falls as the inverse square of heliocentric distance](https://ntrs.nasa.gov/api/citations/20230001953/downloads/ENAE%20691%20Spring23%20Thermal%20Cottingham.pdf#page=40). For scale, starting from rest relative to the departure point, 0.10 g for 24 hours adds about 3.66 million km or 0.0245 AU of displacement. The Sun can still strongly illuminate Orion. The direction relative to the hull depends on the departure geometry.

The [old setup](../outbound/space.js) added a blue directional fill and a hemisphere light to the Sun. Cut 19 uses one Sun with a 0.533° angular diameter and a black world. The sky mesh is for the camera. The Sun rakes the upper hull from the far side. Its direction is staged. Exposure and Sun strength stay fixed. Local spotlights illuminate the near side and cast shadows in Cycles. Their strengths are exposure choices for the film. Electrical power, thermal duty cycle, surface reflectance and sensor response still need calibration.

## What changes in four seconds

The [wide comparison](../../renders/voyage19/lights.png) shows the same crop from frames 10 and 28. Frames start at 1. The shot starts 150.5 seconds into the film. The replay keeps the original fixed 35° vertical field of view, position, roll, rock geometry, rotation and passage path. The laser stays behind the rim. The overview in the film remains on the same lens throughout.

| Frames | Action | What to watch |
| --- | --- | --- |
| 1–12 | Both circuits idle | The screen and sunlit trusses establish the solar direction. |
| 13–15 | Two bow lights rise to full output | The axial joint comes out of shadow behind the shield. |
| 22–24 | Eight ring lights come on | Look for the grazing reflections on the shell and tank shoulders. |
| 25–96 | Both banks hold | M-17 clears the rim. At T + 01.00 the exposure is identical to frame 1. |

## What a camera can inspect

[165 mm optical test](../../renders/voyage19/shell.png). A separate fixed view from Scout 02 looks at the H1 shell. The centre ray hits the surface at 59.48 m. At a 36 mm sensor width and 1,440 output pixels, projected sampling is about 9 mm per pixel on a plane perpendicular to that optical axis. The wide view samples about 58 mm per pixel in its image plane at the same target depth. Obliquity, focus, noise and compression further limit detection. The light reveals panel seams and structural alignment. A small crack would require closer inspection. The test assumes a longer lens is available. It does not certify damage detection or coverage of the far side.

## Checks and rebuild

The [set check](check.py) reopens the file and verifies the 96 camera poses, reticle projections, lamp timing, laser parking and bracket contacts. Each centre ray hits structure. Scout 02 is outside every direct cone. The nearest new fitting has 0.44 m radial margin inside the shield projection with a 1° allowance. M-17 has a conservative 2.51 m clearance from the 9.75 m radius cylinder in this staged path. This bound says nothing about the energy needed to divert the rock. The [conform](cut19.py) compares brightness in three regions and checks the two exports against the film. All other frames follow [Cut 17](../locked/README.md).

From the project root, use the existing Cut 17 set, audio and reels, the local Three.js and esbuild packages under renders/gamma/build, Blender 5.2, Python with Pillow, Menlo and FFmpeg. For CPU rendering add `-- --cpu` to the shoot and detail commands.

```sh
mkdir -p renders/voyage19
node film/inspection/geometry.mjs
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/inspection/shoot.py
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/inspection/check.py
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/inspection/detail.py
python3 film/inspection/cut19.py
```
