# Orion · Cut 23 · First weight

[Five seconds on D1](../../references/Orion-gravity-v23.mp4) · [Departure](../../references/Orion-launch-v23.mp4) · [Full film](../../references/Orion-voyage-v23.mp4) · [Six frames](../../renders/voyage23/gravity.jpg) · [Departure board](../../renders/voyage23/launch.jpg) · [Blender](../../renders/voyage23/gravity.blend) · [Edit list](../../renders/voyage23/edit.csv)

Li Yan's shoulder fills the edge of the frame. The pen drifts up while the little red log drifts down. Earth moves behind both on the OLED wall. The hum changes, the flight terminal registers thrust and the three paths start to bend toward the desk. Stay with the pen until its last bounce. Only then cut to the engine.

## Cue sheet

The locked 22 mm shot starts at **00:00:42:14** in the film and at **00:00:16:00** in the departure edit. The clock below measures elapsed seconds from the first drive cue. Blender frames start at 1. Playback is real time at 24 fps.

| Time (s) | Frame | Action |
| ---: | ---: | --- |
| −2.000 | 1 | Free drift. The flight display reads 0.00 g. |
| 0.000 | 49 | IGNITION and the first sound through the hull. |
| +0.886 | 70.26 | The log lands flat. |
| +1.000 | 73 | THRUST. The ship holds 0.10 g. |
| +1.118 | 75.83 | The tape touches down on its rim. |
| +1.328 | 80.87 | Both soft grips of the pen meet the pad. |
| +1.838 | 93.10 | The pen makes its last vertical contact. |
| +3.000 | Cut | Outside, the drive is already lit. |

After Mara’s AR shot, the [return angle](../../renders/voyage23/returning.blend) keeps the three items on the pad and the terminal at 0.10 g. The [return script](return_view.py) resumes the original crew and window animation with those changes held.

In Orion Player, **Orion · 3D → V00** holds all three edits with sound. **V02** holds the scene and silent takes. Departure lasts 28 seconds. The film has 108 shots and 7,766 frames. [Cut 22](../horizon/README.md) remains available with its original ignition.

## Motion and sound

The [set](gravity.py) uses the middle D1 desk, the 0.880 m writing surface and the Earth display from [the two-deck set](../horizon/decks.py). The display uses the same [Solar System Scope](https://www.solarsystemscope.com/textures/) day and cloud maps under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The terminal changes mode for ignition.

In the deck frame the free objects accelerate toward the stern, along local −Z. All three share the same acceleration. The [motion model](drop.py) integrates a one-second linear rise to 0.980665 m/s². During the rise the desk closes the gap by the acceleration target times elapsed time cubed divided by six times the ramp duration. Initial drift continues. The log starts closest to the desk, so it lands before full thrust. The display rounds to 0.01 g.

The ramp, loose props, rotation, rolling resistance and restitution are staging choices. No airflow or structural dynamics are simulated. The [exterior](../departure/README.md) uses graded frames 49–96 of the earlier engine shot as a cutaway under power. Its trajectory uses the original step in acceleration. This edit does not match exterior position to the interior clock.

The [mix](cut23.py) reuses the original hull pickup, adds cabin ventilation and a sustained vibration, and places the contact sounds at the calculated times on a 48 kHz stereo track. The [geometry check](check.py) evaluates all 120 frames and six subframe contacts. It checks clearance between prop and terminal bounds, contact within 0.1 mm of the pad, framing and display state. Assembly checks chapter positions, sound duration, both excerpts and decoded previews of the 105 retained shots.

## Rebuild

Start in the project root with the Cut 22 Blender file, mix, film and source reels plus the graded Cut 21 ignition frames. Use Blender 5.2, Python with Pillow, FFmpeg and ffprobe. Omit `--metal` for CPU rendering.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 renders/voyage22/decks.blend -P film/weight/gravity.py -- --keep --metal --samples 8
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 renders/voyage23/gravity.blend -P film/weight/check.py
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 renders/voyage23/gravity.blend -P film/weight/return_view.py -- --keep --metal --samples 4
python3 film/weight/cut23.py
ORION_TEST_BLEND=renders/voyage23/gravity.blend node --test .air/apps/orion-pipeline/server.test.mjs
```
