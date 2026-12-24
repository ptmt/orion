# Orion film model · long-duration habitat

![Technicians inspecting the crew module at hatch height](../references/Orion-Habitat.jpg)

![The shield resting face-up on a low inspection fixture](../references/Orion-Shield.jpg)

![The same shield and six-bay habitat fitted to the orbital truss](../references/Orion-Wide-Orbit.jpg)

## Flyby 02

[Three frames and the ten-second Blender shot](../film/README.md) follow the same 70.3 m ship from the outer shield tiles to a full view over Earth. This shot uses a spherical Earth with independent surface, cloud and atmosphere layers. The earlier orbital still above uses a photographic background.

The [115 m split-bay prototype](r5-split-layout.md) keeps the 12 m × 22 m habitat and adds a 17 m shield and 24 working-fluid cells. The film shots retain the earlier 16 m shield and aft structure. See the [H1 deck basis](habitat-h1-basis.md) for interior planning.

## Scale and continuity

The two hangar stills and the orbital view show the same earlier design. The standing technicians measure 1.80 m to the top of the hard hat. The hangar uses procedural geometry, materials and lighting throughout. The orbital background uses [NASA photograph ISS036-E-036601](https://images-assets.nasa.gov/image/iss036e036601/iss036e036601~orig.jpg) from Expedition 36.

| Dimension | Compact R5 | Long-duration film study |
|---|---:|---:|
| Shield diameter | 10 m | 16 m |
| Habitat shell diameter | 6 m | 12 m |
| Habitat shell length | 7.7 m | 22 m |
| Nominal body length | 56 m | 70.3 m |

Six 3 m bays along the thrust axis and two 2 m end sections give the crew module its length. The hatch and exterior fittings bring the modeled assembly to 22.58 m long and 12.37 m across. The aft truss, radiators and drive move back 14.3 m. The former external store cells are omitted from this study.

The brief is four people for 15 years. One possible allocation is private cabins, a shared galley, exercise and medical space, operations, life support, and stores and repair. Only the exterior is modeled. Usable volume, circulation, consumables, redundancy and shielding still need an interior study. The [compact R5](r5-layout.md) engineering results apply to the original hull. The larger shield borrows the diameter from the [separated-bay study](r5-separated-bays.md), which also identifies a braking clearance problem.

## Render the current model

The archived images above document the earlier film study. The [renderer](../tools/render_film.py) now links the [current 115 m ship](../models/current/Orion.blend). Run from the repository root with Blender 5.2.

```sh
for shot in hangar shield orbit; do
  blender -b --factory-startup --python-exit-code 1 -P tools/render_film.py -- "$shot" \
    --cpu --width 2640 --samples 40 --frames 36 --save
done
```

Each shot writes `Orion.blend` and `still-36.png` under `renders/habitat/`, `renders/shield/` or `renders/wide-orbit/`, respectively. The two ground scenes each contain only the assembly under inspection. The orbital scene contains both.

[Screenplay](../plot/screenplay.md)
