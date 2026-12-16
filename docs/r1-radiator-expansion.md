# Orion R1: radiator area and isolated losses

![Eight-blade 590 m² look-development trial on the R1 hull, with an added rim reservation](evidence/r1-radiator-expansion/Orion-R1-Area-Trial.webp)

This is a candidate study, not a replacement for the [Integration R1 scene](integration-r1.md). Keep the 0.10 g / 0.50c flight and 35° nose-forward braking. Test more emitting area, but count the cost of carrying it and compare an isolated failure. A/B/C coils are still not repackaged.

## Compare usable area, not just square metres

Radiator plates, edge tubes and longitudinal headers were screened against evaluated, render-visible R1 geometry. For each blade count the search uses equally spaced blades, tests 5° offsets and samples several inner radii. It keeps a minimum-inner-radius candidate with a favorable coarse sky view, not a global optimum. Candidate blades and components are radial and stay between x = 26.2 and 51.2 m. Widening the circular nose proxy increases each outer radius by the same increment. Keep a 1° incidence envelope with 100 mm nominal shadow allowance. Check the original 35° guarded brake cone at three axial planes (-0.20, 0, +0.20 m); this is a geometric proxy, with no plume temperature or backflow claim.

For heat, use emissivity 0.90, a nominal **1200 K uniform emitting face** and 1.1% seam loss. The direct-sky factor is counted separately per blade and per longitudinal quarter. As in the phase-coupled ledger, hold 100 t non-radiator arrival mass before added rim material, 10 kg per emitting m², and an unallocated 5 MW allowance; do not assume installed supports/plumbing or a specified material. The new rim uses a test mass column of 20 g/cm², not a shielding requirement. The hotter drive stays unresolved. The four-blade R1 reference has slightly less radiation here than in the earlier report because the seams are now debited and the visibility sweep does not install mounts.

| Blades / shield Ø | Nominal emitting area | Required at departure | All working | Worst one quarter of one blade isolated | Worst whole blade isolated |
|---|---:|---:|---:|---:|---:|
| R1: 4 / 8.20 m | 275 m² | 28.21 MW | 23.78 MW | 22.11 MW | 17.83 MW |
| 4 / 8.60 m, +50 mm clear | 295 m² | 28.49 MW | 25.82 MW | 24.02 MW | 19.36 MW |
| 6 / 8.60 m | 442.5 m² | 28.83 MW | 32.74 MW | 31.21 MW | 27.22 MW |
| 8 / 8.20 m | 510 m² | 28.74 MW | 30.97 MW | 29.85 MW | 27.08 MW |
| **8 / 8.60 m** | **590 m²** | **29.16 MW** | **35.81 MW** | **34.55 MW** | **31.31 MW** |

**First candidate for full-blade-loss reserve: eight blades, Ø8.60 m.** This case adds 315 m² and a diagnostic 1.06 t of rim column plus 3.15 t of emitting-area-based radiator mass relative to R1. The emitting area more than doubles, but direct rejection grows only 51%: neighboring blades obstruct each other. The worst isolated whole-blade case has **2.15 MW** nominal margin. A 5% derating leaves about **0.59 MW**; a linear **50 K root-to-tip drop from a 1200 K root** instead gives **28.81 MW** at the same fixed sky weighting, **0.35 MW short**. Temperature, materials, flow and reserve are coupled; this does not establish full-power fault survival.

The eight-blade trial has no plate/header surface crossing in the R1 +50 mm clearance envelope, about **108 mm** nominal radial shadow margin at 1°, and a tight **84 mm** sampled radial separation between the widened disk and guarded brake proxy. A circular **Ø8.80 m** disk already crosses that proxy by about 16 mm within the three-plane band. Do not keep growing the circle without changing the brake or shield geometry. Keep **six blades / Ø8.60 m** as an alternative if the system only needs to survive a local isolatable puncture at full power; a full blade loss then requires a reduction in drive heat. The **eight / Ø8.20 m** alternative leaves the nose unchanged with a smaller margin after one isolated quarter. The failed sector/blade stays physically present and continues to block the other surfaces in all rows.

## What comes from the side?

For nearly stationary local gas and dust the ship's motion dominates, so the bulk flux is strongly head-on. A grain with **30 km/s purely transverse** motion in the local medium gives an incidence angle of only **~0.010°** in the ship frame at 0.50c, if the ship is aligned and there is no parallel grain drift. This example uses the transverse velocity transformation; it is not a dust distribution or an attitude budget. [Hoang et al.](https://iopscience.iop.org/article/10.3847/1538-4357/aa5da6) distinguish the effects of swept gas and dust. Neutral grains are not magnetically deflected. Off-axis pointing can expose the wings to the same forward stream: this envelope is already outside the disk in the worst direction at 1.15°. Energetic charged cosmic rays, magnetically redirected ions and secondary particles produced in the shield require directional transport of their own; the head-on approximation for bulk grains must not be used for them. [NASA radiation evidence report](https://humanresearchroadmap.nasa.gov/evidence/reports/HRP-ER-CANCER-SR-20260811.pdf#page=12).

The tested loss is a **design case**, not a modeled probability. A puncture should isolate a short loop rather than depressurize a full common coolant circuit. Lay out four separately isolatable sectors per blade with manifold isolation, separate coolant inventory where practical, and route protection for trunks. Then check one sector, a whole blade, and a shared manifold failure separately. The last case is not demonstrated and may require deliberate power reduction or a separate rejection loop. Add damaged-area distributions only after the lateral environment, tilt history and vulnerable plumbing are defined. No claim is made about crew dose, dust survivability or reliability.

## Reproduce

```sh
blender -b models/integration-r1/Orion-Integration-R1.blend --python-exit-code 1 \
  --python tools/check_r1_expansion.py -- /tmp/orion-r1-expansion.json
blender -b models/integration-r1/Orion-Integration-R1.blend --python-exit-code 1 \
  --python tools/render_r1_expansion.py -- /tmp/orion-r1-expansion-render
```

[Sky-sampling convergence, envelope and heat results](evidence/r1-radiator-expansion/result.json).
