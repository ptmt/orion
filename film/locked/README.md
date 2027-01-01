# Orion · Cut 17 · Fixed cameras

[Film](../../references/Orion-voyage-v17.mp4) · [Synchronized comparison with Cut 16](../../renders/voyage17/Orion-camera-compare.mp4) · [Shot board](../../renders/voyage17/boards.jpg) · [Edit list](../../renders/voyage17/edit.csv)

**Let the viewer see what changes relative to something that stays still.** The gap at the tank saddle closes. The laser rises past the rim. Yan leaves the frame while her call stays lit. This cut uses the same effects track and the same action frames as Cut 16. The camera changes on a cut. Within each new shot, the camera position, orientation and focal length stay fixed.

The six Blender sets cover 877 frames in 19 shots. Cut 17 runs for 7,094 frames at 24 fps and contains 98 shots. The other cameras, including the observer at the window, retain their own movement. Times below give minutes, seconds and frames.

| Start | View | What changes |
| --- | --- | --- |
| 00:09:14 | [06B](../../references/Orion-tank-v17.mp4) | Both handlers carry the tank. Cut to the number on the moving vessel, then to the seat as the stripe approaches the sensor. |
| 00:26:14 | [Lunar crossing](../../references/Orion-lunar-v17.mp4) | The three surface views include the 400 mm telescope from the parallel [Cut 18](../telephoto/README.md). |
| 00:42:14 | Above the Moon | The entire ship crosses the highlands. The middle angle lets the tank banks pass through the frame. The final wide angle restores the horizon and heading. |
| 01:52:12 | [Laser](../../references/Orion-laser-v17.mp4) | The first 43 frames locate the mast on the ship. Cut during the lift. The rim stays in view until the covers start to part. |
| 02:14:12 | [Three Pulses](../../references/Orion-deflection-v17.mp4) | After the impacts, the shutters close in 15 frame intervals. Cut back to the rim and stay there after the head disappears. |
| 04:02:00 | [Emergency and med bay](../../references/Orion-incident-v17.mp4) | The hand slips out of frame. The camera stays with the bare rail. |
| 04:05:08 | D4 | Yan and the switch share the first shot. Her hand enters the close shot. Cut wide as she falls, then to the deck and back to the stored request. |
| 04:24:22 | B1 | Mara and the pump stay visible together. The focus changes after the audience has had time to find her. |
| 04:31:09 | Sleeve | Follow the light across the tube to the fitting as the focus settles there. |

## Physical continuity

- [06B set](../../renders/voyage17/tank.blend). The tank stops at frame 117. The seating lamp changes at 120. The handlers remain attached. This indicates seating only. Retention and connection still follow.
- [Laser set](../../renders/voyage17/boom.blend). The [lift](../boom/README.md) keeps the 3.63 m stroke and shutter sequence. The barrel is clear of the disk before the covers move. The 1° geometric envelope gives 0.579 m of reserve when parked. The check includes a view from the new final camera. Drive loads, heat and available pulse energy remain unverified.
- [Lunar set](../../renders/voyage17/flight.blend). The three cameras are fixed in a common coasting frame. The animated ship translates 14 m/s relative to this frame. This staging speed sets the screen crossing. The relative terrain speed remains 27.32 km/s in the existing local tangent approximation at 100 km altitude. The terrain uses 1:100 units about each camera. The plume is projected relative to the moving ship. All cameras are on the positive Y side, preserving the left-to-right pass without mirroring the image.
- [Rail](../../renders/voyage17/grip.blend), [call station](../../renders/voyage17/contact.blend) and [berth](../../renders/voyage17/bedside.blend). The fall, signal and patient animation retain the [existing assumptions](../tension/README.md), including 0.10 g under thrust and fictional experimental therapy. The D4 message appears on local frame 44. Cuts leave the clocks and the audio cues on their original frames.

## Rebuild

Keep the original Cut 13 and 15 sets, the ship library, Cut 16 source reels, the three surface reels from Cut 18 and the Cut 15 mix in place. From the repository root, run `sh film/locked/build.sh` with Blender 5.2, Python with Pillow, FFmpeg and ffprobe. Use `--cpu` for CPU rendering or `--conform` when the sets and raw frames are already present.

[Photography](shoot.py) also supports `--proof` followed by frame numbers. [Camera checks](check.py) reopen the saved sets and test every exposed frame. [Assembly](cut17.py) checks chapters, frame counts, sound duration and the decoded excerpts against the master at review resolution. The [comparison](compare17.py) is silent and plays at native speed, with Cut 16 above Cut 17.
