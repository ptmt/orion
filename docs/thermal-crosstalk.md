# How much propulsion heat reaches Orion's habitat?

**Test the feed-line jackets first.** In the 115 m ship the modeled supply corridors pass through the narrow gap between the pressure-shell envelope and the warm cylinder. The four active 15 m sections have about 38 m² of exposed envelope. Around 97.3% of the infrared power they export reaches the shell or warm panel. The aft fins are much farther away, with two sets of tanks between them and the habitat.

The calculation estimates **additional heat delivered to the habitat exterior and its cooling system**. The temperature of the pipes, the actual exposed area, and how much heat crosses the pressure wall into occupied rooms are unknown. The results describe trial operating conditions. They do not establish cabin temperature or crew safety.

## Where the heat goes

Use the [selected mission](mission-study.md#energy-cooling-and-frame) with 0.12 ppm deposition, one active opposing pair of bow outlets during braking, 800 K outlet housings and 400 K outer feed surfaces. Both have assumed infrared emissivity 0.8. The baseline uses local diffuse reradiation. All powers below are kW.

| Phase | Fin radiation | Feed radiation | Housing radiation | Conduction | Propulsion reaching habitat | Warm capacity left |
|---|---:|---:|---:|---:|---:|---:|
| Departure, eight fins | 3.92 | — | — | 0.43 | **4.35** | 124.57 |
| Brake onset, eight fins | 2.11 | 30.43 | 0.98 | 1.11 | **34.64** | 87.43 |
| Brake onset, three fins | 1.86 | 30.43 | 0.98 | 1.11 | **34.40** | 87.71 |
| Just before cutoff, three fins | 0.90 | 30.43 | 0.98 | 1.11 | **33.43** | 83.95 |

At departure about **0.0062%** of the 69.56 MW propulsion deposit reaches the habitat. Only one of two million rays hit it directly. Most arrivals followed other surfaces. At three-fin brake onset **0.092%** of 37.49 MW reaches the habitat. Of the 34.40 kW, 17.82 kW hits warm hardware, 15.46 kW hits the shell envelope and fittings, and 1.11 kW arrives by conduction. About 30.81 kW of the infrared component arrives directly. The difference between eight and three fins is small compared with sampling and material uncertainty.

Warm capacity left includes wear, 48.31 kW repair duty and the small additional coupling from the 5 MW base load and trial bow heating. It assumes every watt caught by the habitat must be removed by its warm loop. The original [radiator trade](radiator-research.md) used the full 74.56 MW departure hot load for its 0.173% break-even comparison.

## What to change

| Three-fin brake onset, single change from trial unless specified | Propulsion to habitat, kW | Warm capacity left, kW |
|---|---:|---:|
| Hold outer feed surfaces at 320 K | 10.2 | +111.9 |
| Keep 400 K feeds, reduce effective structural conductance tenfold | 33.4 | +88.7 |
| Keep 400 K feeds, raise housings to 1200 K | 39.0 | +83.1 |
| Allow 600 K feeds | 201.0 | **−78.8** |
| Same 600 K feeds with effective emissivity 0.05 | 16.3 | +105.8 |

1. **Keep the four corridors cool.** Test an insulated, low-emissivity outer jacket and a heat intercept outside the occupied section. Measure jacket temperature, infrared emission and conductive leakage at clamps, valves and penetrations together. Cooling the surface to 320 K is a target to test. No refrigeration power or heat sink has been sized for it. Keep any hot return outside this annulus.
2. **Check the displaced duty.** In the 600 K example the jacket moves about 190 kW back onto the hot loop. The resulting 42.54 MW remains below the [worn three-fin rating](radiator-research.md) of 56.92 MW. Confirm the transport path to the fins and material limits before crediting this option. A coating alone could raise surface temperature if the upstream heat has nowhere else to go.
3. **Measure the tanks before adding a baffle.** Allowing each individual tank to spread heat across its entire skin raises departure coupling from 4.35 to 17.01 kW and three-fin braking from 34.40 to 40.96 kW. These are alternate transport assumptions, not bounds. Instrument tank ends and supports in the next thermal model. A baffle between the aft fins and tanks would have little direct habitat flux to intercept and could reduce sky view.

At feed emissivity 0.8 the baseline runs out of warm capacity near **532 K** at three-fin brake onset and **529 K** before cutoff. With the experimental [winding wrap](habitat-magnets.md), corresponding thresholds drop to **514 K** and **510 K** because the warm cylinder loses sky and controls consume power. These are zero-reserve crossings. The wrapped case also intercepts about 0.47 kW on winding envelopes at brake onset. That is incident power on the exterior. No fraction reaching the cold conductor is established. The winding trial reuses the enclosed feed measurement and tracks winding hits separately from warm duty.

## How to reproduce and interpret the calculation

Run from the repository root. The saved counts allow the second step to run without Blender.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/probe_thermal_crosstalk.py -- 2000000 docs/evidence/mission/thermal-paths.json
python3 tools/thermal_crosstalk.py
python3 -m unittest tools.test_thermal_crosstalk
```

- The [geometry probe](../tools/probe_thermal_crosstalk.py) uses the integrated guarded mission mesh and a second pass with wrap windings. It samples both broad faces by area times the fourth power of the 1300–1250 K profile, using cosine-weighted directions. It selects the weaker alternating bank after losing its strongest member. Inactive blades remain passive obstructions. First-hop sky fractions near 45% reproduce the mission sky check. A fin hit on another active fin returns energy to the source. Normalize by paths leaving that source to avoid counting the same power twice. The direct-sky capacity screen remains unchanged.
- At each passive hit launch a diffuse ray from that point. The mixed case instead samples a fresh uniform location on that same guarded capsule. Stop at space, an active emitter, the habitat fittings envelope, rails, warm hardware or a winding. Fully absorb at receivers. Local diffuse reemission is a steady incremental approximation without storage, directional reflection or a solved surface temperature field.
- [Ray counts](evidence/mission/thermal-paths.json) include 2 million paths per fin case and 400,000 per housing or feed case. The baseline aft warm fraction is 56 per million net paths, with a 95% Wilson sampling interval of 43–73 per million. For mixed cells it is 238 per million, interval 210–270. Paths unfinished after 512 interactions are reported separately. Assigning every unfinished watt to the warm loop would consume another 10.51 kW at departure and 6.91 kW at three-fin brake onset. This stress test addresses truncation only.
- The [power calculation](../tools/thermal_crosstalk.py) uses incremental emission `εσA(T⁴ − 285⁴)` on the two housing backs and sides and four 0.10 m radius guard cylinders at x = 21–36 m. The feed cases describe the two source and two fluid routes at 30° and 210°. Their real pipe diameters, temperatures, insulation and even whether they heat up in use remain open. A surface at 285 K adds zero power in this comparison. The model subtracts net exported power and conduction from the propulsion deposit before assigning the remainder to the fins. All [scenario output](evidence/mission/thermal-crosstalk.json) is in kW except `feed_limit_K`. Direct IR and panel IR are overlapping breakdowns of the propulsion total.
- Conduction uses `kA/L` with trial k = 150 W/(m K), a 10 mm stepped aft spine from x = 81.15 to 40.8 m at a deliberately hot 1300 K boundary, and four 18 mm wall fore supports ending at an assumed 285 K sink. This gives 0.42 and 1.34 W/K respectively. No joint, fastener, coolant advection or parallel service path has been characterized.
- Neither the distribution of drive deposition nor the return route from the forward engines to aft radiators is demonstrated. Excluded sources include direct exhaust and converter radiation, separate aft engine skin emission, feed sections outside the sleeve, coolant leaks and transients. A previously unmodeled 0.23% of the braking deposit reaching the habitat directly would use roughly the entire remaining 88 kW. The next measurement should close those paths before reducing warm area.
