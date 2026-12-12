# Orion: where to put the dedicated cryocooler radiator

![Two radiator orientations and a whole-spacecraft view of Orion](evidence/cryo-fins/Orion-Cryo-Fin-Study.webp)

[Blender scene with the upper and lower radiator panels](../models/cryo-fins/Orion-Cryo-Fin-Study.blend). This is a geometric dry fit, not a thermal equilibrium or structural analysis.

## What was held constant

[Layout A](systems-layout.md) and the original R0 pairs A/B/C/D, including service blocks and supports, share x = 0. The placeholder coils were removed. The nose, habitable volume, and aft radiators are from Layout A. This is a notional fit, not a redesign of the nose or magnetic module.

Only the outward face of each panel is active: 6.2 × 1.3 m, x = 12–18.2 m. The two faces total 16.12 m². Only the panels were rotated; the coils and mounts stayed in place.

| Orientation | Intersections with scene geometry | Shadow of an ideal 8.2 m diameter disk |
|---|---|---|
| Lateral, y = ±3.20 m, normals ±Y | Each panel intersects one D service block | 0.396 m margin at 1°; 0.077 m at 2° |
| Top and bottom, z = ±3.20 m, normals ±Z | No triangle intersections, including with a 0.10 m expanded panel envelope | Same margin |

The interference test clips triangles from the evaluated mesh against rectangular volumes. Passing this test says nothing about new pipes, mounts, or removal clearances. The shadow check applies to the panels, not the protruding R0 coils or particle transport. The angles are sensitivity cases, not an adopted pointing tolerance.

## The panels fit, but hardware blocks part of their view

Each outward face was sampled with 60,000 rays from uniformly distributed points, with cosine-weighted directions in its outward hemisphere. Each ray counts only the first object it hits. In the current mesh, **78.9%** of the combined view opens directly to space (47,233/60,000 bottom, 47,428/60,000 top). No rays reached the modeled hot panels. The main nearby obstruction is the D channel flanges, which account for around 14.5% of all sampled directions. These fractions apply to the modeled surroundings, not a future assembly. [Raw counts](evidence/cryo-fins/cryo-fin-diagnostics.json).

At 275 K and ε = 0.9, the ideal emission from 16.12 m² to unobstructed space is **4.70 kW**. With the measured view fraction, **3.71 kW** is radiated *directly* to space. That is 0.34 kW below the illustrative **4.05 kW** from the [previous study](r1-magnets-and-loads.md). This is not net heat rejection: cooler hardware could absorb some energy, while warmer hardware could heat the panels. The test did not model hardware temperatures, specular reflection, the backs of the panels, or heat transfer from the cryocooler. See [NASA on thermal balance and view factors](https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/).

At the same area and temperature, without crediting heat exchange with nearby hardware, the panels need at least **86%** direct view to cold space. Use this as a target for repackaging D and siting the panels: try more axial clearance or a clearer view rather than only adding width. Then check full heat exchange, cryogenic feeds, the 1 g mounts, and the magnetic field separately. The dry fit validates none of these.

## Reproduce

```sh
blender -b -t 10 --python-exit-code 1 --python tools/check_cryo_fins.py -- \
  models/shield-r0/Orion-Shield-R0.blend \
  models/systems-layout/Orion-Systems-Layout.blend /tmp/orion-cryo-fins
python tools/assemble_cryo_fins.py /tmp/orion-cryo-fins
```
