# Orion R5: evaluated reserve-pod screen

**Decision: do not put the braking reserve between the current R5 radiator fins.** In this screen, a candidate can clear the visible geometry and have enough nominal volume, but it blocks too much sky. All installed candidates also fail at least the trapped-liquid isolation case. Dense working mass and autonomous arrival remain the baseline directions; no hardware is selected.

![Aft-bay section and direct-sky rejection comparison](r5-reserve-pods.svg)

## Controlled comparison

The check opens the verified R1 integration Blender source (Git blob `f22ccbe93ccaafd8502e1d7ca8997abe69965730`) and assembles the checked R5 visible geometry: 5 m nose disk, existing cargo and warm proxies, eight 730 m² total hot blades, fore housing offset, and the same hot view method as the R5 layout. Capsules are placed in alternate fin sectors as in the [analytical seed](r5-propellant-budget.md#protected-braking-reserve-an-analytic-ceiling-not-a-fit). The control recovers 38.21 MW and 18.06 MW guarded one-bank rejection with no pods. Opaque pods stay in geometry empty or full.

Capsule surfaces did not intersect any of the checked visible hull, plate, inner-header or outer-rail surfaces, including after a 50 mm inflation. Clearance is a sampled shadow distance at 1° after that inflation; compare against the separate 100 mm shadow allowance. The unshrunk full-size option fails that allowance. The test does not check unmodeled feeds and mounts, interiors, structural joints, invisible hardware, dust transport or survivability.

| Option | Net working volume, m³ | All fins direct sky, MW | Weak bank after 5% debit, MW | 1° clearance with 50 mm inflated envelope, mm | One cell contents lost, capacity margin, m³ | One cell trapped full, capacity margin, m³ |
|---|---:|---:|---:|---:|---:|---:|
| control | 0.0 | 38.21 | 18.06 | — | — | — |
| full nominal | 276.9 | 24.85 | 11.80 | 68 | 28.9 | -81.1 |
| full with radial allowance | 249.2 | 25.61 | 12.16 | 118 | 8.2 | -90.9 |
| two opposite | 124.6 | 31.76 | 15.05 | 118 | -116.5 | -215.5 |
| four short/fore | 147.5 | 30.84 | 14.62 | 291 | -68.1 | -126.8 |
| four short/aft | 147.5 | 30.25 | 14.33 | 118 | -68.1 | -126.8 |
| four medium/fore | 198.9 | 28.23 | 13.40 | 204 | -29.6 | -108.6 |
| four medium/aft | 198.9 | 27.78 | 13.18 | 118 | -29.6 | -108.6 |

The departure jet reference here is **125.15 TW**; at braking onset it is **53.57 TW** for 0.65c physical exhaust, 0.50c cruise, 0.10 g and the hypothetical 50% conversion. For a comparison only, apply the legacy 5 MW base load and 0.25 ppm of *jet kinetic power*: 36.29 MW on departure, 18.39 MW at brake onset. The actual extra non-jet source power, heat absorption, radiator reradiation, fluid lines and crew dose are not modeled. No pod option passes the all-fins departure screen; even the clean control slightly misses the guarded one-bank brake screen under this diagnostic. The finite coarse/fine sampling pairs differ by at most 0.48 MW in total rejection; this is a repeatability check, not an uncertainty bound. The pod failures dwarf that sampling difference.

## What to try instead

Keep the hot bay clear and compare longitudinally separate protected tank bays, or change the hull/thermal topology instead of filling the space between fins. In the unchanged ship, the 20 m fore option fits 199 m³ nominally but reduces rejection to 28.23 MW and cannot provide the nominal reserve after one cell loss. The four guarded full cells have a small optimistic margin after liquid escapes (about 8 m³ before additional retained mass), but are short by 91 m³ if the isolated cell remains full. A viable branch needs real volume after tanks and structure, independent delivery paths, and an isolated-cell budget that still stops the ship. These cases are not a recommendation to vent or discard a tank.

Reproduction: [Blender probe](../tools/check_r5_reserve_pods.py), [raw output](evidence/r5-reserve-pods/summary.json). The editable hull and README hero were left unchanged.
