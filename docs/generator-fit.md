# Twin generators behind the bow shield

**Reserve two opposing bays 10 m aft of the bow face.** Each holds a fictional 100 kW antimatter generator with its own coolant circuits, radiator panels and electrical feeder. Either unit has the nominal capacity to supply the [66.55 kW overlap case](electrical.md#operating-cases). Both units attach to the same forward spine. A single event in this region could still disable both.

[![Full ship and matched views of the forward bays with and without radiator panels](evidence/mission/generator-layout.png)](evidence/mission/generator-layout.png)

[Editable Blender scene](../models/current/Orion-Power.blend) · [Full profile](evidence/mission/generator-profile.png) · [Radiators](evidence/mission/generator-banks.png) · [Panels hidden](evidence/mission/generator-modules.png) · [Measurements](evidence/mission/generator-fit.json)

In the new scene, each generator collection contains the plant and feeders, cooling circuits and radiator panels. Toggle the two **Radiator panels** collections to inspect the modules. Green identifies A, violet identifies B and the paler panels cool the electronics. The colors identify equipment, independently of its temperature. The existing [ship scene](../models/current/Orion.blend) and reference flight remain unchanged.

## Why forward?

Blender 5.2.2 loaded the 115 m ship at one metre per Blender unit. Stations increase aft from the bow face. Angles run from +Y toward +Z about the X axis. All candidate module centers lie 5.25 m off axis.

| Module station and angle | Geometric result | Direct views of hot propulsion fins |
|---|---|---:|
| 10 m, 75° and 255° | Both clear, 10.5 m apart | 0 of 8,192 rays per site |
| 61 m, 75° | Intersects tanks, cartridge bay and feed hardware | Omitted |
| 91 m, 12.5° | Fits between fins | 86.3% |
| 102 m, 192.5° | Fits between fins | 85.4% |

The [generator trade](generator-trade.md) proposed an aft site. A bare module fits there, but the adjacent propulsion fins dominate its side views. Each diagnostic casts 4,096 cosine-weighted rays from each of two tangential side points on the cylinder. This measures first contacts only. A complete heat balance needs the operating temperatures, surface finishes and heat conducted through mounts. The forward sites still need checks against the brake outlets and bow shield.

## Installation

- **Modules.** Two Ø2 × 3 m cylinders span x = 8.50–11.50 m. Each has two attachment points on the axial structure and its own feeder to x = 18.10 m, just before the protected habitat volume. The feeders diverge from the module axes to cross between winding runs. Terminations inside the pressure shell remain open.
- **Coolant routes.** Each generator feeds a main manifold at x = 9.55 m and a separate electronics manifold at x = 10.45 m. The 150 mm diameter jackets reserve space for both directions of flow. The manifolds stop at their own bank boundaries. All 118 new meshes connect to their respective plant through modeled surface contacts, with no contact between the two assemblies.
- **Radiator banks.** Center twenty flat panels at x = 10.65 m and radius 9.12 m. Each is 60 mm thick. Per bank, eight 5.6 × 2 m panels span x = 7.85–13.45 m and two 6.8 × 2 m electronics panels span 7.25–14.05 m. Leave the two opposite robot exits clear.

The [probe](../tools/probe_generators.py) checks world-space meshes from the current file, replacing the interior detail with a crew keep-out volume. It adds guarded tanks, fore plumes, a deflector reservation, brake lines, robot locks, guides, local cameras and both 1.2 m square exit sweeps. It checks surface intersections and containment with 50 mm added to the new envelopes, allowing attachment points and joints within each circuit. The 1° projected shadow leaves **89 mm** beyond the separate 150 mm allowance on the padded geometry. This is a geometric margin only.

The new hardware leaves at least 1.09 m beyond the 0.40 m [robot route radius](robot-routes.md) and crosses none of the 184 recorded service sightlines. The existing winding obstruction remains a separate issue. The two lock reservations and other guard meshes are computational checks and do not appear in the rendered ship. Access for servicing the generators themselves still needs a route.

## Cooling after a failure

Check either generator alone at full output, with 7.5% radiator degradation at year 15. Remove the two best main panels and the better electronics panel from the available capacity. Keep all failed hardware in the scene as obstructions.

| Surviving equipment in one bank | Required | A capacity | B capacity |
|---|---:|---:|---:|
| Six original 4.2 m panels at 400 K, outward faces | 61.67 kW | 52.53 kW | 52.53 kW |
| Six revised 5.6 m panels at 400 K, outward faces | 61.67 kW | 70.02 kW | 70.03 kW |
| One 6.8 m electronics panel at 320 K, outward face | 5.00 kW | 5.25 kW | 5.25 kW |

The original strips would pass if both faces contributed freely to space. Only about 25–30% of the revised inner-face samples see open sky. The longer strips let us exclude inward emission from useful capacity. Protect the back surfaces and verify heat absorbed from other equipment. **The tightest margin is 0.25 kW on electronics cooling.**

The trial casts 8,192 cosine-weighted rays per face from a grid of 32 points. Reducing the sample to 2,048 rays changes surviving main capacity by less than 0.03 kW per bank. Use the [trade study](generator-trade.md#why-the-cooling-systems-differ) flux law with each measured sky fraction. No outward sample hit a propulsion fin. The habitat cylinder's direct view changes from 91.03% to 90.94%. The existing hot-fin sampler shows no change at its resolution.

## Next checks

The larger panels change mass and trim. At the previous 5 kg/m² of two-sided main radiator area, each main loop rises from 672 to 896 kg. The two plants would total **7.16 t** with that change alone. Reprice the electronics panels, supports, wiring, plumbing and shielding before using this in flight. Preserve separate cartridge supplies, controllers and startup storage. Check heat rejection during load changes and place the electrical dump hardware. The current model reserves neither dump radiators nor storage outside the module envelopes.

Before freezing the location, compare crew exposure from the two sources, check the common spine under thrust and test a bow impact, coolant leak, loss of a source and restart with the other plant isolated. Keep a separated aft alternative with thermal shielding if the bow cannot support independent operation.

## Reproduce

Run from the root with Blender 5.2, Python 3.11 and Pillow. The probe reads the original ship. The renderer writes a separate power scene and three stills.

```sh
blender -b models/current/Orion.blend -t 6 --python-exit-code 1 -P tools/probe_generators.py
blender -b models/current/Orion.blend -t 6 --python-exit-code 1 -P tools/render_generators.py
python3 tools/generator_sheet.py
python3 -m unittest tools.test_generator_fit
```
