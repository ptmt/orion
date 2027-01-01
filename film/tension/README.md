# Orion · Cut 12

[Film](../../references/Orion-voyage-v12.mp4) · [Emergency and med bay](../../references/Orion-incident-v12.mp4) · [Cuts 11 and 12](../../renders/voyage12/Orion-emergency-compare.mp4) · [36-shot board](../../renders/voyage12/incident.jpg) · [Edit archive](../../renders/voyage12/Orion-edit-v12.zip)

The 24 fps master has 92 shots and 6,892 frames. The incident starts at frame 4,869 and runs for 1,701 frames. The table gives minutes, seconds and frames. The clocks inside the film show elapsed ship time, including jumps between decks.

## A hand on the rail

The [V11 study](../handbook/incident-v11.md) asked when we stop worrying about Yan reaching the button and start worrying about whether anyone will answer. Cut 12 takes 55 frames out of the three falls and the pauses between them. The last descent changes angle partway through a single movement. At the door, attention moves from Yan to the plate, down with her body, then back up to an empty station. The 38 frames on the station give us time to see the released switch and the stored signal together.

| Film | Incident | Camera or event |
| --- | --- | --- |
| 03:53:14 | 00:30:17 | [Grip](../../renders/voyage12/grip.blend) · A 34 mm camera follows the hand down the D4 post. |
| 03:56:22 | 00:34:01 | [Contact](../../renders/voyage12/contact.blend) · The switch is sharp beyond Yan's glasses. |
| 03:58:17 | 00:35:20 | Frame 44 in Blender. Two pairs of ticks illuminate and the station shows SENT. |
| 04:00:08 | 00:37:11 | The near hand takes the load. The far hand follows. |
| 04:01:10 | 00:38:13 | The plate holds the call. Ventilation continues through the pause. |
| 04:03:20 | 00:40:23 | The local rescue display changes to IN PROGRESS, 123 frames after contact. |
| 04:16:12 | 00:53:15 | [Bedside](../../renders/voyage12/bedside.blend) · A sideways move past B1 connects the pump, line and orange sleeve. |
| 04:20:02 | 00:57:05 | Four weekly readings replace the running counter. The last date stays up for 22 frames. |
| 04:22:23 | 01:00:02 | Focus passes from the near loop to the cuff as the berth light warms. |
| 04:29:14 | 01:06:17 | The strip under the upper bunk resolves into the B1 marker from Mara's viewpoint. |

The ten new shots use 382 Cycles frames. Cut 11 supplies the detector, the order, parts of the descent, the other crew members, retrieval, wide ward view, pump insert, face and macro eye shots. The opening, flight and engine cutoff use the same local reels. No generative video was used. The [comparison](compare12.py) is silent. It realigns the two edits at six cues, so the holds and internal cuts can differ.

## What to listen for

Play the [excerpt](../../references/Orion-incident-v12.mp4) from 00:34 with sound. The click lands on the change of the two pairs of lights above the switch. The spring returns six frames later. The lights stay on. After the impact, the average level drops by about 19 dB for the shot of the empty station. The fan keeps running. The sound of the lift enters six frames before we see it.

From 00:53, listen for two strokes of the pump. The strokes stop before the weekly cuts so they cannot be mistaken for a treatment schedule. The sound of air in the room becomes clearer as Mara's vision resolves. The [stereo mix](sound.py) uses the earlier effects track and locally synthesized sounds at 48 kHz.

## What the checks establish

- [Geometry checks](verify.py) reopen the saved sets. They measure clearance against the 25 mm radius post, verify the 200 mm step at the entrance and track the supporting arm against that raised plane. [Pose corrections](support.py) adjust the original mesh animation. The switch travels 6 mm and returns as the hand withdraws. The contact mismatch at activation is about 0.53 mm. The small gap under the cuff is about 1 mm in the low shot. These are geometric checks on sampled vertices, not a force or injury simulation.
- The assumed drive acceleration is 0.10 g, or 0.980665 m/s². The engine is still on. A half-metre drop from rest at that acceleration takes about 1.01 seconds. Yan is braced and rotates as she slides. Free fall alone cannot predict the movement. The deck clocks measure time since the event. Starting from rest and using [constant proper acceleration](../../docs/flight-acceleration.md), the ship reaches 0.50 c after `c × atanh(0.50) / a` of ship time, or 1,943.57 days. This places cutoff on day 1,944, after the stay in D4.
- In the [incident scenario](../../plot/incident.md), bus A fails, the medical supply and local controller remain available, and propulsion retains a separate protected system. Emergency lamps account for the warm reflections. The detector trace is relative. SENT confirms the stored request. Zero replies says nothing conclusive about consciousness. The [NASA avionics overview](https://www.nasa.gov/smallsat-institute/sst-soa/small-spacecraft-avionics/) explains redundancy. The fictional ship has no qualified radiation tolerance or calculated probability of surviving this event.
- The closed line terminates at the sleeve interface. The pump and its connector are visual concepts. The four dates, 1,878, 1,885, 1,892 and 1,899, span 21 elapsed days. The overhead light is attached to the underside of the bunk above, 0.378 m above the camera along the vertical. The focus change is subjective.
- Mara opens her eyes. The scene leaves the other three outcomes open. No individual dose or cause of collapse is established. Recovery following full cardiovascular or central nervous system radiation syndrome would conflict with [CDC clinical guidance](https://www.cdc.gov/radiation-emergencies/hcp/clinical-guidance/ars.html). The experimental treatment remains fictional.

## Rebuild

Run from the root with the local [Cut 11 sets and reels](../emergency/README.md), Blender 5.2, Python with Pillow, FFmpeg and ffprobe. The effects mix uses NumPy from Blender's Python. Set `ORION_NUMPY_PYTHON` to another Python with NumPy if needed.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
for set in descent call ward
do
  samples=4
  if [ "$set" = call ]; then samples=5; fi
  "$B" -b --factory-startup --offline-mode --disable-autoexec "renders/voyage11/$set.blend" -t 8 --python-exit-code 1 -P film/tension/shoot.py -- --keep --metal --samples "$samples"
done
python3 film/tension/cut12.py --mix
"$B" -b --factory-startup --offline-mode --disable-autoexec -t 4 --python-exit-code 1 -P film/tension/verify.py
python3 film/tension/cut12.py
python3 film/tension/compare12.py
```

Omit `--metal` for CPU rendering. Use `ORION_SETUP_ONLY=1` on a shoot command to save the edited scene without rendering it. The grip scene retains source frame numbers 106–135. The cut starts on frame 111 as the fingers open. Contact and bedside begin at 1. The archived edit includes the frame list, EDL, chapters, stereo WAV, reels and board. Earlier clean reels use their original overlay workflow.
