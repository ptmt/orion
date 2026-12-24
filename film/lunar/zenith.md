# Zenith · tracking from the far side

[Kling 4.5 cut](../../references/Orion-zenith-kling45.mp4) · [17.5 s daylight master](../../references/Orion-zenith.mp4) · [Six frames](../../renders/lunar/zenith/sequence.png) · [Radiators](../../renders/lunar/zenith/radiators.png) · [Blender telescope pass](../../renders/lunar/zenith/Orion-zenith-daylight.blend)

The daylight master shows one flyby in real time, seen by a wide camera and a co-located tracking telescope. The edit has one cut. The operator follows the rising light, falls behind, corrects the pointing and tilts through the vertical. A small cant of the camera keeps the flight path close to upright. The blue jet carries over from the [previous plume study](README.md). The film has no audio.

| Film time, s | View | Distance to base | Tracking rate |
|---|---|---:|---:|
| 0 | Dish below Orion, 44.5° field | 356 km | 1.24°/s |
| 6.5 | Telescope takes over at 1.38° | 192 km | 4.25°/s |
| 10.1 | Zoom still closing | 120 km | 10.95°/s |
| 12.5 | Directly overhead at 0.223°, broadside | 100 km | 15.65°/s |
| 17.5 | Looking into the receding stern | 169 km | 5.46°/s |

## Camera and sky

