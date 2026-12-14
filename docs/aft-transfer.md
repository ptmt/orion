# Orion: aft transfer and service reroute

![Blender view of the tapered aft transfer and a dimensioned cabin-neck section](evidence/aft-transfer/Orion-Aft-Transfer.webp)

[Editable Blender review](../models/aft-transfer/Orion-Aft-Transfer.blend) · [Cabin bridge comparison](cabin-bridge-cutaway.md) · [Film exterior](exterior-design.md)

## Candidate architecture

Keep the four inboard axial members on a pickup radius of 0.66 m through the aft cabin neck at x = 26.20 m. Behind that neck, fan the load outward to four points on the existing aft rail circle (r = 1.54 m) at x = 27.25 m. A separate candidate cross-frame joins the four outer nodes. The amber pieces are blockout envelopes for the new load path, not load-rated fittings or finished hardware.

The dashed circle in the section is the **old** 0.797 m service envelope. It cannot coexist with the inboard bridge as previously reserved. Replace that reservation at the aft neck with four straight Ø110 mm route envelopes centered at r = 0.25 m, shown in blue. Their combined radial extent is 0.305 m. They are unallocated lanes, not specified cable bundles or coolant pipes. The model routes them only from x = 23.40 m through x = 28.10 m; connections, bends, isolation, service access and actual capacity are open.

At x = 26.20 m the clevis envelopes are Ø260 mm. Their outer radius is 0.790 m against a 0.900 m nominal cabin boundary (**110 mm raw radial margin**). Their inner radius is 0.530 m, leaving a **225 mm conservative radial band** to the new service envelopes. No allowance has yet been taken for an actual pressure boundary, tolerances or installation. This is a geometry change in a separate review file; the film exterior, its cameras and the preceding cutaway are unchanged.

## Why the receiving frame matters

Each sloping member moves 0.88 m outward over 1.05 m axially, about 40° to the ship axis. In an ideal two-force-member sketch carrying an axial load share P, its axial member force is P × sqrt(1 + (0.88/1.05)²) and its radial reaction is P × 0.88/1.05. Actual loads depend on the joints and load sharing.

| Cabin bridge case at 0.50 g, illustrative 100 t | Axial share at the most loaded node | Force in its inclined leg | Radial reaction at its node |
|---|---:|---:|---:|
| Centered | 123 kN | 160 kN | 103 kN |
| Prior sensitivity: 250 mm diagonal offset | 215 kN | 281 kN | 181 kN |

The four radial reactions can sum to zero in the centered case while still loading the frame at each pickup. The image does not establish a stiffness, mass or strength for that frame. Next structural checks: model joint moments and restraint, accommodate an actual pressure fitting and service bends, and trace the reversed load case to the real braking-force application points.

## Return to protection: separate the geometry from the physics

A first recheck from the evaluated scene meshes uses an ideal solid Ø8.2 m disk at x = 0. For every downstream mesh vertex, the worst azimuth at tilt α consumes radial extent hypot(y,z) + x tan(α) at the disk plane. The table gives the smallest remaining margin across each tested group. These are geometric values with **no** added clearance, no surface erosion or field model, and no implication of acceptable damage at any angle.

| Evaluated mesh group | Axial | 0.4° | 1° | 2° | First loss of full geometric shadow |
|---|---:|---:|---:|---:|---:|
| Cool radiator panels (film) | +0.813 m | +0.686 m | +0.496 m | +0.178 m | 2.559° |
| Hot wings, headers and mounts (film) | +0.380 m | +0.031 m | −0.493 m | −1.366 m | 0.435° |
| New aft adapter blockout | +2.430 m | +2.239 m | +1.953 m | +1.475 m | 5.079° |

For these groups, the aft adapter is not what drives shield size. At a 1° geometric test angle the same hot wings would need an ideal **Ø9.19 m** disk (about 25% more projected disk area), or a revised wing layout with the current shield. This is a comparison angle, not a flight attitude requirement or a selected shield. Compare the larger disk with the inward wing option at equal heat-rejection requirements before changing the film silhouette. Then run charged particles with field off/on over the **same** physical geometry and score protected-plane crossings as well as hardware hits; treat neutral dust, heat and erosion separately. Braking attitude remains open. See [Layout A](systems-layout.md) and [the exterior backlog](exterior-design.md).

The [hot-wing shadow trade](hot-wing-shadow.md) now compares those options with a fixed cant and a direct sky-view check.

## Reproduce

From the repository root with Blender 4.3 and Pillow. Use the existing cabin bridge review as input, not the film file. Set `ORION_FONT_DIR` if DejaVu Sans is installed elsewhere.

```sh
blender -b -t 8 --python-exit-code 1 --python tools/build_aft_transfer.py -- \
  models/cabin-bridge/Orion-Cabin-Bridge.blend /tmp/orion-aft-transfer
python tools/assemble_aft_transfer.py /tmp/orion-aft-transfer
blender -b models/exterior/Orion-Exterior.blend --python-exit-code 1 \
  --python tools/check_reference_shadow.py -- film
blender -b /tmp/orion-aft-transfer/Orion-Aft-Transfer.blend --python-exit-code 1 \
  --python tools/check_reference_shadow.py -- joint
```
