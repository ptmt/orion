# Orion R1: what the cold panels see

This test puts the two candidate cold-panel boxes from the [cryo fin study](cryo-fin-area.md) at the same stations in the actual [R1 Blender scene](../models/integration-r1/Orion-Integration-R1.blend). It uses the geometry that is render-visible, including bare compact D, without reusing the earlier sky factors. A second run unhides the outboard A/B/C alternatives to bracket how much the empty stations affect the result. Those alternatives are not a viable installed coil pack.

Neither box crosses the evaluated hull triangles at nominal dimensions or with a 100 mm box expansion in the tested snapshots. This is a geometric envelope test, not a practical mount, routing or strength model. The two outward faces get credit for thermal rejection; the inward faces are checked for heat uptake and counted separately.

## Three distinct states, same 4.05 kW comparison load

| Case | Wider pair, 18.60 m² | Longer pair, 18.98 m² |
|---|---:|---:|
| Deep sky, drive off: outward radiation at 275 K | 5.428 kW | 5.539 kW |
| Hot drive test: subtract direct net pickup from broad hot faces | 5.415 kW | 5.521 kW |
| 400 km parking, Earth infrared only, nadir in panel plane along +Y | 4.271 kW | 4.358 kW |
| Same parking test with old A/B/C visible | 4.130 kW | 4.235 kW |

The wider pair's inward faces see roughly **13–16 W of direct net exchange** with the segmented hot faces in the two quadratures at 1253 K, versus **5.82 kW** for the same face placement with the hull occluders removed. The longer pair sees **18–19 W** versus **7.24 kW**. The structure in the R1 scene blocks most of those direct paths. This does **not** close the cold loop: the hull that blocks radiation can also absorb and re-emit it. Pipe/header temperatures, the cold-panel backside treatment, heat conduction, reflections, fitted D services and the next A/B/C package still need a coupled model. A dedicated baffle is not yet justified by the broad-face result alone.

In the parking test, **Earth IR takes 1.16 kW** from the wider pair's direct rejection budget before albedo and direct Sun. With the visible R1 mesh that leaves 221 W against the same 4.05 kW test load; the legacy-coil comparison leaves only 80 W. Use the same arbitrary load solely to compare states: actual parked coil power, Earth/Sun attitude and cold-loop turndown are not set. Keep the existing departure animatic's orbital shot pre-burn, as documented; this does not certify even a particular parking attitude.

## Method and limits

- Each cold face uses 260,000 cosine-weighted rays to classify first hits. The targeted plate integration uses two deterministic midpoint grids and the actual seams from the 64-tile render. The brackets above are two-sampling results, not formal error bounds. Emissivity and infrared absorptivity are both held at 0.90. No credit for photons reflected to space. A direct hardware first hit is counted but assigned no heat without its temperature and area model.
- The Earth disk radius at 400 km is `asin(6371/6771)`. Count only outward directions that would have hit sky and are inside the disk. Use diffuse 240 W/m² as a longwave control from [NASA's Earth energy budget](https://science.nasa.gov/earth/earth-observatory/climate-and-earths-energy-budget/), not unit solar irradiance or an orbit environment map. No reflected sunlight, direct sunlight or Earth heating of other hardware is modeled.
- The prior [cryocooler report](cryo-fin-area.md) used earlier hardware and yielded 4.28/4.53 kW of direct rejection. Those are not installed R1 results; even the legacy A/B/C toggle does not restore all the older geometry. Recompute the same three cases after joining the inboard cold-panel supports and D services. Keep the wider pair first for fit, with the longer pair as a control.

[Visible R1 data](evidence/r1-cold-view/result.json) · [Legacy coil visibility control](evidence/r1-cold-view/legacy-abc.json)

```sh
blender -b models/integration-r1/Orion-Integration-R1.blend --python-exit-code 1 \
  --python tools/check_r1_cold_view.py -- /tmp/orion-r1-cold.json
blender -b models/integration-r1/Orion-Integration-R1.blend --python-exit-code 1 \
  --python tools/check_r1_cold_view.py -- /tmp/orion-r1-legacy.json --legacy-abc
```
