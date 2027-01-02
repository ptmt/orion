# Orion · Cut 28 · Shield delivery

[Opening sequence](../../references/Orion-assembly-v28.mp4) · [Full film](../../references/Orion-voyage-v28.mp4) · [Opening contact sheet](../../renders/voyage28/freight.png) · [Shot sources](../../renders/voyage28/sources.csv) · [Edit](../../renders/voyage28/Orion.edl)

The 80-second opening follows A07 from the [fit check](../fit/README.md) to the bow of Orion. Mara's wave stays in its original place. Nineteen new shots occupy frames 556 through 1,685 inclusive. The camera returns to tank 06B at 01:10:06. The film runs for 9,222 frames in 133 shots at 24 fps.

| Start at 24 fps | Action | Continuity |
| --- | --- | --- |
| 00:23:04 | Two views of the shipping fixture | The orange restraints close across A07. A07, A08, A01 and A02 occupy separate trays in the second inner-ring shipment. |
| 00:27:14 | Upper stage, fairing, separation and deployment | The nose opens around the same pallet. The engine is off when the freighter separates. The arrays begin to open after the stage falls behind. |
| 00:38:14 | Arrival and capture | The vehicle approaches service end first. A capture collar connects it to the yard with the pallet facing the rails. |
| 00:43:22 | Grapple, release and extraction | The wrist grips the pickup flange before the restraints slide away. The tool pulls the sector 480 mm clear before moving sideways. |
| 00:50:16 | Traverse and alignment | The head moves with the plate and decelerates at the mounting line. The final movement is perpendicular to the face. |
| 00:57:22 | Fasten and release | A socket completes the last turn. The gripping fingers open and the wrist pulls away. |
| 01:02:00 | Three rings, last rim sector and wide view | Later shipments fill out the disk. D25 settles into the remaining gap. The next wide shot reveals the tank yard. |

## Staging assumptions

The 19.5 m shield is too wide for the depicted fairing. The parts use the same polar mesh as the ground trial. The four rings have 8, 16, 24 and 32 sectors. The example pallet measures about 3.04 m across each side. Its roughly 4.3 m diagonal and the folded arrays fit within the depicted 6.08 m diameter cylindrical fairing. Four sectors per flight would mean 20 deliveries for the face alone. The edit assumes an earlier delivery of the carrier in parts and a first shipment of four inner plates. The first shot at the yard shows those four plates in place. The other rings would require their own fixtures.

The [ISS external stowage platforms](https://www.nasa.gov/international-space-station/external-stowage-platforms-1-3/) provide precedents for exposed pallets, positive restraints, robotic handoffs and transport along a truss. [JPL's segmented telescope study](https://robotics.jpl.nasa.gov/what-we-do/research-tasks/risk-reduction-for-robotic-in-space-telescope-assembly-concept/) explores robotic construction of a large aperture from separately launched components. Orion uses fictional hardware and an idealized rigid mechanism.

The cuts skip disassembly after the test, liftoff, circularization, phasing, most of the approach, long rail strokes, empty tray removal, tool changes, the other fastening operations and the intervening flights. Motion is local to each shot. The vehicle and upper stage separate at a relative 1.10 m/s. The yard is the reference frame for the final approach. The wrist and rail react the load during transfer. The single visible screw turn advances 3.5 mm. The montage assumes that all mounts have been secured before release. Mass, fairing dynamic clearance, separation impulses, flexible motion, contact loads, bolt preload, guidance and thermal alignment would require engineering analysis.

The saved-scene [checks](check.py) sample all 1,130 new frames. They check cameras, relative motion, clamp timing, grapple position, the offset for lateral travel, screw advance and seating of the final sector. These are geometric and editorial checks.

## Picture and sound

This edition omits editorial titles in twelve shots throughout the film. Ten return to the image sequences before compositing. Two outbound shots are rendered with the caption pass disabled. Numbers on hardware, instrument readouts, camera displays, credits and the MP4 navigation chapters remain. Older editions retain the original titles.

The [Cut 27 stereo master and field recordings](../sound/README.md) supply the sound. Close views use a contact microphone perspective for motors, latches and the socket. Distant shots at the yard are quiet. The 24-bit master retains every original sample outside the insert. The 48 kHz stereo track gains 2,260,000 samples per channel. The independent [ambient edition](../ambient/README.md) follows the earlier picture timing.

## Rebuild

Use the local production archive, including the Cut 26 table scene, linked ship, Earth textures, clean plates listed in [cut28.py](cut28.py), retained reels and Cut 27 recordings. The outbound renderer uses its existing Playwright, Chromium and esbuild setup. Use Blender 5.2, FFmpeg and Python with Pillow. The audio step uses NumPy and SciPy.

```sh
python3 film/outbound/render.py --no-titles --clean-bow escort
python3 film/outbound/render.py --no-titles recoil
run_freight_blender() {
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 "$@"
}
for unit in pack orbit yard
do
    run_freight_blender -P film/freight/shoot.py -- "$unit" --keep || break
done
run_freight_blender -P film/freight/check.py
renders/gamma/physics/bin/python film/freight/audio.py
python3 film/freight/cut28.py
```

The conform checks the original PCM ranges, frame counts, chapter events, decoded sound, motion in every shot, agreement between the opening and the master and the decoded luma proxies of all 102 retained shots.
