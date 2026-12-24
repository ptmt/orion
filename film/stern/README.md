# Orion at 0.50c · the last 20 seconds of thrust

[Watch the cut](../../references/Orion-cutoff.mp4) · [4K exterior](../../references/Orion-stern-4K.mp4) · [Bridge insert](../../references/Orion-console.mp4) · [Monitor feed](../../references/Orion-flight-display.mp4) · [Doppler comparison](../../renders/stern/long/doppler.png)

The edit cuts from Orion to its instrument panel at 14 s with six seconds left on the clock. All sources cover the same 480 frames at 24 fps. The exterior is 3840 × 1600, the console insert 2400 × 1000 and each display texture 2560 × 1440. The [ship](../../renders/stern/long/Orion-stern.blend) and [console](../../renders/stern/long/Orion-console.blend) have separate Blender scenes. Keep the [guidance](../../renders/stern/long/guidance.mp4), [instruments](../../renders/stern/long/instruments.mp4) and [power](../../renders/stern/long/systems.mp4) movies with the project when moving the console scene.

### Exterior

The [shared loader](../ship_library.py) links collections 01–07 and the experimental windings from [Orion.blend](../../models/current/Orion.blend). The assembly, orbital, stern and [lunar telescope](../lunar/telescope.py) scenes share 375 base meshes and 144 winding meshes. Materials, lights and extra hardware vary by shot. Keep the source model available when opening saved scenes. After changing the hull, rebuild the exterior and regenerate the [plan view](plan.py) from that scene before making new display movies.

