# Orion R5 in the assembly hall and low Earth orbit

## Concept stills

These AI-generated stills use Blender renders of R5 as visual references. The crew and equipment suggest scale, and the closer orbital angle explores surface finishes in low sunlight. Exact dimensions and hardware details may differ from the model.

![Technicians inspecting the shield and habitat in the assembly hall](../references/hangar-concept.webp)

![The assembled Orion above Earth, viewed from the shield](../references/orbit-concept.webp)

## Blender camera study

The optional ten-second camera study pairs the two shots below. See the [screenplay](../plot/screenplay.md) for the orbital opening.

### 00–04 s · Earth

A low camera tracks past two separate assemblies in a high bay. The 10 m shield sets the scale. The warm work lights pick out the graphite face and the habitat's hatch against the cooler overhead fixtures. This optional prologue cuts directly to orbit. No launch or change to the screenplay is implied.

### 04–10 s · Orbit

The camera arcs about 89° from the shield toward the drive and crosses the ship's equatorial plane. The key light stays fixed in world space. A broad blue light below the vehicle supplies Earth bounce. The drifting background uses [NASA photograph ISS036-E-036601](https://images-assets.nasa.gov/image/iss036e036601/iss036e036601~orig.jpg), taken over the South Pacific by the Expedition 36 crew on 22 August 2013. The shot uses a flat photographic background and an artistic camera path. It does not simulate orbital mechanics.

The hull follows the [R5 study](r5-layout.md) using the saved cargo layout and editable R1 source. Face tiles, mounting brackets, hatch, insulation, paint, support stands and the building are film details. Keep them out of fit and thermal calculations.

## Reproduce

Run from the repository root with Blender 5.2 and FFmpeg. The first invocation for each shot writes a full-resolution PNG and a standalone editable scene under `renders/<shot>/`. The second produces the lighter 24 fps preview frames. Use `--cpu` to skip Metal compilation on macOS.

```sh
scene=models/integration-r1/Orion-Integration-R1.blend
for shot in hangar orbit; do
  blender -b "$scene" --python-exit-code 1 -P tools/render_film.py -- "$shot" \
    --width 2400 --samples 36 --frames 36 --save
  blender -b "$scene" --python-exit-code 1 -P tools/render_film.py -- "$shot" \
    --width 1152 --samples 8 --movie
done
ffmpeg -framerate 24 -i renders/hangar/%04d.png -framerate 24 -i renders/orbit/%04d.png \
  -filter_complex '[0:v][1:v]concat=n=2:v=1:a=0' -c:v libx264 -crf 15 \
  -pix_fmt yuv420p -movflags +faststart renders/Orion-Assembly-Orbit.mp4
```

For a finishing pass, increase both movie renders to `--width 3840 --samples 128`. For single-frame lighting checks, omit `--movie` and pass frame numbers such as `--frames 1 48 96`.
