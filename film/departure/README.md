# Orion · Cut 21 · Departure and deep space

[Film](../../references/Orion-voyage-v21.mp4) · [From the yard camera](../../references/Orion-launch-v21.mp4) · [With the previous orbit shot](../../references/Orion-departure-v21.mp4) · [Outbound lighting](../../references/Orion-flight-v21.mp4) · [Cutoff](../../references/Orion-cutoff-v21.mp4) · [Lighting comparison](../../renders/voyage21/lighting.png) · [Synchronized views](../../renders/voyage21/Orion-lighting-compare.mp4)

The [edit list](../../renders/voyage21/edit.csv) has 100 shots over 7,358 frames at 24 fps. Cut 21 starts with [Cut 20](../telephoto/README.md), retains its 1,200 mm lunar shot and adds 264 frames before the Moon. The remaining cut points and audio cues move together. The [shot board](../../renders/voyage21/boards.jpg) samples each setup. Times below are minutes, seconds and frames.

## Two views from Earth orbit

- **00:26:14 · [Station 04](../../renders/voyage21/release.blend).** The tanker has cleared. A truss, array and gimbal on an imagined orbital yard remain fixed beside a 32 mm camera. The complete 115 m vehicle drifts past at an assumed 14 m/s relative to the yard. From first to last exposure the bow moves 97.42 m. The main engine stays dark. The separation impulse and transfer-line disconnection occur off screen.
- **00:33:14 · [Main engine start](../../renders/voyage21/ignite.blend).** A time cut goes to a separate observer about 2 km away with a 505 mm lens. The assumed acceleration changes by 0.10 g one second into the view. The camera stays off the exhaust axis. The first shot does not establish a safe firing distance. The second checks angular clearance from the observer and Earth for a 5° test cone. It does not model scattered particles, radiation exposure, the station orbit or a transfer trajectory. The pale blue exhaust follows the [lunar convention](../voyage/daylight.py). The converter spectrum is unknown.
- **00:37:14 · Lunar Flyby.** Time elapses again. The later Moon sequence keeps its original ground track. The sound design follows vibration at the station and a separate hull pickup at startup. No exterior pressure wave crosses the vacuum.

The plates reuse the [orbital yard](../assembly/yard.py) and the existing [Solar System Scope](https://www.solarsystemscope.com/textures/) day and cloud maps under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The Earth mesh uses a reduced distance and radius together, preserving its angular diameter at a reference altitude of 420 km. The ground texture shift is illustrative.

## Lighting audit

| Sequence | Light budget and edit decision |
| --- | --- |
| Shield, tank installation, transfer, Earth limb | Direct sunlight, Earth return and local work lamps. Keep the existing daylight photography. The new departure views use the same maps and a broad blue Earth return. |
| Lunar observatory, crossing and crew | Direct sunlight and terrain return are plausible here. Keep the low-key lunar ground and cabin practicals. The 1,200 mm camera stays in the cut. |
| Scouts, M-17, laser, recovery | Early outbound. Keep the solar key and local sources. The older scout shots retain artistic sky and rim fills. [Scout 02](../inspection/README.md) already uses local lamps. The maps and simulated telemetry have no exterior light budget. |
| **03:12:00** · [Day 72](../../renders/voyage21/alone.blend) | Remove the bright key, blue fill, ambient sky and decorative glint. Keep residual sunlight from aft. The radiator faces appear first. The inspection lights switch on from the spine to the two tank rows. |
| **03:18:00** · [Day 1,878](../../renders/voyage21/burn.blend) | Cut closer to the tank insulation. Remove the external key, rim lights and shield spotlight. The joints appear as the two lamp groups switch on. |
| Cabin tour, emergency, care and recovery | The living decks use onboard lighting. The emergency uses the local indicators, alarm and reserve circuit. The [gamma event](../emergency/alarm.py) has no visible external flash. Interior fills, monitor feeds and the memory insert retain their own exposure conventions. |
| **04:53:04** · [Day 1,944](../../renders/voyage21/stern.blend) | The hot fins, cold inspection patches, outlet ring and local spill remain. No distant key. The console retains its schematic ship lighting. |
| **05:01:02** · [Coast begins](../../renders/voyage21/depart.blend) | Cut back after thrust stops. Remove the drive glow and plume. Keep position markers and inspection lights. The observer coasts at 110 m/s relative to Orion, as in the earlier film. |

### How much light remains?

[Near Earth](https://science.nasa.gov/earth/earth-observatory/climate-and-earths-energy-budget/) a surface facing the Sun receives about 1,360 W/m². [Inverse square scaling](https://astrobiology.nasa.gov/nai/media/medialibrary/2013/10/Astrobiology-Educator-Guide-2007.pdf#page=25) at 126.84 AU gives 0.0845 W/m², about 1/16,090 of the reference. The distance flown approximates solar distance here. The exact departure vector, Earth's initial position and relativistic correction to the solar spectrum are omitted. Day 72 is near the story's nominal heliopause. Its position depends on direction and solar activity.

[The mission calculation](night.py) uses 0.10 g proper acceleration and the existing wrap and brake loop mass. The final powered sample lies 1.499 light-years from departure. Sun and sky illumination are omitted on the last three exteriors. The camera background uses aberrated star directions and illustrative intensities. It cannot illuminate the ship.

The [visible emission model](../../tools/radiator_light.py) samples the Planck spectrum and the CIE 1931 observer. It drives the linked eight fins with the axial temperature gradient intact. The interpolated peak is 1,072 K on day 72, 935 K on day 1,878 and 930 K just before cutoff. We hold that last value over the first 5.5 seconds of coast as a thermal inertia approximation. At the [steady coast temperature of 548 K](../../docs/hot-return.md#matched-blender-views) visible emission is negligible. There is no late, equilibrated coast view in this cut. Cooling time and the visible emissivity of the actual coating remain open.

The dark views use the ten bow and habitat fixtures from Cut 19 and twelve tank lights on six mounts at x = 61.1 m. Their collar fits between the opposing domes. The new fittings have 0.19 m radial margin at a 1° allowance. The [geometry check](check.py) tests contacts and clearance. Load paths, thermal expansion and the electrical budget still require engineering. Exposure, spotlight intensity and detector response are photographic choices. The render is a visibility study.

## Rebuild

Use the Cut 20 sources and the Cut 19 inspection set with the linked Orion library. The local dependencies include Blender 5.2, Node with the existing Three.js and esbuild cache, FFmpeg and Python with Pillow. Append `--cpu` to the shot arguments on hardware without Metal. The locked views reuse identical frames only when the lighting state is unchanged. The station, startup and receding ship render every frame.

```sh
mkdir -p renders/voyage21
node film/departure/stowed.mjs
B=/Applications/Blender.app/Contents/MacOS/Blender
for take in release ignite alone burn stern depart
do
  "$B" -b --factory-startup --offline-mode --disable-autoexec -t 8 --python-exit-code 1 -P film/departure/shoot.py -- "$take"
done
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/departure/check.py
"$B" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/departure/finish.py -- ignite alone
python3 film/departure/cut21.py
python3 film/departure/compare.py
```
