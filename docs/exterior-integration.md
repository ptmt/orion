# Orion exterior fit before a detail pass

**Keep the Ø19.5 × 115 m outline for this trial.** Move the habitat camera ring, reserve two uncrewed maintenance modules near the fore axial structure, and leave the forward deflector and hot-fin roots replaceable. This is a geometric and numerical study for the fictional converter, not installed hardware or a new selected baseline.

## Nose and shield inspection

Compare annular occupancy volumes at fixed four-outlet geometry. Axial x is measured aft from the forward face of the screen; the guarded plume starts at x = 6 m. All sizes below are occupancy assumptions, not a magnetic design.

| x span, m | Radius span, m | Guarded plume | Minimum shield views per bus |
|---|---|---|---:|
| 0.42–1.55 | 7.5–9.3 | Clear | 0 |
| 0.42–2.00 | 7.5–9.5 | Clear | 0 |
| 0.42–3.00 | 7.5–9.5 | Four contacts | 0 |
| **1.45–2.00** | **7.5–9.3** | **Clear** | **2** |

The last row leaves 0.410 m in the 1° screen projection and 0.305 m in the simple aft-face radial plume bound. The thin annulus is **a reservation**, not proof that the deflector fits. A deeper volume can pass the plume check while blocking inspection. If the reservation is too thin, prioritize sector gaps or revised shield-camera mounting before enlarging the shield. Keep field performance, radiation, hot facing materials, contamination and thrust transients outside this geometry claim.

## Camera ring and two robot transfer locks

Of the original 32 credited habitat rays, eight are blocked by barrel winding pieces; the JSON records the head, target, bus and blocking piece. Four targets drop to one view on either surviving bus. Rotate the 16 existing habitat heads **+7.5°** about the long axis with no axial or radial movement; keep the two bus labels. The head spheres retain 0.176 m screen clearance. The same combined mesh and ray check has at least **two views of ≥8 px on each bus** in each of the five service zones, rechecking historical credits for the four unmoved zones. This does not price masts, resolve science optics, guarantee image quality or add the new lock hatches as camera targets.

The lock trial reserves two opposed external modules, each **1.8 × 1.2 × 1.2 m** with a separate straight 1.2 m square radial exit sweep. Both options fit in the sampled station, x = 11.8 m, between the forward outlets and the forward habitat winding group:

| Pair | Layout azimuths | Radial span at centerline | 1° shadow margin | Sampled body and exit contacts |
|---|---|---|---:|---|
| **Near-axis preference** | 0° / 180° | 1.45–2.65 m | 6.806 m | None |
| Side fallback | 45° / 225° | 6.65–7.85 m | 1.650 m | None |

Do not bore through the spine or claim a crew passage: these are external uncrewed modules. Prefer the near-axis pair for deeper shielding and room to place a protected handover, not because it has a proven maintenance route. A swept exit reaches r = 10 m, outside the geometric protection; no free flight at relativistic cruise is assumed. The near-axis arrangement needs a longer capture or guided tow path than the side option. The next geometry gate is two service paths with one blocked, latch visibility, opening and capture swept volumes for the disabled robot, protected hold points, then support, feed, seals and time to recover. Evaluate both thrust directions; do not identify coasting with a harmless external environment. The [next static corridor check](robot-routes.md) tests the two approaches, a circumferential reservation and added lock cameras. It does not validate capture or supports.

## Radiator roots and mission rerun

The Blender probe repeats the eight-fin and warm-cylinder ray samples on the same baseline, then adds the winding wrap, thin nose reserve and each lock pair. Neither lock layout changes direct-sky views at this sampling resolution. The warm cylinder drops from 99.89% to 91.07% open weighted view **because of the windings**. The unchanged hot measurement is 166.35 MW all fins, 78.98 MW for the weaker available bank, and 59.20 MW for one bank with its strongest fin out. This is radiating capacity, not verification of local transport or root installation.

The mission rerun keeps the 86-camera charges and adds the separate winding mass, moment and 2 kW controls. One 350 kg transfer lock was already charged; the least-cost bracket adds another 350 kg and assumes 1 kW total incremental electric/warm demand; the +5 and +20 t / 5 kW rows are unallocated fit sensitivities. New fixture masses other than the separately modeled windings use the existing dry-mass datum, not a verified trim/structure budget. Each fault below is a separate flight except for the explicit bank-plus-fin combinations.

| Trial on near-axis layout | Static braking heat margin | Dynamic bank + one fin loss halfway through departure |
|---|---:|---|
| +0.35 t / +1 kW, nominal hot temperatures | +15.40 MW | Stops; worst +2.17 MW |
| Same, hot surface temperature scaled to 97% | +8.61 MW | Does not complete at commanded thrust; −4.54 MW |
| +20 t / +5 kW, nominal hot temperatures | +14.52 MW | Stops; worst +1.01 MW |

The least-cost row stops after a separate slot loss, keeps 1,364 m³ of working-fluid volume margin and 10.39 kW nominal electrical margin. Launch already in the three-fin state fails at full commanded thrust (−17.79 MW); a later failure is not equivalent. Losing both hottest fins of the remaining bank fails the **static** braking screen even at nominal temperature (−4.35 MW for the least-cost row). The model does not validate survival of combined slot/bus/fin failures. Preserve independent root paths and measure how much heat actually reaches each fin; a larger radiating area alone does not remove a transport or common-root bottleneck.

## Reproduce

From the repository root:

```sh
blender -b --python-exit-code 1 -P tools/probe_exterior_integration.py
python3 tools/exterior_integration.py
python3 -m unittest discover -s tools -p 'test_exterior_integration.py'
```

[Geometry, blocked rays and view counts](evidence/mission/exterior-integration.json) · [Flight and thermal sensitivities](evidence/mission/exterior-integration-budget.json). The geometry trial ran with Blender 4.3.2 and does not render or modify the Blender hero. The model's existing mission and original equipment branches are unchanged.
