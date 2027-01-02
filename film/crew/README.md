# Orion · Four Aboard

[Cut 29](../../references/Orion-voyage-v29.mp4) · [Plot](../../plot/four-aboard.md) · [Dialogue](../../renders/voyage29/captions.srt) · [Edit](../../renders/voyage29/edit.csv) · [Source positions](../../renders/voyage29/conform.json)

This working cut runs **7:30.5** at 24 fps. It has 10,812 frames, 15 navigation chapters, English stereo sound and an optional English caption track. [Cut 28](../freight/README.md) remains available.

## Watching with the crew

| Start | Picture and sound |
| --- | --- |
| 00:18:05 | Mara remembers what her mother asked her to do in the factory. Watch her hands. |
| [01:27:06](../../references/Orion-boarding-v29.mp4) | Kai answers a question from Earth. Read the route in the station display, find the orange rails in the tube and follow them to D1. The reverse shows the last way home. |
| 01:51:18 | Stay with the station through separation. See one coast from three chairs. Leave space for Ilya’s correction and his two taps. The first long orchestral cue ends on the cut outside. |
| 02:36:06 | After the outpost and long lens, two fixed views share the same last wash of moonlight. Then we see Yan and Ilya from each other’s seats. |
| [04:54:16](../../references/Orion-sol-v29.mp4) | First the coast, then the whole Earth, the navigation plot and the final reading on day 72. Kai covers the Sun with his face. When he clears the picture, hold the star through Mara’s request. |
| 05:41:22 | The running figure is Kai. His joke continues over the cut to the empty beds. On the way down, cut from the D4 sign to the bunks and keep the clock running. |

### Kai’s Earth channel

Before the flight, Kai Brooks made short videos about orbital construction for Gen Z viewers. On Orion he manages the downlink. The phone framing pairs a recorded portrait with a question or message from Earth. The three portraits are stills from the flight rig, with voice-over. There is no facial speech animation. On day 72 the message goes into a transmission queue. The simulated sensor image shows the Sun with exaggerated bloom. The heliopause is the boundary used for the farewell in this story.

| Vertical edit | Duration | Question or message |
| --- | --- | --- |
| [001](../../references/Orion-Kai-001-v29.mp4) | 14 s | Where’s the front door? |
| [002](../../references/Orion-Kai-002-v29.mp4) | 11 s | Our whole school is up! |
| [072](../../references/Orion-Kai-072-v29.mp4) | 17.25 s | A selfie with the Sun? |

### Where they enter

The crew take a shuttle to Station 04. A pressurized transfer tube connects the station to a forward port on the habitat, behind the bow shield. The story places the door off the spine, towards the +Y ladder landing on D1. The crew cross in free fall, close the hatch and disconnect before release. Yan, Ilya and Kai take their stations. Mara goes down to D6. The deck displays show camera feeds.

The [interior unit](photography.py) builds a separate set for this passage. The schematic shows the route, with the turn inside the station and the ladder beyond the opening. The existing [forward hatch study](../../docs/habitat-h1-basis.md) has a central obstruction. The off-axis entrance is film staging. The model of record is unchanged. Access around the forward structure, pressure seals, hull reinforcement and clearance through the tapered end remain open engineering questions.

## Camera and edit

For new coverage, keep one viewpoint for each action. Cut to the identifying detail and let the next shot show what changed. If the camera travels, keep a straight course at constant speed through the cut. In the boarding passage, the camera advances 52 mm per frame. The next shot is already on the hatch lettering.

[Camera measurements](cameras.py) sample the source sets. [Picture assembly](picture.py) uses the measured distance along 39 straight tracks to take equal steps across the moving portion. Adjacent exposures are blended for fractional source times. This also retimes the action inside those shots and can soften fast edges. The source frames remain in the archive. Shot lengths stay the same. Direct optical movement on the B1 point of view and the small movement as Mara wakes stay with the performance.

[Two fixed angles](locked.py) replace each of the curved tracks at the socket, lunar watch and cutoff console. The D4 threshold uses two held exposures and the original running clock. The contact, descent and alarm sequences keep their original overall lengths. The 148 edit entries include four internal cuts between the new fixed angles.

All new photography is interior. The [insert list](../exteriors/sets.py) also includes the station diagram, recordings and sensor graphics. Exterior shots are archival Cut 28 material. This is a 1,920 × 800 editorial master. The separate [Cycles exterior release](../exteriors/README.md) has its own source validation and render queue.

## Sound

The 21 cues in [timeline.py](timeline.py) use four dry VoiceCaster recordings from Sound. A change of register in the opening of the flight recording supplies Orion’s two automatic transmissions. The mix narrows those lines to a radio band. The crew use the full dialogue band. Small stereo offsets help locate the speakers. The original 48 kHz WAV files and their matching continuation files are in the local work directory.

[Mix](mix.py) uses the existing Cut 28 stereo master and returns to the [Cut 27 effects stems and field recordings](../sound/README.md) for the rescored passages. The air, metal and cloth recordings carry the new transfer scene. The orchestral passages use the original **arch** and **sol** files from [Leaving Sol](../ambient/README.md). Music ducks under the dialogue. [Shorts](shorts.py) uses the same soundtrack with captions in the picture.

## Rebuild

Run from the root with the local production archive, Blender 5.2 on Metal, macOS fonts, FFmpeg, ffprobe, Python 3.11 with Pillow and the project NumPy and SciPy environment. Keep the saved sets and reels from Cuts 25, 26 and 28, the source sets listed in the [exterior register](../exteriors/sets.py), the Cut 27 field recordings and stems, Cut 28 mix, original orchestral cues and the four local voice takes named in the timeline. Generated shots and reels are cached. Move affected cached frames and corresponding reels aside before changing a setup.

```sh
run_crew_blender() {
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --offline-mode --disable-autoexec -t 6 --python-exit-code 1 -P "$@"
}
run_crew_blender film/exteriors/check_sets.py
run_crew_blender film/crew/cameras.py
run_crew_blender film/crew/photography.py
run_crew_blender film/crew/locked.py -- torque watch console
python3 film/crew/displays.py
renders/gamma/physics/bin/python film/crew/mix.py
python3 film/crew/picture.py
python3 film/crew/shorts.py
python3 film/crew/check.py
```

[Verification](check.py) checks the source timing, camera steps, captions, chapter positions and sample lengths. It makes a [viewing sheet](../../renders/voyage29/boards.jpg) from the encoded film.
