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

**Follow-up:** the [tandem fit and parking trial](robot-tow.md) keeps the route, adds off-ring recovery space, and rejects closing the nominal bay around an aligned pair. Fit actual capture hardware and independently routed supports before detailing rails.

## Reproduce

```sh
blender -b --python-exit-code 1 -P tools/probe_robot_routes.py
python3 tools/draw_robot_routes.py
python3 -m unittest discover -s tools -p 'test_robot_routes.py'
```

The check ran in Blender 4.3.2 and does not change the selected hardware, engine or mission. The figure is vector artwork drawn from the geometric study, not a Blender beauty render.
