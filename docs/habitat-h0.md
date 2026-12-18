# Orion Habitat H0: Blender room and access study

![Blender cutaway of six habitat bays, four crew scale figures, offset passage and the orange spine keep-out](evidence/habitat-h0/Orion-Habitat-H0.webp)

**Read this as a packaging cutaway, not a room layout release.** Four people and the Ø12 × 22 m film reference stay fixed. The dark lower shell matches the authored taper; the six barrel bays inherit the 3 m pitch and x=20.5–38.5 m stations. The tapered shape encloses about 2,248 m³ gross versus ~2,488 m³ for a straight bounding cylinder. Neither is usable volume. The flat staging surfaces and upright scale figures show where objects fit on the drawing; they do not choose a floor direction in flight.

## What it caught

The [orbital generator](../tools/film_hull.py) draws a solid axial rod, radius 0.78 m, from x=10.9 to 67.4 m. It crosses the Ø12 m habitat and the center of the illustrated forward hatch. The orange rod is shown clipped to the cutaway; toggle **01 - Toggle film spine keep-out** in the Blender Outliner to inspect what it occupies. The 0.88 m face radius of the decorative forward hatch does not establish a clear opening. The hangar branch doesn't draw the rod.

The blue offset passage stays 1.22 m clear laterally of that proxy in the straight barrel on the staging plane (guide width 1.24 m). It cannot be counted as a through-route: neither end is fitted and the forward port throat remains blocked in the authored geometry. The orange floor marker by the equipment rack is reserved space for a withdrawal trial, not a checked swept path. Compare a load path through perimeter rings or one with an offset transfer interface before claiming an entrance or deleting the structural keep-out. Charge the corresponding frame mass in the [outer-hull iteration](r5-habitat-hull-screen.md).

## H1 access checks before furnishing

The blue H0 guide and the rooms are on opposite sides of the spine. At the staging surface (`z = −0.87 m`), its lower surface (`z = −0.78 m`) leaves only **90 mm**. Repairing the nose hatch alone would not connect the guide to the rooms.

| Option | Geometric result | Next check |
|---|---|---|
| Outboard aisle on the same side as the rooms | At the straight 5.94 m radius barrel, a 1.24 m × 2.10 m test box spanning `y = +4.31…+5.55 m` and `z = −0.87…+1.23 m` leaves ~95 mm to a circular envelope reduced by an illustrative 160 mm. | Preferred first mock-up. Move the outer berths/partitions, workshop rack, store rows and bay-index props clear of the aisle. Preserve door approaches, aisle-to-room access and removal space. |
| Separate low cross-link | In the straight barrel the same height from `z = −3.05 m` clears the spine by 170 mm. At that height the unlined section spans `y = ±5.10 m`. | This is an empty box only. It needs two transitions through 2.18 m of elevation, plus structure, service clearance and orientation checks; keep as a fallback if the outboard aisle displaces too much storage. |
| Continue either route into the existing nose tip | At `x = 18.5 m` (radius 1.60 m), the staging-level box must be centered at `|y| ≤ 0.403 m` to fit the taper, but at `|y| ≥ 1.40 m` to miss the spine. | Moving the aisle sideways cannot reach the hatch at that station. The load path or the transfer interface must change independently of the barrel routing. |

For the workshop, the existing **0.80 × 1.00 m** rack footprint clears its original footprint after translating **1.14 m** onto the service pad in the simple box check (140 mm between old and new footprints; the adjacent bench does not enter the sweep). An upright 90° turn wholly inside the 1.24 m guide requires **1.281 m** even before handling clearance. Track local withdrawal separately from movement to stores. Test a wider turning pocket or smaller replaceable modules before calling that route serviceable.

The first galley camera can stay on the furnished side with the spine still enabled. A direct view from the H0 blue guide to the table intersects the rod. Use a separate eye-level image and access view; neither substitutes for the other.

## What is shown and what comes next

The six bays show flight stations; four private berths; galley and four table restraints; medical/shelter placeholder; service bench and equipment rack; and bulk stores. Exercise, hygiene, actual stores and spares, and room-by-room circulation still need measured envelopes. Pressure doors, deck orientation and both end connections are open. Next cutaway should check passage between transverse decks and realistic rack-removal geometry, then make an eye-level galley shot. Compare crew and equipment orientation under departure, coast and both candidate braking attitudes rather than assuming an ordinary floor.

## Reproduce the editable scene

```sh
blender -b -t 4 --python-exit-code 1 \
  -P tools/render_habitat_cutaway.py -- /tmp/orion-habitat
```

Open the [editable H0 scene](../models/habitat-h0/Orion-Habitat-H0.blend), or regenerate it from the script above. Verified with Blender 4.3.2 (CPU): the script makes an editable `Orion-Habitat-H0.blend`, full-resolution PNG and a dimensional JSON sidecar. It starts clean; no external scene, font or texture is needed. The exterior film generator and its stills are unchanged.
