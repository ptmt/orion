# Orion above a far-side station

[Horizontal pass · Kling 4.5](../../references/Orion-crossing-kling45.mp4) · [Cycles version](../../references/Orion-crossing.mp4) · [Nine frames](../../renders/lunar/zenith/crossing.png) · [Edit and rebuild](crossing.md)

[Zenith · Kling 4.5](../../references/Orion-zenith-kling45.mp4) · [100 km overhead with a tracking telescope](../../references/Orion-zenith.mp4) · [Flight geometry, optics and radiator comparison](zenith.md)

## Oblique pass

[Real time · 24 fps](../../references/Orion-lunar.mp4) · [Locked camera · 60 fps](../../references/Orion-lunar-60.mp4) · [Fictional plume · 24 fps](../../references/Orion-lunar-plume.mp4) · [Shutter comparison](../../renders/lunar/comparison.png)

This shot fits between engine ignition and the scouts' release in [Two taps](../../plot/screenplay.md). Watch the light move up from left to right above the dish. All three shots run at real speed. The 60 fps cut includes a little empty sky at both ends.

## Where to put the camera

The [flight calculation](flight.py) starts in the yard's circular 420 km orbit and applies the [mission acceleration](../../ship_model.json) of 0.10 g along the instantaneous geocentric velocity. It uses RK4 with Earth gravity and the differential acceleration of a moving Moon. The solver adjusts ignition angle and inclination for a 100 km pass near the lunar north pole. The assumed lunar orbit is circular and synchronous, with the Sun in its plane near quadrature. This is a staged departure geometry. A dated ephemeris, solar tides, terrain occultation and the subsequent turn toward Alpha Centauri are outside the calculation.

At closest approach to the Moon, 7 h 34 min 1 s after ignition, Orion moves at 27.29 km/s relative to the Moon and 27.31 km/s relative to Earth. The station is 7° ahead of the point below perilune and 10° off track, 6.81° beyond the Earth-facing hemisphere. The shot begins 3.30 s after perilune. The Sun is 1.96° below the station horizon and at least 7.18° above the ship's lunar limb. The entire Sun clears the Moon throughout the shot. At mid-frame the angle between the Sun and the observer seen from the ship is 13°.

| In a 45° wide frame | Left edge | Centre | Right edge |
|---|---:|---:|---:|
| Seconds after perilune | 3.30 | 8.27 | 13.38 |
| Height above mean surface, km | 102 | 114 | 136 |
| Distance to observer, km | 353 | 333 | 367 |
| Elevation | 11.35° | 14.92° | 16.17° |
| Angular speed | 4.18°/s | 4.70°/s | 3.85°/s |
| Apparent length of 115 m hull | 1.07′ | 1.18′ | 0.96′ |

Angular speed is the transverse speed divided by slant range. A directly overhead 100 km pass would reach 15.6°/s. A broadside pass 1,000 km away would reach 1.56°/s. The [JPL constants](https://ssd.jpl.nasa.gov/sats/phys_par/sep.html) and [NASA mean separation](https://science.nasa.gov/moon/facts/) set the scale.

## What makes the light

At centre the hull spans about 0.8 pixel at 1920 × 1080. The white core and halo in [shot.py](shot.py) model a camera's response to a point. The motion includes the light travel delay and samples the exposure interval. The fixed stars, optical spread and display gain are artistic. The plate and the spacecraft share a lighting scenario, with separate rendering and no photometric calibration.

For a diffuse surface, use the visual flux ratio to the Sun of ρ A / (π d²), with distance in metres and A the effective projected area including the illumination cosine. The [ESA proceedings](https://conference.sdo.esoc.esa.int/proceedings/sdc8/paper/54/SDC8-paper54.pdf) discuss the dependence on geometry and reflectance. At 333 km a 300 m² equivalent patch with reflectance 0.10 gives magnitude −1.6. For 1,000 m² and 0.35 the result is −4.3. These are illustrative cases. Real surface finishes, occlusion and specular glints could change the result substantially.

At 1/48 s the light travels 0.098° during exposure. At half a second it travels 2.35°. The comparison uses 3× crops and normalizes exposure to isolate the effect of motion. A [comet's tails](https://science.nasa.gov/solar-system/comets/facts/) require released material interacting with sunlight and the solar wind. The [fictional converter](../../mission_design.json) specifies 0.85c exhaust but gives no visible spectrum, emissivity or lifetime. The optical cut includes reflected sunlight alone. In the alternate cut a steady blue jet follows the aft axis, fading by a factor of e per 2 km, about 7.8 microseconds of travel at 0.85c in the ship frame. Its brightness, colour and spread are invented.

## Rebuild

The [local source archive](../../renders/lunar/source.zip) contains the scripts, ship parameters and three clean plates. Extract into an empty directory and create a references directory if necessary. Run from the project root with NumPy, FFmpeg and ffprobe. The example uses Blender's bundled Python for NumPy. The last line uses Pillow and the macOS Arial fonts.

```sh
PY=/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13
mkdir -p references
"$PY" film/lunar/flight.py
"$PY" film/lunar/shot.py
"$PY" film/lunar/shot.py --locked
"$PY" film/lunar/shot.py --plume
"$PY" film/lunar/check.py
python3 film/lunar/compare.py
```

[Checks](check.py) halve the integration step, check solar clearance and far-side geometry, and locate the bright core on decoded frames away from the border.

## Foreground generation

The built-in [ImageGen prompts](imagegen.txt) produced [base.png](../../renders/lunar/base.png). [Nano Banana 3 Edit](https://fal.ai/models/google/nano-banana-3/edit/api) used [nano.txt](nano.txt) for [nano.png](../../renders/lunar/nano.png). [Kling 4.5 Preview](https://fal.ai/models/kling/v4.5-preview/reference-to-video) used [kling.txt](kling.txt) for [the moving plate](../../renders/lunar/kling.mp4). The compositor discards generated audio. The requested dish movement is subtle. Its pointing does not drive the trajectory.

The Nano Banana usage record gave $0.07035. Ten requested seconds of Kling at 1080p at $0.246/s bring the estimated fal total to $2.53 before any account adjustments. No paid runs are needed to rebuild. In the original project, [plates.py](plates.py) uses the existing fal client in film/restyle.py. Choose nano or kling to preview, add --submit for a paid request or --resume to retrieve a recorded job.
