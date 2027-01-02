# Orion · Two Taps

[Film](../../references/Orion-voyage-v30.mp4) · [Story](../../plot.md) · [Contact frames](../../renders/voyage30/contacts.jpg) · [All angles](../../renders/voyage30/boards.jpg) · [Previous cut](../../references/Orion-voyage-v29-180.mp4)

Cut 30 runs 6 min 50 s at 24 fps. The 1,920 × 800 master has English stereo and selectable English captions. The [edit](../../renders/voyage30/edit.csv) lists 156 reels, including a half-second of black. Four inherited reels each contain a second angle. The [source list](../../renders/voyage30/sources.csv) distinguishes original photography from the trimmed media used in the master.

### Scene reviews

- [Departure and the Moon](../../references/Orion-departure-v30.mp4) opens on the Earth limb so we hear Kai’s whole sentence.
- [Crossing Track](../../references/Orion-track-v30.mp4) follows the two operators from a first sighting to the second docking pin.
- [The reply](../../references/Orion-reply-v30.mp4) starts with the climb through the decks and includes the ending.

## Watching the cut

The first question takes 56 frames. Where are the knocks coming from? At the desks we see Ilya use the same interval to get Yan’s attention. When the rail comes back, the camera finally gives us both sides. The full answer comes 11 frames after the first tap.

| Film time | Decision |
| --- | --- |
| 00:00:00 | Focus runs along the rail until a fingertip comes clear. The factory begins to sound nine frames before the cut. |
| 00:02:08 | Tighten the hoist movement. Keep the wide view of the people and enough of the survey report for Mara to start telling us how to find her. |
| 00:21:05 | Carry the orange stripe from clamp to orbit. Keep both grips on A07 for a moment before the release. |
| 00:54:06 | Hold on tank 06B until the light changes. Let Kai speak over the Earth limb 22 frames before we see him. |
| 01:06:17 | Keep the three views through the tube on the original forward axis. Reverse only when the door closes. |
| 01:30:05 | Cut from Ilya’s correction to his hand. Leave the pen, log and tape in sync with their landing sounds. |
| 02:14:17 | Go through three scales of the pass. Yan speaks 13 frames before the cut to the room. Keep both looks after her line. |
| 02:41:22 | Shorten the spread of the pair. Match the rotating lens to Mara’s glasses. |
| 02:59:20 | Hear the start of her request on her face. Follow her eyes to the moving point and wait for Scout 02. |
| 03:20:20 | Keep all three discharges intact. Give the last 46 frames of the calculation to Ilya. Play the bow and scout recordings before his verdict. |
| 03:58:10 | Let his last words run into the return. The pins close before the first departure image comes back. |
| 04:08:22 | Keep the coast, shrinking Earth, navigation chart and full eight seconds on the Sun. Distance changes what it means to leave a camera running. |
| 04:56:04 | Climb through the empty ward and the occupied galley. Join the cabin recording in progress, after the player has a picture. |
| 05:19:17 | Shorten the gaps between falls while preserving the deck clocks. After the wrist hits, cut picture and sound together for 12 frames. Give SENT the full 38 frames. |
| 06:06:06 | Return to the same ward with all four beds occupied. Keep the weekly jumps, then stay with Mara through two attempts to open her eyes. |
| 06:25:07 | Let the score finish with the ship. Start the room air under the last ten exterior frames. |
| 06:38:17 | The floating packet uncovers a chair. Match its exit on the left to the bedside. Two knocks on Mara’s side, a breath, two taps on Ilya’s. The frame holds for another 34 frames including the fade. |

## New cameras

[Camera script](camera.py) · [Cut points](cut30.py) · [Picture assembly](finish.py)

All eight angles use Cycles at 16 samples, centered exposure and native 1,920 × 800 PNGs. The saved shots and numbered frames are in renders/voyage30. The changes in focus and position happen in 3D before exposure. No speech animation was added. The voices continue as recorded dispatches and intercom lines.

| Reel | Lens | Shutter | Setup |
| --- | --- | --- | --- |
| still | 66 mm | 180° · 1/48 s | Rail height. Focus moves from the near edge to the index pad. |
| signal | 59 mm | 144° · 1/60 s | A little less blur separates the fast desk strikes. The pad is 6.1 mm higher here. |
| find, wait | 72 mm | 180° | Opposing eyelines. Focus follows the near eye through the turn. Screen light rises for Ilya as the plot resolves. |
| place | 39 mm | 180° | A 70 mm lateral move with focus passing through a drifting foil packet to the chair. |
| offer | 47 mm | 180° | Slide 42 mm along the rail and shift focus to the name. |
| listen | 44 mm | 180° | The reverse is just below eye level on the ward side. |
| reply | 66 mm | 180° | A fixed three-quarter angle leaves room above the index finger. |

The cabin and berth inserts use the Cut 25 crew rig. The close insert brings a short rail to the animated hand. The reverse uses a matching pool of light around Mara. These partial sets cover only what the lens sees. The packet drifts and turns freely over each short shot. The transfer to the lower deck happens between cuts.

The 52 existing [exterior reels](../exteriors/README.md) come from the clean release folder at native frame times. That removes the adjacent-frame blends from the 22 retimed exteriors of [Four Aboard](../crew/README.md). Camera speed follows the source animation again. Cycles exteriors use 3,840 × 1,600 at 24 fps and a centered 180° shutter with at least eight samples. The three observatory composites integrate over that interval using the original plates. Retained interior and display footage keeps its prior treatment. A blank angle in the source list means no new exposure claim.

## Sound

[Mix](sound.py) · [Source ranges](../../renders/voyage30/audio.csv) · [PCM](../../renders/voyage30/mix.wav) · [English captions](../../renders/voyage30/captions.srt)

Each frame spans 2,000 samples per channel. The 21 voice cues come from [Cut 29](../crew/README.md). The metal, air, factory, respiration and clothing recordings are credited in [Cut 27](../sound/README.md). The two passage replays use Cut 28 audio to keep the next music cue out of the wait. The stereo recording of the question is weighted left, the softer answer right. The four pairs have separate sound captions. Keep the original [Earth map credits](../departure/README.md) and source credits with this cut.

## Rebuild

Use the local production archive. Keep renders/voyage25/decks.blend and mess.blend, the clean exterior release and its source scenes, Cut 29 and its reel manifest in renders/exteriors/v29, both preceding stereo WAVs, the Cut 27 field folder and the original shot lists. Use Blender 5.2, FFmpeg and ffprobe. The editing and review scripts use Python 3.11 with Pillow and the macOS Menlo font. The mix uses the existing NumPy and SciPy environment. Run from the project root.

```sh
run_reply_camera() {
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --offline-mode --disable-autoexec -t 8 --python-exit-code 1 -P film/reply/camera.py -- "$@"
}
run_reply_camera --proof all
run_reply_camera all
python3 film/reply/cut30.py
renders/gamma/physics/bin/python film/reply/sound.py
python3 film/reply/finish.py
python3 film/reply/check.py
python3 film/reply/excerpts.py
```

Replace all with reel names to shoot selected setups. Proofs live outside the release folder. Use a fresh frame directory for a changed source blend. Keep media from earlier versions in place. The conform checks the exposure records and source sizes before assembly. The review decodes the master, checks frame timestamps, chapters and captions against the edit and story, measures audio attacks and extracts both phases of the taps.
