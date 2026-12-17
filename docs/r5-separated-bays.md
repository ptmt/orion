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

## Reproduce the current render

From the repository root in a full checkout, run with Blender 4.3:

```sh
blender -b models/integration-r1/Orion-Integration-R1.blend -t 2 --python-exit-code 1 \
  -P tools/check_r5_separated_bays.py -- /tmp/orion-r5-separated-bays.json
```

The verified outputs are `/tmp/orion-r5-separated-bays.json` (both lengths) and `/tmp/Orion-separated-100.png` (only the 100 m model). At 100 m the JSON should report about 131.03 MW all-on and 62.09 MW on the guarded weaker bank. The command does not create an editable `.blend` or change the R1 source.

## Straight-brake control before sizing an aft shield

A 180° flip is an analytical control, not an evaluated scene. Change only braking from 35° cant to straight, retain 0.50c cruise, 0.65c physical exhaust and 50% conversion, and charge tank mass against the whole installed envelope. Do not yet add aft protection mass or assume it leaves the existing radiator view unchanged.

| Hull | Departure working fluid at 1,000 kg/m³, balanced isolated inventory | Legacy load, departure / one bank braking | Shortfall if one of twelve geometrically full equal cells is trapped | Aft disk diameter for currently loaded capsules alone |
|---|---:|---:|---:|---:|
| 90 m | 1,308 of 1,892 m³ | 69.54 / 27.63 MW | 101.18 m³ | 16.03 m |
| 100 m | 1,408 of 2,110 m³ | 74.46 / 29.35 MW | 67.96 m³ | 16.14 m |

At 100 m, a full equal cell can retain 175.80 t. The cap implied by volume is 163.15 t without additional retained hardware, 146.87 t with 20 t, or 130.60 t with 40 t. At unchanged geometric capacity those caps imply at least 13, 15, or 17 equal independent inventories, respectively, before allowing partition volume, feed paths, structures or other losses. A proven operating fill limit is a different branch. For the arithmetic, use R = 2.851835 per straight leg, a_B = 1.134837 and a_D = 4.371206 working tonnes per surviving tonne (brake only, and both legs). Then W = a_D dry + (1+a_D) Z with trapped liquid Z, and for balanced twelve-cell brake inventory Z = a_B dry / (11−a_B).

The aft-disk figures reverse the 1° shadow distance to a disk at the stated hull length, preserving the current loaded capsule radii, 50 mm inflated envelopes and 150 mm radial allowance. They do not prove protection, fit an engine through the aft screen, or guarantee a clear maneuver. Resizing the tanks can change what sets the shield radius. Mesh checks still need the whole profile, shield/drive ordering, and the change to both radiator bank views. This is a reason to compare the flip rather than select it.
