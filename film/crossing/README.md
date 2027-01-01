# Orion · Across the ridge

[Lunar flyby](../../references/Orion-lunar-v16.mp4) · [One take](../../references/Orion-single-v16.mp4) · [With the crew reaction](../../references/Orion-watch-v16.mp4) · [Full film](../../references/Orion-voyage-v16.mp4) · [Shot board](../../renders/voyage16/lunar.jpg)

Cut 16 keeps the 7,094 frames, 24 fps and 48 kHz stereo mix of [Cut 15](../boom/README.md). The lunar sequence starts at frame 638 in the film. The times below are seconds and frames from the beginning of the short flyby.

| Time | View | Direction |
| --- | --- | --- |
| 00:00 | Outpost | A 30 mm lens frames the station low on the right, with the point of light entering from the left. |
| 03:00 | [Observation deck](../../renders/voyage16/deck.blend) | The light passes the same screen position on the cut. The 74 mm camera moves 67 mm closer to the glass and pans 3.1 degrees. |
| 09:00 | Telescope | A tighter field resolves the shield on the right and the plume on the left. |
| 16:00 | Highlands | The camera passes alongside the ship. The original, text-free graded frames are mirrored horizontally to preserve screen direction. |

The station views use a staged lateral path in the upper third. The flight model supplies range for the light level. The [composite](crossing.py) includes a half-frame shutter, a faint secondary reflection of the engine, warm cabin light and cool reflections from a console. The window frame is a separate Cycles render. The [telescope](telescope.py) uses the linear daylight plates and changes the optical orientation and tracking lead. The separate one-take version holds the distant station in view throughout the first nine seconds.

## Rebuild

Run from the project root with the Cut 9 station set, daylight EXRs, graded flight frames from Cut 13 and the Cut 15 source reels and mix. Use Blender 5.2, its bundled Python, FFmpeg, ffprobe and a Python installation with Pillow. Omit `--metal` for CPU rendering.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13
"$B" -b --factory-startup --offline-mode --disable-autoexec renders/voyage9/base.blend -t 6 --python-exit-code 1 -P film/crossing/deck.py -- --keep --metal --samples 16
"$PY" film/crossing/crossing.py
"$PY" film/crossing/telescope.py
python3 film/crossing/cut16.py
"$PY" film/crossing/verify.py
```

[Assembly](cut16.py) checks audio, chapter markers and both excerpts against the master. The [motion check](verify.py) measures the light and its trailing plume in all 216 frames of each station edit. It checks rightward travel through the lens change and limits the total vertical excursion to ten pixels at 1440 × 600.
