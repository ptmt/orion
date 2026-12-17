# Orion R5: separated tank bays, evaluated screen

**Advance the 100 m envelope for the next layout comparison, not for flight.** Separating the tank and hot bays recovered most of the radiators' view. The Ø16 shield, however, blocks the old forward braking paths. The working-mass and conditional heat passes do not establish an integrated engine or an energy source.

![Blender view of the 100 m geometry proxy: bronze shield, cyan working-mass capsules and separate bronze aft radiators](r5-separated-100.webp)

Cyan tubes carry working mass, not antimatter. The image is the evaluated envelope with a stretched reference spine and a disk proxy, not a fully modeled vehicle. Any source volume is still unallocated. The old 56 m render remains the baseline hero.

| Body length, both Ø16 m shield | Working fill / geometric ceiling, m³ | 1° shadow clearance after 50 mm shell inflation | All-on heat, model / gate | Guarded weaker bank, model / gate | All-on loss vs empty bay, MW |
|---|---:|---:|---:|---:|---:|
| 90 m | 1725 / 1892 | 181 mm | 111.48 / 87.57 | 52.82 / 40.35 | 7.92 |
| 100 m | 1818 / 2110 | 213 mm | 131.03 / 92.03 | 62.09 / 42.25 | 7.36 |

Procedure: open the same Blender R1 integration source used for the previous R5 screen (Git blob `f22ccbe93ccaafd8502e1d7ca8997abe69965730`), retain the x≤26.2 m evaluated bow/cabin and its warm proxies, and stretch the aft reference geometry to each diagnostic station map. Place twelve capsule envelopes at the required fill before eight distinct hot fins. Use 1,000 kg/m³, 90% fill, 50 mm wall-space allowance, 50 mm inflated clash screen, 0.65c physical exhaust and unchanged 0.50c cruise. No visible source/cargo/fin surfaces crossed the guarded capsule surfaces in this run; that is not a feed, mounting, containment, or structural fit. The geometric ceiling is the capsule upper bound, not mesh-union free volume. The radial guard is 150 mm; both loaded rows retain it. Fins here are plate proxies, not fitted pipes. Their values are cosine-weighted rays to direct sky at 1,300→1,250 K with the former emissivity, seam and one-bank factors. Coarse and fine all-on estimates agree within 0.15 MW; that is a repeatability check, not an uncertainty bound. The gates include 5 MW and 0.25 ppm of ideal jet kinetic power, not actual non-jet deposition or crew dose.

**Braking veto on copying R5 unchanged.** The previous 35° termination proxy for the rendered radial housings cleared the old R=5 m disk by about 84 mm. The minimum radius at the same guard planes is therefore about 5.08 m. Against the expanded R=8 m disk that same path overlaps by **2.92 m**. This translation of the previous cone-to-plane clearance is independent of the two new hull lengths. It rejects reusing the forward path unchanged, not nose-forward braking in every possible layout. Compare a nose-forward treatment and a shielded flip as separate cases; re-run mass, visibility and independent stopping rather than assuming either closes. The trapped-cell pass used by this run still depends on bounded, balanced fill, and the same full-capacity trapped-cell issue remains.

Reproduce with [Blender probe](../tools/check_r5_separated_bays.py) and [raw ray/geometry output](evidence/r5-separated-bays/summary.json). [Analytic hull comparison and thermal gates](r5-hull-sweep.md).
