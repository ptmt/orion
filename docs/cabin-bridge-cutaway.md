# Orion: cabin bridge cutaway

![Two cabin cutaways comparing an inboard bridge and lateral ring pickups](evidence/cabin-bridge/Orion-Cabin-Bridge.webp)

[Editable Blender cutaway](../models/cabin-bridge/Orion-Cabin-Bridge.blend) · [Unchanged film exterior and shot presets](exterior-design.md#render-from-the-saved-scene)

## What is shown

The [Layout A](systems-layout.md) fore longerons end at x = 18.50 m on a 1.42 m pickup radius. The aft longerons start at x = 26.20 m on a 1.54 m pickup radius. The render opens the cabin envelope and compares two ways to span that 7.70 m interruption.

- **A: inboard bridge.** Four amber axial members on a candidate 0.66 m pickup radius, with separate fore and aft adapters. They illustrate continuity between the two frames. The adapters are witness geometry; the moment transfer and connection details are not modeled.
- **B: inboard bridge with lateral restraint.** Cyan ties add a hypothetical pickup at x = 23.95 m, giving 5.45 m and 2.25 m bays. The cyan ring is a proposed receiving structure at the existing rib station. It must resist lateral motion in both transverse directions and carry those reactions into a stiff structure. Drawing a closed ring does not establish that restraint.

**The main clash is at the aft neck.** A straight Ø190 mm copy between the original pickup circles crosses the drawn cabin envelope at x ≈ 18.68 m and x ≈ 25.60 m (centerline, radial check). At x = 26.20 m, the nominal outer radius of the cabin is 0.900 m and the existing service envelope is 0.797 m, leaving approximately 103 mm of raw radial space. A separate Ø190 mm tube cannot fit in that annulus. The dashed violet witness marks the existing service envelope; the proposed inboard members occupy it. The cutaway therefore reserves a corridor only if services are integrated with the bridge or rerouted. The opened hull is a capped render envelope, not a pressure vessel or receiving structure.

## Screening calculation at 0.50 g

This repeats the [Euler example](cabin-bridge-sizing.md) with the same illustrative 100 t through the cut, four Ø190 mm tubes of equal wall thickness, E = 200 GPa, steel density 7,850 kg/m³ and a critical compression target of twice service load. It compares geometry hypotheses, not a detailed frame. End frames are assumed rigid for load sharing; tube ends are treated as pinned for buckling.

| Illustrative load at 0.50 g | A: 7.70 m clear span, wall / stock | B: ideal restraint, wall / stock |
|---|---:|---:|
| Centered resultant (122.6 kN per tube) | 2.86 mm / 407 kg | 1.40 mm / 201 kg |
| 250 mm diagonal resultant offset (215.4 kN on the most loaded tube) | 5.22 mm / 733 kg | 2.50 mm / 357 kg |

For the offset case, the resultant points toward one tube in the transverse plane. With pickup radius r = 0.66 m and offset e = 0.25 m, the symmetric equal-stiffness model gives F/4 × (1 ± 2e/r) on the opposite pair, and F/4 on the other two. Thus the four forces are 215.4, 122.6, 122.6 and 29.7 kN. All four walls are sized to the most loaded member. The offset is a sensitivity, not a measured center of mass. B treats the longer bay as independently pinned with perfect lateral restraint and applies its wall thickness to the full length; it does not estimate ring stiffness. All figures exclude the adapters, ring, ties and reinforcement. Local buckling, eccentricities within joints, load reversal, material allowables, fatigue and actual cabin volume are unverified.

**Next decision:** keep A as the reference for blockout, not as the selected flight frame. Lay out a service route and a real aft adapter before adding film detail. Then estimate masses and transverse centers on both sides of the cut (including full and depleted scenarios) and check how the receiving ring and adapters transfer load in acceleration and braking. The separate R0-to-Layout-A pickup and aft thrust-frame joint are outside this cutaway.

The [aft transfer dry-fit](aft-transfer.md) follows up with a tapered transition behind the cabin neck, a replacement service route and a first shadow check.

## Reproduce the review

Run from the root of the repository with Blender 4.3 and Pillow. The command creates a new review file and does not save over the exterior. The review file opens with option B visible; hide the cyan option and unhide the original clipped rib to inspect option A. Set `ORION_FONT_DIR` if DejaVu Sans is installed in a different location.

```sh
blender -b -t 8 --python-exit-code 1 --python tools/build_cabin_bridge.py -- \
  models/exterior/Orion-Exterior.blend /tmp/orion-cabin-bridge
python tools/assemble_cabin_bridge.py /tmp/orion-cabin-bridge
```