The [wide plate](../../renders/lunar/zenith/wide-0.png) includes Mars as a warm point above the right-hand ridge, following [NASA’s description](https://science.nasa.gov/mars/). Its direction is staged 13° in longitude from the Earthward axis toward the orbital velocity and 5.5° above the lunar orbital plane. This is a fixed direction and an illustrative brightness with no dated ephemeris. As the camera tilts up, Mars and the ridge leave the bottom of frame.

The telescope magnification in the daylight master eases up over 5.65 s, ending 0.25 s before zenith. The [operator move](finder.py) uses a common set of pointing errors for both cuts, with small secondary oscillations and occasional overshoot. Faint star streaks are projected from a fixed synthetic catalogue with nominal 1/150 s exposure. The [reframing pass](finder.cpp) rolls the existing views around the line of sight, widens the Kling shot and extends the fading jet beyond the original crop. The source plates contain the tighter framing.

## Kling 4.5

[Matched comparison](../../renders/lunar/zenith/comparison.mp4) · Cycles above, Kling below. Run `python3 film/lunar/compare_zenith.py` with Pillow and macOS Arial after assembling both edits.

The two edits share the 6.5 s opening. The wider framing and slower approach were applied locally to the original Kling take. The raw Kling output starts with a mosaic of the references. The edit replaces its first 27 frames with an uninterrupted extension of the calculated wide camera and uses generated frames 27–263, zero based. The cut to the telescope now occurs at 7.625 s. Both versions run 17.5 s. For the 11 s telescope shot, [Kling 4.5 Preview](https://fal.ai/models/kling/v4.5-preview/reference-to-video/api) received [five daylight frames](../../renders/lunar/zenith/inputs.png) in time order and the [tracking prompt](zenith-kling.txt). This endpoint takes reference images. It does not import the source video or the trajectory. The times and geometry in the table apply to the Cycles master. The Kling pass is a visual interpretation.

The single 1080p request cost an estimated $2.71 at $0.246 per requested second. To preview the request in the original project, use `python3 film/lunar/plates.py zenith-kling` with the dependencies of film/restyle.py. Only --submit starts a paid job. Use --resume to retrieve a recorded result. The edit drops generated audio.

## Flight and optics

The [Earth departure solver](flight.py) still targets 100 km perilune with 0.10 g prograde thrust from the 420 km yard orbit. For this variant, the departure plane is rotated −65° around the Earth-to-encounter axis. The [station](zenith.py) is directly under perilune, 2.40° beyond the lunar limb as measured from the great circle dividing the two hemispheres. It is a different assumed site from the oblique pass. Earth is below the horizon. So is the Sun, at −11.96°. The Sun stays at least 7° above the ship's lunar horizon during the take. The close pass occurs 7 h 34 min 5 s after ignition at 27.32 km/s relative to the Moon. The geometry is staged, with no particular calendar date.

At zenith the 115 m hull subtends 3.95 arcminutes. It would occupy 2.7 pixels across the original 44.5° view at 1920 pixels wide. The telescope resolves about 567 pixels along its length with the assumed optics. The tightest framing is equivalent to roughly 9.25 m focal length on a 36 mm sensor. The shot assumes sufficient aperture, very short exposures and a mount capable of following the full angular rate. It does not simulate diffraction, servo lag or detector noise.

The [compositor](follow.py) rotates the original Kling background about a fixed optical centre, projects fixed synthetic stars, and tracks a point source with an axial plume for the first 156 frames. The telescope uses 264 individually rendered [Cycles views](telescope.py) of the actual 3D hull. Its camera works in ship coordinates with orthographic projection and frame width scaled by instantaneous range. Light time is included. The compositor applies the zoom, framing offsets, glow and plume. The Blender file contains only the hull pass. It opens near zenith at frame 145.

## What is actually red?

In the [matched crops](../../renders/lunar/zenith/radiators.png), the lower image shows the current daylight master and the upper image shows the earlier boosted version. Both share the same camera and Sun, and both keep the fictional exhaust. The [departure thermal estimate](../../docs/evidence/mission/hot-return.json) gives a hot end near 1078 K and tip near 1037 K, assuming equilibrium. The [visible-spectrum calculation](../../tools/radiator_light.py) puts the hottest material near 13.4 cd/m².

The daylight master uses a reference of [137,000 lux at 1 AU](https://ntrs.nasa.gov/api/citations/19700032164/downloads/19700032164.pdf#page=87). The scene convention is 85 cd/m² per unit of linear luminance. With a solar key of 8 the master scales thermal output by 8 × 85 / 137000. The earlier version lifts that contribution by about 200× before colour grading. Red is compressed again in the grade. Surface finishes, fill, detector response and exhaust emission are artistic, so the result is an order-of-magnitude comparison. The camera would readily resolve the panels with the assumed optics. Their red glow is difficult to see in sunlight.

## Rebuild

Run from the root with a C++17 compiler, Blender 5.2, its bundled NumPy and OpenImageIO, FFmpeg and ffprobe. The example uses macOS paths. Omit --metal for CPU rendering. The Blender command uses the project's film kit, including film/stern/shot.py. Skip it if using the [local source archive](../../renders/lunar/zenith/daylight-source.zip), which includes all the daylight plates and the local Kling take. The wide view reuses the already generated local renders/lunar/kling.mp4. No generation services are called.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
PY=/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13
mkdir -p references renders/lunar/zenith
c++ -std=c++17 -O3 -shared -fPIC film/lunar/finder.cpp -o renders/lunar/zenith/finder.so
"$B" -b --factory-startup --python-exit-code 1 -P film/lunar/telescope.py -- --metal --daylight
"$PY" film/lunar/follow.py wide
"$PY" film/lunar/follow.py close --daylight
"$PY" film/lunar/follow.py refs
"$PY" film/lunar/finder.py
sh film/lunar/finish_zenith.sh
"$PY" film/lunar/check_zenith.py
"$PY" film/lunar/follow.py extend
sh film/lunar/trim_kling.sh
"$PY" film/lunar/finder.py --kling
sh film/lunar/finish_zenith.sh kling
"$PY" film/lunar/check_zenith.py --kling
```

The Blender pass skips existing EXRs on a full run. Use a fresh daylight directory for a new lighting or geometry revision. The check halves the integration step, tests the overhead position and solar clearance, checks frame timing, and tests for dark panels at their projected positions in the daylight master. The Kling check verifies timing and image presence only.
