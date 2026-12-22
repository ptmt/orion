# Orion · Recovery parking and lock depth

**Reserve a 2.20 m aft parking spur at P and Q for the selected tow pair.** The [tow sweep](robot-routes.md#tow-through-the-bends) selects 1.30 m along-route spacing. Keep the near-axis locks and the radius-8 m service route, and treat the current lock as a **single-unit** recovery bay. The test is for close-range maintenance robots, not the proposed low-speed external scout system. No new scout allowance, flight-protection credit, hardware selection, or change to the hero scene follows from it.

## Depth for the selected pair

| Pair | Spur depth | Rear robot to a passing robot, after both guards |
|---|---:|---:|
| Fixed 0.70 m coupler | 1.60 m | +100 mm |
| Selected 1.30 m spacing | 1.60 m | −500 mm |
| Selected 1.30 m spacing | 2.20 m | +100 mm |

All four sampled approaches clear the mesh and lock guides at 2.20 m. This is a geometry check without mounts, capture or loads. The [recovery load study](robot-routes.md#recovery-loads-under-thrust) rejects a single-anchor tow at the square turn, so the disabled robot still needs a powered carriage.

## Fixed 0.70 m coupler trial

This earlier trial keeps the centers 0.70 m apart. Their 0.10 m guards overlap by 100 mm, which the tow sweep does not allow. Its scene also omits the lock guides. Use it for the ring blockage and lock depth results, and the tow sweep for pair spacing.

Use separate 0.60 m diameter tow and disabled-body proxies, each with a 0.10 m radial guard, 0.70 m center-to-center distance, and a 0.05 m radius coupler plus 0.10 m guard. The bodies lie on the previously measured polygonal centerline. The coupler follows the straight chord between them; it can cut a corner instead of following the centerline. This trial does not use a larger bounding sphere around the entire tandem.

Sweep the two nose-side approaches and both turn directions onto the ring, along a quarter-ring to P or Q and then onto the axial parking spur. On the four paths past the handover, the narrowest sampled body-to-mesh gap **after the guard** is about **0.130 m**, at a barrel winding. The guarded coupling also clears. At 30 mm and 15 mm front-body advance steps the minimum body gap agrees to 0.001 m; this is a sampled fit, not a continuous pose or load certificate. Coupler sampling additionally deducts half the actual spacing along its chord. A real body shape, articulation limits, towing in reverse thrust, capture head, mounts and cables remain open.

## Park off the travel lane

A parked guarded body on P clips both touching arcs and isolates P while Q stays reachable, and vice versa. A 0.60 m axial offset still blocks the test; at 0.85 m both arcs clear the **single** parked body. A **1.60 m aft spur at the same radius** holds the straight 0.70 m pair as well. With centers 1.60 m and 0.90 m aft of the travel plane, the trailing guarded body leaves a further 0.10 m between it and a passing guarded body on the ring. The four sampled approaches onto these spurs clear in the mesh. The spur is a reserved recovery/staging space, not a hold for all eight service targets or an installed rail.

## Mouth and chamber are different gates

In a 1.8 m axial panel, a nominal 0.84 m square opening and two axially sliding halves with 20 mm of travel beyond the edge leave a nominal 40 mm at each end of the plate pocket and 40 mm total opening clearance for a single guarded body. This is a planar geometry check only: seal/guide thickness, latch actuation, capture under load, door deflections and camera views with a craft in the mouth have not been verified.

An aligned tandem needs **1.50 m radial depth** end to end with guard; the present reservation is **1.20 m** and is short by **0.30 m** before internal hardware. This rejects closing the existing bay around the two bodies in that pose, not moving them through the outside corridor. Keep the tow outside for this design trial; transfer one body via its own capture interface before closing, or budget a deeper bay if coupled stowage becomes a requirement. The separate low-speed scout concept does not yet specify capture, stowage, or whether any station is shared.

## Reproduce

```sh
blender -b --python-exit-code 1 -P tools/probe_robot_parking.py
python3 -m unittest discover -s tools -p 'test_robot_parking.py'
```

[Measured samples and parking counterexamples](evidence/mission/robot-parking.json). The original run used Blender 4.3.2. The merged rerun in Blender 5.2.2 matched it exactly. Both run against the current Ø19.5 m integration geometry, not a flight or manipulator simulation.
