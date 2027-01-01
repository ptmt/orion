# From the alarm to Mara’s first look

[Handbook](README.md) · [Full film](../../references/Orion-voyage-v11.mp4) · [Excerpt](../../references/Orion-incident-v11.mp4) · [All 32 shots on one sheet](../../renders/voyage11/incident.jpg) · [Blender scenes](../emergency/README.md)

**At what point did you stop worrying that Yan might never reach the button and start worrying that nobody would answer?**

Timecodes use `mm:ss:ff` at 24 fps. The excerpt starts at frame 4,869 of the master, counting from zero. The [edit list](../../renders/voyage11/edit.csv) gives us 1,698 frames, or 70.75 seconds, from there to engine cutoff. The ship’s clocks jump ahead where the edit skips time.

## First viewing · Who leads the scene?

| Excerpt | Film | First shot | What to watch for until the next entry |
|---|---|---|---|
| 00:00:00 | 03:22:21 | `ladder` | The ladder and Yan’s glasses introduce the person we’ll be rooting for. |
| 00:02:16 | 03:25:13 | `pulseD4` | The instrument registers an event, the normal lighting cuts out, and the D4 sign appears. |
| 00:07:21 | 03:30:18 | `react` | Yan’s glance and the start of her descent give us a sense of where she’s headed. |
| 00:13:06 | 03:36:03 | `brace` | The first crew member falls. Yan herself pauses. |
| 00:21:08 | 03:44:05 | `dizzy` | Ilya at the table, Mara in the workshop. We know more than Yan does. |
| 00:31:09 | 03:54:06 | `landing` | At the last rung and the threshold, we feel the strain of each movement again. |
| 00:36:08 | 03:59:05 | `bracing` | The gap between her hand and the button becomes the main obstacle. |
| 00:41:23 | 04:04:20 | `localB` | The automated system takes over. |
| 00:44:18 | 04:07:15 | `lift` | We see help arrive as the system lifts, transports, and settles a crew member into a berth. |
| 00:53:07 | 04:16:04 | `berths` | All four berths are occupied. Our attention shifts from the group to B1. |
| 00:59:10 | 04:22:07 | `logD4` | The days tick by. Time returns to its normal pace as we see Mara’s hand. |
| 01:04:06 | 04:27:03 | `wake` | A face, an eye, the face again. Whose condition can we be sure of now? |

## Second viewing · Six seconds to an answer

| Excerpt | Film | Shot or event | Where to look in Blender |
|---|---|---|---|
| 00:36:08 | 03:59:05 | `bracing`, 25 frames | `call` 1–25. Yan and her target share the frame. |
| 00:37:09 | 04:00:06 | `press`, 31 frames | `call` 26–56. Her hand covers the center of the button. |
| 00:38:03 | 04:01:00 | The indicator strip changes color | `call` [43](../../renders/voyage11/call/0043.png) → [44](../../renders/voyage11/call/0044.png). The change happens within the shot. |
| 00:38:16 | 04:01:13 | `slip`, 52 frames | `call` 57–108. A low angle near the deck. |
| 00:40:20 | 04:03:17 | `latched`, 27 frames | `hold` [1](../../renders/voyage11/hold/0001.png)–[27](../../renders/voyage11/hold/0027.png). The button is back in view, her hand gone. |
| 00:41:23 | 04:04:20 | `localB`, 67 frames | `alarm` 92–158. The display reads `CHECKING` for the first 20 frames. |
| 00:42:19 | 04:05:16 | Status changes to `IN PROGRESS` | `alarm` [112](../../renders/voyage11/alarm/0112.png). Another 47 frames until `lift` begins. |

**112 frames**, or 4.67 seconds, separate the color change from the first sign that the operation is underway. We spend 13 frames in close-up, 52 on the fall, 27 back at the station, and 20 on the system check. If the response feels late, find out where in those four stretches the viewer has already seen enough.

### Test 1 · How long should we hold on the button after Yan lets go?

Make two copies of the sequence from `bracing` to the start of `lift`. In A, keep all 27 frames of `latched`. In B, keep the first 12 and move everything that follows 15 frames earlier. Watch both versions first with the sound off. This trims the end of the camera move as well as shortening the return to the station. To isolate duration, repeat the test with the same still frame in both versions.

Ask what happened after Yan’s hand fell away. If viewers of B think the call cut out, give them more time to read the strip. If viewers of A expect a second press, check whether the button springing back looks like it cancels the call. Then run the [room tone test](sound.md) separately, keeping the duration fixed.

This is a rough cut. Before releasing a shorter version, resync the ship’s clocks across continuous action, rebuild the sound edit, and update all subsequent timecodes.

## Third viewing · Who woke up, and how much time has passed?

The [med bay scene](../emergency/ward.py) uses consecutive Blender frames. Check how the sequence moves through these four stages.

- **1–82 → 83–147.** Find the berth with the pump in the wide shot. On the cut to the pump, check that it’s still mounted on the same side and that the tube runs in the same direction.
- **148–216.** The log advances from `1,878` to `1,899`. Counting both endpoints gives 22 entries spanning 21 days. The last number appears on frame 207, leaving just 10 frames to read it before the cut.
- **217–263.** Time runs at its normal pace again on the wrist. The warm strip beside the berth gradually brightens. The light in the scene is called `Circadian strip`.
- **After 263.** Two shots of Mara’s face bookend a close-up of her eye. The title `Three Weeks Later` clarifies the interval. Mara opening her eyes tells us nothing about the other three.

### Test 2 · How long should the last date stay on screen?

Keep `logD4` at 69 frames and use the existing camera. In a copy of the scene, make the counter reach the last number on frame 195 instead of 207. Retime the scale marks to match. The final date now stays visible for 22 frames. Keep the title in both versions, but stop playback on the wrist **before** the title appears.

Ask how much time has passed and what gave it away. It’s fine if viewers see the days passing and need the title for the exact interval. If the faster counter turns into a flicker, keep the original. The log also shows how long the crew has been receiving care.

## Plausibility checks

- In the [incident scenario](../../plot/incident.md), the ship stays under thrust. At a constant 0.10 g, a free fall of 0.5 m from rest takes `sqrt(2 × 0.5 / 0.981) ≈ 1.01 s`, about 24 frames. Yan moves differently while one arm still bears some of her weight. The formula can’t tell us how long the entire `slip` shot should last.
- The [detector](../emergency/alarm.py) shows relative readings. They give no individual dose. `CREW REPLIES 0 / 4` tells us only that nobody has replied. The indicator confirms Yan’s call. The system can detect the other crew members independently.
- The [CDC’s clinical guidance](https://www.cdc.gov/radiation-emergencies/hcp/clinical-guidance/ars.html) describes full cardiovascular/central nervous system syndrome after extreme radiation exposure as fatal. The shots leave the cause of the crew’s loss of consciousness unresolved. Recovery with that diagnosis would be a fictional premise. Showing an experimental treatment on screen provides no evidence that it works.
