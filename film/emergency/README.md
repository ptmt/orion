# Orion · Cut 11

[Full cut](../../references/Orion-voyage-v11.mp4) · [Emergency and med bay](../../references/Orion-incident-v11.mp4) · [Compare cuts 10 and 11](../../renders/voyage11/Orion-emergency-compare.mp4) · [First ten seconds](../../references/Orion-shield-v11.mp4) · [Joint section](../../renders/voyage11/A07.png) · [Shot board](../../renders/voyage11/incident.jpg) · [Edit archive](../../renders/voyage11/Orion-edit-v11.zip)

The 24 fps master runs 6,889 frames. The 1,698-frame incident excerpt begins on the ladder and ends before engine cutoff. The comparison uses the same event frames in both versions and omits the extra pause on the call station.

| Master at 24 fps | Set | Action |
| --- | --- | --- |
| 00:03:22 | [A07](../../renders/voyage11/sector.blend) | A change of viewing angle reveals the plate boundary. The socket advances, makes the final turn and backs out along the drive axis. |
| 03:25:13 | [Alarm](../../renders/voyage11/alarm.blend) | The gamma detector crosses into alarm. After the gym feed cuts to emergency illumination, a repeater calls the crew to D4. |
| 03:33:04 | [Shaft](../../renders/voyage11/descent.blend) | From below on D2, then from above at the D4 landing at 03:54:06. The view lurches toward the threshold as Yan sinks. |
| 03:59:05 | [Call](../../renders/voyage11/call.blend) | The hand rises, trips the switch and falls away. A low view follows her weight onto the other arm. |
| 04:03:17 | [Latched indicator](../../renders/voyage11/hold.blend) | Keep the call light on for a beat in the quiet. Local telemetry precedes the retrieval sequence. |
| 04:16:04 | [Shelter](../../renders/voyage11/ward.blend) | Four occupied bunks, a pump on B1, the care log and the line to Mara's wrist lead into her first blink. |

## Physical continuity and limits

- [Section drawing source](../../renders/voyage11/section.blend). The removable 100 mm nose sector has a 32 mm clearance hole. The 30 mm shank passes through a washer and the sector into a tapped seat in the carrier. The final right-handed turn advances 3.5 mm. Only the illustrative section resolves the helix. The moving shot uses smooth thread envelopes. This defines a film detail. Preload, vibration locking, stresses, shield performance and manufacturing tolerances remain open.
- Deck heights, furniture and the crew poses come from the ship and Gamma caches. The export samples world-space mesh vertices from the original rig every other frame, with end poses. Blender animates the shape keys and renders the new cameras in Cycles. The previous gym and workshop feeds, crew reactions between the descents, rescue transport and waking shots are reused. Arms, fabric and webbing have approximate contact. The deck clocks represent jumps in elapsed ship time.
- The [incident branch](../../plot/incident.md) assumes a protected drive holding 0.10 g and a local medical bus remaining online after main bus A trips. The engine is still accelerating the ship. A different failure branch would require new motion. [NASA's avionics overview](https://www.nasa.gov/smallsat-institute/sst-soa/small-spacecraft-avionics/) discusses redundancy and its limitations. The alarm light is electrical. The relative detector trace supplies neither a patient dose nor an astrophysical source identification. A lack of crew replies alone cannot diagnose loss of consciousness.
- D4 has four restrained berths. A powered cartridge and a sealed line replace the gravity drip. [NASA's spaceflight medicine reference](https://ntrs.nasa.gov/citations/20050220674) discusses powered fluid delivery. The film shows no dose or infusion prescription. The pump and restraints are visual concepts.
- The story preserves the [fictional outcome](../../plot/incident.md). A rapid collapse due to severe neurovascular radiation injury followed by recovery after three weeks would contradict the [CDC clinical description of acute radiation syndrome](https://www.cdc.gov/radiation-emergencies/hcp/clinical-guidance/ars.html). The monitor identifies cell therapy as experimental. It records mission days 1,878 through 1,899. Neither the cause of collapse nor successful treatment can be inferred from these displays.

## Rebuild

Run from the root with the local source sets and caches of cuts 4 through 10, Python with Pillow and Playwright, Chrome, Blender 5.2, FFmpeg and ffprobe. The offline geometry export uses the local bundle in renders/gamma/build. All new photography is rendered in Blender. The saved files include the keyframes and can be reopened without Chrome. Retain the ship library next to the project.

```sh
python3 film/emergency/poses.py
blender -b --factory-startup --offline-mode --disable-autoexec renders/voyage4/bolt.blend -t 8 --python-exit-code 1 -P film/emergency/sector.py -- --keep --metal --samples 4
for set in descent call alarm ward
do
  blender -b --factory-startup --offline-mode --disable-autoexec -t 8 --python-exit-code 1 -P film/emergency/"$set".py -- --keep --metal --samples 4
done
blender -b --factory-startup --offline-mode --disable-autoexec renders/voyage11/call.blend -t 8 --python-exit-code 1 -P film/emergency/hold.py -- --keep --metal --samples 4
blender -b --factory-startup --offline-mode --disable-autoexec -t 8 --python-exit-code 1 -P film/emergency/section.py -- --keep --metal --samples 6
blender -b --factory-startup --offline-mode --disable-autoexec -t 8 --python-exit-code 1 -P film/emergency/verify.py
python3 film/emergency/cut11.py
python3 film/emergency/compare11.py
```

Omit `--metal` for CPU rendering. The new takes render at 1200 × 500 before assembly into the 1440 × 600 master. The archive has the edit reels, frame ranges, chapter list, stereo mix and a shot board. The clean archive reels for older takes use the earlier title and clock workflow.
