# Orion · Lunar window edit

[Lunar flyby](../../references/Orion-lunar-v14.mp4) · [With the preceding shot and the crew reaction](../../references/Orion-watch-v14.mp4) · [Shot board](../../renders/voyage14/lunar.jpg) · [Foreground set](../../renders/voyage14/window.blend)

The short edit runs 586 frames at 24 fps. The longer edit starts 132 frames earlier, above Earth, and ends with Ilya's response. In Orion Player, open **Orion · 3D → V00** for the edits and **V03** for the moving window frame.

| Short edit, seconds and frames | Frames | View |
| --- | ---: | --- |
| 00:00 | 72 | From the apron, a white point climbs between the dish and the mast. |
| 03:00 | 144 | The observer leans towards the glass and looks up. The rim moves aside and the ridge drops out of view. |
| 09:00 | 168 | The telescope picks up the ship at the next exposure. |
| 16:00 | 202 | The camera passes alongside the hull over the highlands. |

The two new shots follow the same [trajectory](../lunar/zenith.py) from 15 to 6 seconds before closest approach. [Blender](station.py) renders the apron and a higher view across the ridge from between the antennas. The port is a separate foreground pass with a 54 mm forward camera move. The [composite](observe.py) treats the distant ridge as fixed during this small lean and rotates the view with the camera. The two faint reflections in the glass are staged. The only visible lettering on the apron is “LOCK 02”.

[Assembly](cut14.py) replaces the 38-frame opening of the [previous flyby](../motion/README.md) with 216 frames. The telescope, highlands, watch and later scenes move 178 frames later. The tracking mount sound stays with the telescope. The full timeline is in [edit.csv](../../renders/voyage14/edit.csv).

## Rebuild

Run from the repository root with the Cut 9 station set, Cut 13 flight reels and stereo mix, and the earlier edit cache. The two extracts can be built independently of the rest of the Cut 13 renders. Use Blender 5.2, FFmpeg, ffprobe and Python with Pillow. Omit `--metal` for CPU rendering.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13
"$B" -b --factory-startup --offline-mode --disable-autoexec renders/voyage9/base.blend -t 6 --python-exit-code 1 -P film/window/station.py -- --keep --metal --samples 10
"$PY" film/window/observe.py
python3 film/window/cut14.py
"$PY" film/window/check.py
```

[Checks](check.py) measure the light at the predicted position in all 216 frames, measure rim coverage and compare the decoded luminance of the two edits and the two retained shots. With all Cut 13 reels available, `python3 film/window/cut14.py --master` also assembles and verifies the 7,070-frame full film.