The ship and camera travel together. The velocity changes by less than 0.0000001c in the shot. Each star has a fixed incoming direction and spectrum over this interval. Camera motion changes the framing. See [Zhang and Li on relativistic astronomy](https://arxiv.org/abs/1708.03002). The comparison uses the same simulated star catalogue and camera twice. In the lower crops the positions are held fixed to isolate the change in colour and brightness.

The 4K pass rasterises the Blender triangles for all 480 poses with four coverage samples per pixel. It projects the lighting from the two neighbouring 4K Cycles images, weighting by time and depth agreement. The default 16-frame interval gives 31 Cycles views. Newly revealed surfaces and moving specular highlights are approximations. The star field is integrated separately across the shutter with a larger point spread and higher exposure for readability. The 4K file contains no ion graphics.

The [converter](../../docs/mission-study.md) uses annihilation energy to accelerate separate working fluid to 0.85c. Its exhaust spectrum and particle composition are unspecified. The pale blue outlet rings and spill are an artistic cue. The camera starts outside the [trial annular plume](../../docs/drive-fit.md). No chemical flame is assumed.

### Flight console

The [console](../../renders/stern/long/insert.png) is an original film set. The shared centre display follows the three-unit layout described in [NASA's Artemis II reference guide](https://www.nasa.gov/wp-content/uploads/2026/01/a2-reference-guide-012825.pdf#page=89). The angled screens, restrained palette and bank of physical controls below them draw on [Crew Dragon flight displays](https://shanemielke.com/work/spacex/crew-dragon-displays/). The guarded switches and labels are specific to this fictional vehicle.

The centre display in Blender combines the instrument feed with a linked model of Orion. The standalone display movie and fast preview use an orthographic render of the exterior model. The left instrument tracks yaw and pitch errors in milliradians with a one-second trail. The right shows six seconds of bus and cold-stage history and polls each pump in turn. The pointing errors, fluctuations and polling sequence are illustrative. The power reserves and active path count come from the mission sample.

The [Blender camera](console.py) shifts with the operator's breathing and makes small framing and roll corrections. All three screens play their movies in Blender. For the preview, the [renderer](project.cpp) rasterises the console mesh at every camera pose and maps the three feeds onto the angled glass. It reuses one oversized Cycles image for the switches and bezels and approximates the movement of the reflections.

The [mission sample](telemetry.py) is the same one used for the exterior. The display reports the magnetic flux density at (24, 7.8, 0) m, the working-fluid mass and flow, the separate antimatter inventory and the hot radiator temperature. The nominal values remain steady at the displayed precision. The countdown runs at ship time.

The shield temperature is a **one-face equilibrium estimate**. Distributing 102 kW of absorbed power uniformly over the 19.5 m screen with emissivity 0.9 gives about 286 K. This ignores temperature gradients, internal heating, cooling loops and transient impacts. The 20 K cold stage serves the magnets.

Cyan tracks are a top projection of 145 selected grazing trajectories near the drawing plane. The display adds straight approach lines and samples a time window slowed by a factor of 3.33 million. Amber points depict neutral dust moving in straight lines, truncated at the shield in the drawing plane. The particle density and the repeated playback are illustrative. No dust impact or shield efficiency is inferred.

### Rebuild the 20-second shots

From the repository root with Blender 5.2, C++17, FFmpeg and Python with Pillow. The displays use macOS Helvetica Neue in regular and medium weights. Use Blender’s Python for NumPy and OpenImageIO. Omit `--metal` for CPU rendering.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13
mkdir -p renders/stern/long
c++ -O3 -std=c++17 tools/trace_habitat.cpp -o renders/stern/trace
c++ -O3 -std=c++17 -ffast-math -shared -fPIC film/stern/project.cpp -o renders/stern/long/project.so
"$PY" film/stern/check.py
"$B" -b --factory-startup --python-exit-code 1 -P film/stern/shot.py -- --long --metal --width 3840 --samples 8 --step 16
"$PY" film/stern/master.py
"$PY" film/stern/master.py --compare
python3 film/stern/compare.py
"$PY" film/stern/telemetry.py
"$B" -b renders/stern/long/Orion-stern.blend -t 5 --python-exit-code 1 -P film/stern/plan.py
python3 film/stern/monitor.py
"$B" -b --factory-startup -t 3 --python-exit-code 1 -P film/stern/console.py
"$PY" film/stern/insert.py --still
"$PY" film/stern/insert.py
sh film/stern/cut.sh
```

For changes confined to the side graphics, run `python3 film/stern/monitor.py --sides` and repeat the two insert commands and the cut. For a camera change, rerun the console command first.

To check saved scenes against the current hull, pass their paths to [check_hull.py](check_hull.py). It compares local vertex coordinates and face topology, then reports placement differences at frame one separately. For instance, tank 07B is still in transit in the yard shot. Visibility, extra props, modifiers and materials are outside this comparison.

```sh
"$B" -b --factory-startup --python-exit-code 1 -P film/stern/check_hull.py -- \
  renders/stern/long/Orion-stern.blend renders/assembly/yard/Orion-yard.blend
```

Append `--resume` to the Blender exterior command only when continuing the same setup. Pass matching `--step` values to the exterior and master commands to change the keyframe interval. The master can run with `--wait` alongside the first render in a fresh directory. All generated scenes and movies stay local.

## Original six-second study

[Ion study](../../references/Orion-stern-ions.mp4) · [Optical cut](../../references/Orion-stern-optical.mp4) · [Blender foreground](../../renders/stern/Orion-stern.blend)

One silent six-second take at 24 fps. The camera travels with the ship, starting just off the drive axis and sliding out until the bow shield and habitat coils clear the tanks. Both versions use the same 144 Cycles frames. The optical cut keeps the stars and the illuminated ship. The ion study adds slowed, false-colour proton tracks.

### What the camera sees

- **Ship.** The last departure sample in the [mission solver](../../tools/mission.py), including the wrap and brake loop, gives 930 K at the hot end, about 894 K at the other. The [thermal shader](../../tools/radiator_light.py) integrates the visible Planck spectrum. All eight fins are still under load. A long exposure makes the red visible. The cool keys, inspection lamps, seams and fasteners are film dressing. The fictional exhaust has no assigned optical emission.
- **Sky.** A synthetic star population with a dust lane travels through the [aberration and Doppler transform](https://arxiv.org/abs/1708.03002). The forward frequency factor is √3. For each unresolved blackbody the compositor shifts its temperature by D and scales its solid angle by 1/D². The camera shares the ship’s velocity, so the hull keeps its shape. Camera rotation accounts for the short stellar blur. Brightness, bloom and colour grading are artistic.
- **Ions.** The [field solver](../../tools/trace_habitat.cpp) steps protons past 36 finite rectangular windings at fixed rigidity. The film selects 523 outward escapes from 840 seeded rays entering at radii of 9.76–11.6 m. Tracks that pass inside 8.75 m are excluded. Outside the 32 m study sphere they continue in straight lines and fade. This selection omits impacts and cannot measure shielding performance.
- **Timing.** Only the particle clock is slowed, by about 3.33 million times. One film second covers 45 m of proton travel. The compositor includes the change in light travel time relative to the bow and uses the EXR depth pass for occlusion. Blue marks stronger bends. At 0.50c and 1 T the [proton gyrofrequency](https://www.classe.cornell.edu/~liepe/webpage/docs/P4456L2.pdf) is about 13 MHz, far below visible light. The tracks are a visualisation of the trajectories.

### Rebuild the short version

Run from the root with Blender 5.2, C++17 and FFmpeg. Use Blender’s Python for NumPy and OpenImageIO. These paths are for macOS. Omit `--metal` for CPU rendering.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13
mkdir -p renders/stern
c++ -O3 -std=c++17 tools/trace_habitat.cpp -o renders/stern/trace
"$PY" film/stern/check.py
"$B" -b --factory-startup --python-exit-code 1 -P film/stern/shot.py -- --metal --width 1440 --samples 20
"$PY" film/stern/finish.py
sh film/stern/encode.sh
```

For stills, append `--frames 1 72 144` to both the Blender and finish commands and skip encoding. The Blender file contains the hull, lighting and animated camera. The saved camera matrices and linear multilayer plates feed the separate sky and ion passes. Rerun just the finish and encode steps to change the particle treatment or grade. Regenerate all plates after changing the camera or resolution. All generated files stay local.
