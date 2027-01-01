# Orion · Cut 10

[Film](../../references/Orion-voyage-v10.mp4) · [Selected scenes](../../references/Orion-scenes-v10.mp4) · [Cut 9 and cut 10 together](../../renders/voyage10/Orion-camera-compare.mp4) · [Shot board](../../renders/voyage10/boards.jpg) · [Edit archive](../../renders/voyage10/Orion-edit-v10.zip)

The cut has 86 shots and runs 4 min 45 s at 24 fps. The silent comparison starts both edits together at the valve cut, the start of the cabin shot and the return of Scout 01. The panels run in real time, so the earlier edit reaches the lunar station and the close-up of Yan first.

| Start at 24 fps | Set | Photography and edit |
| --- | --- | --- |
| 00:18:04 | [Earth orbit](../../renders/voyage10/limb.blend) | A low 36 mm track along the tanker's skirt. The Earth rises under the aft radiators over 132 frames. The distant expedition was moved in the background to keep it clear of the edge. |
| 00:23:16 | [Station](../../renders/voyage9/base.blend) | Cut 9's two locked views and the low pass play in full. |
| 00:42:16 | [Lunar watch](../../renders/voyage10/watch.blend) | The 35 mm camera moves from behind Ilya toward the aisle. Focus passes from the crew to the last sunlit terrain and back to Yan. The warm reading lamps stay on as the monitor fades. |
| 02:25:04 | [Scout capture](../../renders/voyage10/approach.blend) | A high view of the first scout gives way to a low reverse on the second. Guide and pin stay in one frame through the first capture. The four shots run 88, 56, 72 and 36 frames on the existing valve clock. |
| 03:08:00 | [Deck cut list](../../renders/voyage10/edit.csv) | The treadmill, empty ward, meal, bunk and recording use 91 more source frames. The passage through the ladder into the alarm keeps its original timing. |

## Rebuild locally

Use Blender 5.2 with the local ship library, the earlier sets and picture and sound from cuts 5 through 9. Keep the directory layout so the ship links resolve. The commands below run from the project root. Omit `--metal` for CPU rendering. Add `--proof 1 66 132` to check a few frames before rendering a full set.

```sh
blender -b --factory-startup --offline-mode --disable-autoexec renders/voyage2/transfer.blend -t 8 --python-exit-code 1 -P film/coverage/limb.py -- --keep --metal --samples 4
blender -b --factory-startup --offline-mode --disable-autoexec renders/voyage7/watch.blend -t 8 --python-exit-code 1 -P film/coverage/watch.py -- --keep --metal --samples 6
blender -b --factory-startup --offline-mode --disable-autoexec renders/voyage8/rcs.blend -t 8 --python-exit-code 1 -P film/coverage/approach.py -- --keep --metal --samples 4
python3 film/coverage/cut10.py
python3 film/coverage/compare.py
```

The edit uses Python with Pillow, FFmpeg and ffprobe. The cabin was rendered at 1440 × 600. The orbital and scout takes were rendered at 1200 × 500 and scaled to 1440 × 600 during assembly. Stereo room tone bridges the additional frames. The edit archive contains clean reels, an EDL, a CSV, chapters, a shot board and the 48 kHz stereo mix. All in and out points are zero-based with the last frame excluded.
