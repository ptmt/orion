# Orion: compact winding dry-fit for reserve channel D

The [full-hull check](full-hull-integration.md) showed that covering the existing coil flanges with a larger nose disk would distort the whole vehicle. Keep the **Ø8.2 m** disk. Replace only the upper and lower coil proxies for the aftmost reserve channel D at x = 13.37 m, where the 1° shadow is tightest. Use two alternatives and retain the original shape as a control.

## What was fitted

Use the [original bend template](../tools/build_r0.py) and keep x stations, x half-lengths, bend families and the winding offsets. Change only the flange centerline half-width in y and centerline height |z|. The 583-object original Blender scene is the input. During each dry-fit the 48 original D objects are removed, **including all D feeds, isolators, clamps and power/cryogenic boxes**. No other channel is repackaged. New D flanges and the eight drawn winding paths on each side are evaluated as Blender bevel meshes. Check triangle crossings against nearby retained film geometry and repeat the existing guarded brake-proxy checks with the substituted geometry. There is no fitted service package or certified clearance.

| D coil centerline | Flange / winding margin at 1° (evaluated vertices) | Nearby retained mesh crossings | Signed Bz axis integral, nT·m per A·turn |
|---|---:|---|---:|
| Original control, 4.47 m / 4.18 m | −2.500 / −2.499 m | None detected | −5.87 |
| Narrower / higher, 2.15 m / 2.70 m | +166 / +140 mm | None detected | −3.15 |
| Wider / lower, 2.45 m / 2.40 m | +190 / +184 mm | None detected | −3.69 |

Margins apply to the bare bevel meshes at all incidence azimuths. An independent conservative bound combining the extreme radial reach and furthest axial reach is **+152 / +128 mm** for narrower/higher and **+174 / +173 mm** for wider/lower. Both alternatives also leave the four guarded brake proxies free of tested intersections. No allowance has been checked for assembly tolerances, vibration or installed insulation. The nominal winding-to-cold-panel plane distance is approximately **104 mm versus 404 mm**; that plane is a reference, not a measured assembly clearance.

The axis integral is a **normalized diagnostic**, integrated from x = −80 m to x = 0 using the drawn paths, 1 A·turn per eight-path pack and the same winding polarity convention in each case. The compact shapes retain about 54% and 63% of the control's signed integral magnitude. This calculation neither ranks aperture coverage nor implies that more current would restore it.

## Next discriminating test

Build feeds and isolators onto **wider/lower first**, because it leaves more space in these checks. Keep narrower/higher as the control in case the field and trajectories favor its aperture. The existing feed riser at |y| = 3.52 m does not follow either new winding and cannot be carried over. For x = 14.65 m, a 76 mm tube radius and 100 mm shadow allowance at 1°, the theoretical centerline |y| limits are **2.48 m** at z = 2.70 m and **2.77 m** at z = 2.40 m, before bends, mount or insulation. The old isolator pickup at |y| = 2.56 m also lies beyond either tested flange centerline half-width. A/B/C still retain their outboard geometry.

After fitting the services, compare the variants with identical [145.15 MeV](capped-baseline-loads.md#protection-preserve-the-exact-cruise-energy) charged-particle seeds, fields on and off, and separate downstream crossings, hardware hits and unresolved tracks. Neither design is selected. No transport result, complete magnetic system, load path or film-model change is claimed.

```sh
blender -b models/exterior/Orion-Exterior.blend -t 4 --python-exit-code 1 \
  --python tools/dry_fit_compact_d.py -- /tmp/orion-compact-d.json
```

[Dry-fit data](evidence/compact-d/result.json).
