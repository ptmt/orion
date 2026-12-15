# Orion: first mass and stowage ledger

Use the [0.10 g continuous mission as a working case](design-gates.md), with the 0.50 g burns and long coast as a matched-clock comparison. Both take 12.78 years onboard. Ten crew is a scenario, not a selected complement. No subtotal below is a vehicle dry or wet mass.

## Fixed geometry, variable inventory

The [Layout A builder](../tools/build_systems_layout.py#L87-L105) gives **175.57 m³ gross exterior envelope** for the protected bay, x = 18.5–26.2 m. This is the sum of the conical frusta between adjacent profile rings, ignoring bevels: `π Δx (r1² + r1 r2 + r2²) / 3`. Usable volume is smaller after the pressure shell, floor, structure, service spine, access and equipment.

For ten people over 12.78 onboard Julian years (about 46,678 person-days), [NASA BVAD Table 4-47](https://ntrs.nasa.gov/api/citations/20210024855/downloads/BVAD_2.15.22-final.pdf#page=123) gives these two separate inventory **references**:

| Reference, loaded at departure | Mass | Volume | Consequence for Layout A |
|---|---:|---:|---|
| Dry food only, 0.67 kg/person-day | 31.3 t | Not specified by this reference | Does not include storage, water or other life support |
| Historical ISS as-shipped packaged food, 1.83–2.39 kg and 4.72–6.304 L/person-day | 85.4–111.6 t | 220–294 m³ | 1.25–1.68 times the entire gross bay, before crew or access |

The two rows are alternatives, not additive. The dry figure is not a physiological minimum or a complete system. Packing all the historical packaged food in the current bay fails on volume even if the whole bay were empty. [NASA's food development target](https://www.nasa.gov/directorates/esdmd/hhp/space-food-systems/) discusses up to five years; it does not demonstrate a 12.78-year shelf life. Keep two branches open: a separate protected cargo envelope with explicit preservation assumptions, or a separately budgeted production loop with power, spares and contingency stores. Neither is selected.

For the **nose screen**, full coverage of the Ø8.2 m reference disk is 52.81 m². Its mass changes by **0.528 t for each 1 g/cm²** of areal mass before the frame, cooling or secondary shield. Test columns of 10 / 20 / 40 g/cm² give 5.28 / 10.56 / 21.12 t. They are mass sensitivities, **not shielding requirements**. Do not assign solid material density to the Blender envelope. Keep aft protection and coil/cryogenic mass separate and unresolved.

## Mass snapshots

| Entry | Departure | Brake onset | Conditional arrival |
|---|---|---|---|
| Passive shield, structure and pressure shell | Retained, with shield column as sensitivity; no actual shell mass yet | Same baseline; no modeled wear credit | Same baseline pending a material-response model |
| Habitat and service hardware | Cabin, life support, storage racks and spares separately; mass open | Retain hardware; track replacements and their location | Retain hardware; count used spares in the appropriate state |
| Food stock, water and waste | Load initial stock and any separately loaded water with distinct locations; do not double count water already in packaged food | Stock declines; account for its transfer to retained water, gases and waste | Keep reserve stock and retained products; subtract only accounted material that actually left the ship |
| Drive dry hardware, propellant and radiator subsystem | Dry drive open; propellant separate from mission stores; radiator counted as carried mass | Less propellant; dry drive and radiator retained | Arrival reserve if assumed; dry drive and radiator retained |

For the ideal constant-exhaust, no-jettison comparison, if non-propulsive material is retained, changing its inventory category does **not** make the spacecraft lighter. With symmetric rapidity expenditure, at departure, brake onset and conditional arrival the ideal total mass is respectively `R M_arr`, `sqrt(R) M_arr` and `M_arr`, where `R = 13.99` for continuous thrust or `4.12` for the coast case. In the latter, mass stays constant during coast under this assumption. For center of mass, record locations separately and recompute `Σ(mx)/Σm` per snapshot; Layout A does not give a pantry or waste-tank location yet. Do not use any of these ratios to erase consumed stock or to model actual non-propulsive losses.

## Feed the retained subtotal back into the thermal comparison

Even if the **only** retained non-radiator mass were the ten-person dry-food reference and a diagnostic 10 g/cm² nose screen, the subtotal would be **36.6 t**. In the [same optimistic 1 ppm, 1200 K test](radiator-mass-closure.md), including the carried mass of the radiator itself, that subtotal calls for **425 m²** emitting area with continuous thrust or **663 m²** with the coast profile. The historical packaged reference plus the same test screen would instead call for **1,055–1,359 m²** or **1,644–2,118 m²**, respectively. These are isolated contributions to the comparison, not complete system sizes. None includes the actual hab, frame, drive, aft shield or magnet mass. The current 141.57 m² wing is the unchanged visual reference.

**Next drawing:** put a labeled cargo volume separate from usable cabin space, keep both shielding and weightless access visible, and do not freeze the drive or radiators before assigning non-overlapping mass entries. No crew count, food technology, protective column or Blender geometry is selected here.
