# Orion Habitat H0: Blender room and access study

![Blender cutaway of six habitat bays, four crew scale figures, offset passage and the orange spine keep-out](evidence/habitat-h0/Orion-Habitat-H0.webp)

**Read this as a packaging cutaway, not a room layout release.** Four people and the Ø12 × 22 m film reference stay fixed. The dark lower shell matches the authored taper; the six barrel bays inherit the 3 m pitch and x=20.5–38.5 m stations. The tapered shape encloses about 2,248 m³ gross versus ~2,488 m³ for a straight bounding cylinder. Neither is usable volume. The flat staging surfaces and upright scale figures show where objects fit on the drawing; they do not choose a floor direction in flight.

## What it caught

The [orbital generator](../tools/film_hull.py) draws a solid axial rod, radius 0.78 m, from x=10.9 to 67.4 m. It crosses the Ø12 m habitat and the center of the illustrated forward hatch. The orange rod is shown clipped to the cutaway; toggle **01 - Toggle film spine keep-out** in the Blender Outliner to inspect what it occupies. The 0.88 m face radius of the decorative forward hatch does not establish a clear opening. The hangar branch doesn't draw the rod.

The blue offset passage stays 1.22 m clear laterally of that proxy in the straight barrel on the staging plane (guide width 1.24 m). It cannot be counted as a through-route: neither end is fitted and the forward port throat remains blocked in the authored geometry. The orange floor marker by the equipment rack is reserved space for a withdrawal trial, not a checked swept path. Compare a load path through perimeter rings or one with an offset transfer interface before claiming an entrance or deleting the structural keep-out. Charge the corresponding frame mass in the [outer-hull iteration](r5-habitat-hull-screen.md).

## What is shown and what comes next

The six bays show flight stations; four private berths; galley and four table restraints; medical/shelter placeholder; service bench and equipment rack; and bulk stores. Exercise, hygiene, actual stores and spares, and room-by-room circulation still need measured envelopes. Pressure doors, deck orientation and both end connections are open. Next cutaway should check passage between transverse decks and realistic rack-removal geometry, then make an eye-level galley shot. Compare crew and equipment orientation under departure, coast and both candidate braking attitudes rather than assuming an ordinary floor.

## Reproduce the editable scene

```sh
blender -b -t 4 --python-exit-code 1 \
  -P tools/render_habitat_cutaway.py -- /tmp/orion-habitat
```

Open the [editable H0 scene](../models/habitat-h0/Orion-Habitat-H0.blend), or regenerate it from the script above. Verified with Blender 4.3.2 (CPU): the script makes an editable `Orion-Habitat-H0.blend`, full-resolution PNG and a dimensional JSON sidecar. It starts clean; no external scene, font or texture is needed. The exterior film generator and its stills are unchanged.
