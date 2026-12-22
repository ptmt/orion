# Orion · Protected robot service corridors

[Vector layout plate](evidence/mission/robot-routes.svg) · [Measured paths and view counts](evidence/mission/robot-routes.json)

**Keep the two near-axis robot locks at x = 11.8 m.** Use two opposite approach corridors to a circumferential service reservation at x = 30 m, centerline radius 8.00 m, between the barrel winding runs. Reserve this space before adding detailed skin and mounts. The SVG is a projection of the study, not a rails, door, or coat-of-paint specification. The 115 m outline and existing hero Blender file are unchanged.

## Static fit and alternate path

The trial uses a 0.60 m diameter spherical transport envelope plus 0.10 m radial guard, not a finished robot or tow train. The released centerline starts at r = 3.27 m after the lock face at r = 2.65 m. The existing straight exit study covered that mouth region as free space outside the placeholder; it did not model doors, hinges or recovery tools. Each inward approach is 22.93 m from the start of the free-space centerline to the ring; from either nearest lock to P or Q is 35.50 m along the polygonal route. P and Q are handover points in free space, not ports, pressure boundaries or an approach to each of the eight previous habitat maintenance targets.

| Trial result | What it establishes |
|---|---|
| 24 of 63 x/r combinations pass the stated graph rule | There is room to choose a station; x = 30 m is beside the existing habitat inspection band. |
| 0.505 m minimum bounded centerline-to-mesh distance at the ring | A 0.40 m swept radius has **0.105 m** geometric reserve at the nearest barrel winding. |
| 1.192 m minimum centerline shadow reserve along selected edges | At least 0.64 m remains beyond the 0.40 m swept radius and the separate 0.15 m screen allowance. This is a geometric projection, not dose or safe deployment. |
| 8 out of 8 single blockages retain reach to both P and Q | Remove either lock, either approach or any one of four quarter arcs independently. Losing both approaches disconnects both holds. |

The probe casts against the Ø19.5 m integrated study, trial windings, guarded nose/drive envelopes and the two lock boxes. It samples each polygonal centerline segment with spacing ≤60 mm and deducts half the actual spacing from the nearest mesh distance. The circular reservation is represented by 60 chords per quarter. The distance bound is on the tested mesh only, and the graph says nothing about shared power, control, a blocked terminal, craft orientation, actuation, force transfer, simultaneous traffic, or recovering a disabled robot under thrust. Do not equate any of these static results with permission to deploy outside the ship's shield.

## Lock visibility

The existing service cameras, including the rotated habitat trial, give **zero** credited views of the two new capture-face proxy marks. Four package envelopes around each lock (two per bus) restore two available pencil-ray views per bus, about **75 px** for the standard 0.10 m mark. The trial keeps the camera heads outside the 0.40 m route envelope with at least 0.762 m additional sampled reserve. Branch labels prove no separate physical feed: price and place the mounts, independent data and power paths, capture lighting and wider or partially occluded targets.

At the existing per-head assumptions, the eight local heads add **80 kg**, **0.20 kW** electrical and warm load, and **200 Mb/s** carried by each surviving service bus. This would leave an illustrative **1,670 Mb/s** of 5 Gb/s bus headroom before cabling and other additions. These are incremental assumptions, not a revision of the 86-camera flight and service budgets.

## Tow through the bends

**Carry 1.30 m along the route into the next trial.** It is the shortest tested spacing that keeps both guarded robots apart on all four lock-to-hold paths used by the single-blockage study. At 1.00 m the bodies still clear each other, but their guards overlap by 93 mm halfway around the first square turn.

![Blender comparison of guarded robot pairs at the radial-to-axial turn](evidence/mission/robot-tow.png)

The figure shows the exact gap at one pose. The [12 swept cases](evidence/mission/robot-tow.json) give conservative lower bounds over the whole motion. Values below are rounded down to millimetres.

| Along-route spacing | Guard-to-guard margin | Clearance to hardware | Shadow margin |
|---|---:|---:|---:|
| 1.00 m | −153 mm | 57 mm | 612 mm |
| 1.30 m | 59 mm | 56 mm | 612 mm |
| 1.80 m | 412 mm | 56 mm | 611 mm |

Two 100 mm thick side guides extend 550 mm from each closed lock face with a 1 m clear opening. They set the tightest hardware clearance. Both marks retain two views per bus. The sweep includes bounding cubes around the eight local heads and the original route obstacles. It stops with the nearer robot at the released centerline endpoint, 620 mm outside the face. The other robot remains farther out. Transferring both through the door still needs a handover mechanism.

The trial assumes a telescoping link between two equal spherical robots. At 1.30 m spacing the center distance must shorten to 0.919 m at a square bend. The entire connecting chord sweeps a 0.40 m radius capsule. Both centers advance equally along the polygonal route, so every point interpolated between them moves at most the distance advanced. The probe deducts half the sampling interval along the chord and half the motion step from obstacle clearance, and a full motion step from pair separation. Both intervals are at most 60 mm. Shadow margins include the 150 mm screen allowance.

Reversing the motion covers the same volume. This assumes a clear path between the pair and excludes coupling, braking loads, failed drives and traffic. The [parking trial](robot-parking.md) reserves a 2.20 m aft spur at P and Q for this pair and finds the present lock bay too shallow for two robots. Next, fit the door and handover mechanism, route independent supports and services, and test recovery under both thrust directions.

## Recovery loads under thrust

**Reject the single-anchor tow at the square turn.** The [six load cases](evidence/mission/robot-recovery.json) use the installation allowance of 90 kg per robot and the earlier exchange trial’s 200 N anchor allowance. Both robots move toward the lock, 1.30 m apart along the route. Test both signs of 0.10 g ship acceleration with travel acceleration of −0.10, 0 and +0.10 m/s². The force ranges below include all six combinations.

| Position | Force at rescuer attachment |
|---|---:|
| Both on axial straight | 158.5–194.5 N |
| Disabled robot 0.65 m before turn | 181.7–213.8 N |
| 0.30 m before turn | 305.3–381.4 N |
| 0.10 m before turn | 956.9–1,190.7 N |

The rescuer has turned radially inward while the disabled robot still travels axially. Its passive rail supplies only a transverse reaction. For remaining axial distance *d*, the straight telescoping link must transmit axial force *F* and radial force *F* × (1.30 m − *d*) / *d*. The rescuer’s attachment reacts both components in addition to its own load. One thrust direction requires compression. Even an ideal link that can push and pull loses axial leverage as *d* approaches zero. The straight run alone leaves just 5.48 N in the worst case.

**Next trial** — Fit a separately powered carriage to the disabled robot before releasing its brake. With each attachment moving one robot and the link unloaded, peak demand is 97.26 N per attachment on the straight segments. This assumes a stop at each change of direction. It excludes carriage mass, friction, shock, joint moments and any shared support failure. Check pickup, brake release, support independence and door transfer under load before crediting recovery.

## Reproduce

```sh
blender -b --python-exit-code 1 -P tools/probe_robot_routes.py
python3 tools/draw_robot_routes.py
blender -b --python-exit-code 1 -P tools/probe_robot_tow.py
blender -b --python-exit-code 1 -P tools/render_robot_tow.py
blender -b --python-exit-code 1 -P tools/probe_robot_parking.py
python3 tools/robot_recovery.py
python3 -m unittest discover -s tools -p 'test_robot*.py'
```

The static corridor study ran in Blender 4.3.2. The tow sweep and comparison render ran in Blender 5.2.2. The selected hardware, engine and mission remain unchanged.
