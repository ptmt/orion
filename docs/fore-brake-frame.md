# Orion: fore brake frame routing

![Blender view of the proposed outboard load route and cutaway showing the rejected direct line](evidence/fore-brake-frame/Orion-Fore-Brake-Frame.webp)

**Keep the brake outlets at x = 2.25 m, but rotate the pairs 15° around the ship.** Keep the aft part of the path outside the secondary shield reserve and reach the fore rails from the outboard side. The exterior scene is unchanged. This is a geometric envelope, not a designed thrust frame.

## Corrected clearance check

The [original Blender fit](brake-fit.md) evaluated only mesh objects. Here the archive's visible curves, surfaces, and text are also converted to evaluated triangles before testing. The 45°/225° and 135°/315° housings overlap their common load rails, which are curves in the film model. Their plume envelopes still clear. Rotating both pairs to **30°/210° and 120°/300°** clears the four housing proxies and guarded plume envelopes against all 583 evaluated objects. All 3,201 aperture rays per outlet are intercepted by the nose absorber in the same 0°/1° sample. The four-outlet arrangement is a packaging study, not verified independent propulsion.

## Two routes to the fore rails

- **Reject the straight line.** The line from the rear of each proxy housing to the x = 11.6 m rail entrance crosses the secondary shield reserve. Do not rely on a new hole in that shield or attach the thrust structure to the removable nose sectors.
- **Carry the staged path as an envelope.** A radius-80 mm geometry probe moves inboard just behind the housing, follows the existing clear middle route, then swings around the reserved secondary shield at radius 2.65 m. It returns to the matching fore longeron at x = 13.00 m. Each segment has no detected clash except the intended last-segment contact with its rail. This is not a continuous clearance guarantee, and the 80 mm is an envelope radius, not a wall thickness or a claim that one bent tube can carry the load.

At 0.50 g on **one balanced pair**, each mount transmits 2.45 kN/t aft and 1.72 kN/t inward, normalized by instantaneous whole-ship mass. Transferring that force to the proposed local rail point has an equivalent moment of about **12.8 kN·m/t per mount** (moment of the thrust force about the rail point). Opposite outlets cancel the transverse force and global moment for the balanced case, not these local reactions. Use a braced pickup across frame nodes, not a pin at x = 13.00 m. A real joint needs a finite contact area, bending and buckling checks, and a path through the interrupted cabin rails. No verified thrust transfer or one-outlet dynamics are implied.

[Full geometry flags and forces](evidence/fore-brake-frame/frame-fit.json).

## Compare one and two frame bays

The x = 13.00 m route ends 325 mm ahead of the first pickup considered here. Transfer it to the cross-member at **x = 13.325 m** and compare an aft pickup one bay away (x = 15.050 m) or two bays away (x = 16.775 m). At 0.50 g on one balanced pair, the 30° outlet feeding the 45° rail applies F = (+2.452, −1.487, −0.858) kN/t. Referred to the new forward pickup, M = (−0.631, −7.432, +11.071) kN·m/t. Units are per tonne of current whole-ship mass.

| Pickup spacing | Forward transverse, two collinear nodes | Aft transverse | Forward transverse with torsion closure |
|---|---:|---:|---:|
| One bay, 1.725 m | 9.44 kN/t | 7.73 kN/t | 9.62 kN/t |
| Two bays, 3.450 m | 5.58 kN/t | 3.86 kN/t | 5.75 kN/t |

For the two-node equivalent, the aft transverse vector is `(Mz/L, −My/L)`; the forward node takes the remaining force. That model does not react `Mx`. For one complete **static equivalent**, add a third contact on the forward cross-member, 2.008 m toward −y at the same x and z. An upward 0.314 kN/t force there and a downward 0.314 kN/t at the forward rail close the local torsion. The table puts the 2.452 kN/t axial force at the forward node for bookkeeping; the real split depends on stiffness and joint details. Checking both sides about a common datum recovers zero net moment in the symmetric pair. That does not remove either mount's local torsion.

**Blender branch probes.** From (x, r) = (11.8 m, 2.65 m), test radius-80 mm cylindrical proxies on all four rail azimuths. A direct run to each pickup and a late turn-in via (x_node − 0.35 m, 2.65 m) both reach the same node area. For the late turn-in, no envelope hits were detected on the outer segments; the last segments overlap the target longeron, its two frame cross-members and adjacent diagonals. The branches start aft of the reserved shield extent; the earliest possible x on the capsule envelopes is 11.72 m. Treat the node overlaps as space for a designed junction, **not** authorized interpenetration. This is a fixed-hull probe, not a simultaneous joint, containment guarantee, or proof that the third contact can carry load.

Use the **two-bay pickup** for the next structural mock-up: it reduces the peak idealized transverse nodal load by about 40% after torsion closure. That does not size the members, establish a lighter structure, or account for buckling and stiffness across the longer span. Design the junction around the existing diagonals and verify the torsion path and cabin connection before changing the film geometry.

## Reproduce

```sh
out=/tmp/orion-fore-brake-frame
blender -b models/exterior/Orion-Exterior.blend -t 6 --python-exit-code 1 \
  --python tools/render_brake_frame.py -- "$out"
repo="$PWD"
(cd "$out" && python3 "$repo/tools/assemble_brake_frame.py")
```

The check uses the complete evaluated scene. Only the cutaway render hides equipment; the script never saves over the source Blender file.
