# Orion · Cut 22 · Two decks above Earth

[Departure · 25 s](../../references/Orion-launch-v22.mp4) · [Full film](../../references/Orion-voyage-v22.mp4) · [Nine shots](../../renders/voyage22/launch.jpg) · [Editable Blender set](../../renders/voyage22/decks.blend) · [Edit list](../../renders/voyage22/edit.csv)

The ship drifts clear of Station 04. Three crew members look up from the D1 desks. Ilya taps a metal plate twice and Yan turns toward him. Five decks away Mara is checking the camera hardware. The same coast runs across both displays. After the engine starts, we see the test cradle through her glasses, then return to the three desks.

## Watching the sequence

The departure starts at **00:26:14** in the full film. The table uses seconds and frames from the start of the short edit at 24 fps.

| Time | Camera | Action |
| --- | --- | --- |
| 00:00 | Station 04 | The engine stays dark as Orion leaves the yard. |
| 07:00 | D1 · 15 mm | Ilya, Li Yan and Crew 04 sit at the navigation, flight and link terminals. The task lights dim. |
| 09:12 | D1 · 48 mm | The two taps land on local Blender frames 71 and 82. |
| 11:00 | D1 · 55 mm | Yan turns toward the sound. Her glasses catch the light. |
| 12:18 | D6 · 27 mm | A wider view establishes Mara at the camera bench. |
| 14:12 | D6 · 54 mm | She lifts her eyes from the cartridges. |
| 16:00 | Exterior · 505 mm | A time cut returns to the [distant observer](../departure/README.md). Ignition follows one second later. |
| 20:00 | D6 · 20 mm | The wearer sees the latch state, temperature and sample age beside the mount. |
| 22:12 | D1 · 25 mm | The coast passes the desktops. Cut to the Moon at 25 seconds. |

All seven interior cameras stay fixed. Cut 22 adds 336 frames to Cut 21. The full edit has 107 shots and 7,694 frames. [Assembly](cut22.py) inserts room tone, two impacts, cloth movement and hull vibration around the original engine track. It checks both movies, chapter positions and every retained shot against decoded luma previews.

## Looking around

In Orion Player, open **Orion · 3D → V00** for the two movies. Open **V02** for the takes and five interactive stills. Drag the view or focus it and use the arrow keys. The panoramas use the rendered materials. The free-camera Blender preview uses the player's simplified lighting.

- [Earth · 360°](../../renders/voyage22/earth.png) shows the whole stabilized source panorama. The horizontal axis covers all azimuths. Black sky occupies the part above the limb.
- [Li Yan](../../renders/voyage22/seat1.png), [Ilya](../../renders/voyage22/seat2.png), [Crew 04](../../renders/voyage22/seat4.png) and [Mara](../../renders/voyage22/seat3.png) show the room from each seated eye position at frame 56. The near clip excludes the observer's own head and the nearest part of the headrest. The player lets the viewer turn farther than a seated person could turn their neck.

The [sets](decks.py) append the D1 and D6 collections from the [habitat tour](../../models/habitat-tour/Orion-Ascent.blend). The desks retain their 1.90 m spacing. The D1 panel spans 5.54 × 1.43 m. The smaller D6 panel sits over the workbench, 15 m aft of D1. The cabin windows share one moving Earth material. Each shows part of the [panorama](panorama.py), about 136° across on D1 and 70° on D6. These are angular spans of the source imagery. The perceived angle depends on the viewer's seat. No pressure-shell openings were added.

The [checks](check.py) sample the horizon from each eye midpoint at frames 56, 217 and 336. All 132 rays reached the intended screen. They test an unobstructed strip above the consoles. They do not establish full peripheral visibility, latch strength or emergency egress. Seat restraints, optics, instrument values and the camera link are staging assumptions. The AR camera sits about 17 mm from Mara's eye midpoint. The overlay uses the projected position of the cartridge corner and an illustrative 4 Hz update cycle. Only the subjective shot receives this overlay.

The Earth plates reuse the [Solar System Scope](https://www.solarsystemscope.com/textures/) day and cloud maps under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The shader projects them from a nominal 420 km equatorial orbit with a 7.66 km/s eastward drift. Haze, the framing of the horizon and illumination are illustrative. This is a stitched-view concept with two time cuts, without a solved transfer orbit or a model of camera occlusion by the ship.

## Rebuild

Start in the repository root with the Cut 21 source reels and mix, the two 8K Earth maps in `renders/flyby`, the habitat tour, Blender 5.2, Python with Pillow, FFmpeg and ffprobe. Omit `--metal` for the CPU path.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/horizon/decks.py -- --metal --samples 4
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 renders/voyage22/decks.blend -P film/horizon/check.py
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 renders/voyage22/decks.blend -P film/horizon/seats.py
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/horizon/earth.py
python3 film/horizon/cut22.py
ORION_TEST_BLEND=renders/voyage22/decks.blend node --test .air/apps/orion-pipeline/server.test.mjs
```
