# Orion · Cut 7

[Film](../../references/Orion-voyage-v7.mp4) · [Lunar watch](../../references/Orion-lunar-v7.mp4) · [Scout capture](../../references/Orion-docking-v7.mp4) · [Synchronized capture comparison](../../renders/voyage7/Orion-capture-compare.mp4)

[Shot board](../../renders/voyage7/boards.jpg) · [Edit archive](../../renders/voyage7/Orion-edit-v7.zip) · [Edit list](../../renders/voyage7/edit.csv) · [Stereo mix](../../renders/voyage7/mix.wav)

All six inserts use Cycles. The previous cut supplies the wide lunar exterior, the bow camera and the rest of the film. The new cabin shot adds 132 frames. The three capture angles replace the 120-frame split view in place. The complete film runs 6,417 frames at 24 fps, 1440 × 600.

| Scene | Blender frames | First frame in film | Action |
| --- | --- | --- | --- |
| [Watch](../../renders/voyage7/watch.blend) | 1–72 | 00:35:08 | Ilya leans out of the picture. Yan turns toward him. |
| Watch | 73–110 | 00:38:08 | The last sunlit rim slips past the monitor bezel. |
| Watch | 111–132 | 00:39:22 | Back in the same seats, they turn toward one another. |
| [Capture](../../renders/voyage7/capture.blend) | 1–44 | 02:16:20 | Scout 01 approaches its cradle. |
| Capture | 45–84 | 02:18:16 | A port bushing seats on the pin. |
| Capture | 85–120 | 02:20:08 | The other scout locks on the opposite side. |

Times use minutes, seconds and frames. Camera markers switch lenses on a shared timeline in each file. The cabin uses two seated variations of the [crew rig](../performance/mara.py). The monitor has a packed orthographic render of a [procedural lunar surface](../../renders/voyage7/strip.blend). Its texture travels at 27.32 km/s over a 148 km field. The illumination and location of the terminator are staged. This is a wordless insert with room tone and cloth movement.

Capture links the first two hull groups from [Orion](../../models/current/Orion.blend). The scout optics and the two side pins have separate geometry. Both scouts follow the last 1.4 m of [the original trajectory](../outbound/shots.js). The port and starboard lights turn green on frames 81 and 97, within one frame of the original audio cues at 3.32 and 3.98 seconds. These are animated mechanisms for the film.

## Local build

Use the repository root, Blender 5.2, Python with Pillow, FFmpeg and ffprobe. The three sets need the ship library and the local crew rig. Assembly also needs the [cut 6 build](../outbound/README.md) with its cache, mix and source reels. The comparison uses the original docking clip. Outputs stay under renders/voyage7 and references.

```sh
B=${B:-/Applications/Blender.app/Contents/MacOS/Blender}
"$B" -b --factory-startup --python-exit-code 1 -P film/inserts/terminator.py -- --metal --samples 6
"$B" -b --factory-startup --python-exit-code 1 -P film/inserts/watch.py -- --metal --samples 6
"$B" -b --factory-startup --python-exit-code 1 -P film/inserts/capture.py -- --metal --samples 7
"$B" -b --factory-startup --python-exit-code 1 -P film/inserts/check.py
python3 film/inserts/assemble.py
python3 film/inserts/compare.py
```

Omit `--metal` for CPU rendering. Append `--proof 1 72 73 110 111 132` to the watch command to test individual frames without replacing the saved take. Use `--start N` to resume an interrupted render at frame N. A new monitor plate needs a new watch render.

The set check opens both saved files, checks cameras, pin alignment and lock timing, then checks the two armatures and the packed display texture. Assembly decodes the film and both excerpts, compares each excerpt to the matching section of the film, checks chapter boundaries and audio lengths, and verifies the edit archive.
