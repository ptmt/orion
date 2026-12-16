# Orion R1: fixed-length cargo dry fit

**Keep the stepped midship pods as a two-person volume candidate. Reject the tested interblade addition at nominal one-bank braking.** The Blender scene and ship length are unchanged. This pass tests geometric envelopes and direct radiator view only.

![Measured side projection of the stepped midship store envelopes](evidence/r1-cargo-pods/Orion-R1-Shoulder-Stores.svg)

## Midships: fit around the load rails, not through them

Use four 60° wedges at x = 18.65–26.05 m within the Ø8.60 m screen's **1° geometric** projection, reserving 100 mm in projection. An uninterrupted shell with 150 mm cabin setback offers **95.85 m³ gross / 76.68 m³ effective** at test packing 80%. It crosses the visible load rails and recessed diagonals in the actual R1 scene, and one phase also hits the hull stencil. Do not remove any of those from the fit input.

| Trial | Effective space | Result |
|---|---:|---|
| Uninterrupted analytic shell | 76.68 m³ | Crosses rendered geometry |
| Best fixed-setback trial after excluding clashing cells | 42.48 m³ | Below even two-person packaged-food reference |
| Stepped setback, 50 mm expanded radial/axial screening envelope | **55.61 m³** | Inside the two-person 45–60 m³ range, below the four-person 90–120 m³ range |

The stepped variant keeps four corridor gaps and tests 30 axial cells per pod independently. It skips the two forwardmost cells and increases the inner setback around rails in the other forward cells; the last 17 cells keep the base 150 mm setback. The result is **69.51 m³ nominal cell volume**, before multiplying by 0.80. Cap and triangle/vertex checks cover only render-visible R1 hardware in this span, not future mounts, hatches, services or all possible containment. The cells are not a connected storage compartment. The earliest two gaps, actual loading access, local thermal protection and shielding outside the straight-ray projection must be designed separately.

## Interblade pockets: apparent fit, failed one-bank braking

Compare four 25° pockets at r = 2.20–3.30 m from x = 29 m, centered at 102.5° + 90° × i; the opposite gap phase gives a similar result. The aft-only trial detects no **nominal surface** crossings against the archived visible hull in the checked cases and the packages stay within the geometric shadow. That is not clearance to installed mounts or coolant hardware. The test ray-casts both hot banks under the same 1200–1150 K profile and existing 5% derating, keeps failed fins in place, and credits no reflected or re-emitted power.

| Same baseline mass and source heat | Effective storage | Weaker live bank | Margin vs 14.832 MW required |
|---|---:|---:|---:|
| Unchanged hot system, no cargo occlusion | — | 15.576 MW | +0.744 MW |
| Stepped shoulder stores only | 55.61 m³ | 15.249 MW | **+0.417 MW** |
| Shoulders + four 3.2 m pockets | 69.12 m³ | 14.561 MW | **−0.270 MW** |
| Shoulders + four 10.3 m pockets | 99.11 m³ | 13.349 MW | **−1.482 MW** |

The small aft pockets alone leave only +0.050 MW; they fail once the shoulder stores are included. Put differently, even the short combined case that misses the four-person volume already misses nominal braking. With shoulder stores alone, only **about 4.54 extra retained tonnes or 0.417 MW** remain at brake onset before other new loads, not both. This is relative to the existing 100 t non-hot-fin/rim allocation; do not add inventory twice if it was already included. A separate 10 K colder face profile would wipe out this residual even before new pumping or mass. Warm/cold circuit views with the stores and their own temperature control are still open.

For four people, try a more compact food system or redesign packaging and heat rejection together; do not add these wedges by default. For two, fit access, insulation and real inventory first. Neither crew has an established 13-year food solution: [NASA's completed integration study](https://humanresearchroadmap.nasa.gov/tasks/task.aspx?i=501) did not find a single method sufficient for even its five-year shelf-life goal. No reliability or safe-arrival claim follows.

## Sensitivity: 10% more circular screen area

The current Ø8.60 m disk is already almost exactly **+10% projected area** over the older Ø8.20 m disk. Applying another +10% to Ø8.60 m raises the area from 58.09 to 63.90 m² and diameter to **Ø9.02 m**. The disk radius gains 210 mm, but the [guarded brake envelope](r1-radiator-expansion.md) reaches within just 84 mm of the current rim at the tightest of its three tested axial planes. Holding that proxy fixed therefore gives **126 mm radial overlap**, not additional clearance. A circular disk reaches geometric contact at Ø8.769 m (+3.96% area); holding an illustrative 50 mm gap gives Ø8.669 m (+1.60% area). These are bounds from the existing envelope, not plume-clearance criteria.

Holding the accepted axial cells, angular widths, inner setbacks and 80% packing fixed, extending only the outer radii by 210 mm raises the **analytic** stepped-store estimate from 55.61 to **74.60 m³**. New strips were not checked for clashes or view factors. The uninterrupted shell ceiling before collision checks is 97.06 m³ effective, but it still includes volume rejected by the load rail fit. Holding the illustrative 50 mm brake gap instead lifts the same stepped estimate only to 58.64 m³. Neither stepped case covers the 90–120 m³ four-person food reference. For this sensitivity, integrate the change in each sector's squared outer radius, with the same `r_out = R_screen − 0.10 − x tan(1°)` and the existing cell lengths.

At the study's diagnostic added-rim column (20 g/cm²), the +10% circular case adds **1.16 t**. At the existing drive assumptions, this adds **0.26 MW** at departure and **0.11 MW** at brake onset, before new storage structure and without re-running either bank's sky view. The column is not a protection requirement. If four-person volume warrants a new screen, compare a brake-compatible noncircular outline against an outlet-placement change before widening the circle; check actual pods and each hot bank again. No change to the current geometry.

## Shaped control: same +10% area, four shallow lobes

![Current circle, expanded circle and four-lobe outline at equal scale](evidence/r1-cargo-pods/Orion-R1-Screen-Lobes.svg)

Keep the entire Ø8.60 m disk and add a varying radial rim: `R(θ) = 4.30 + 0.414982 sin²[2(θ − 30°)]` m, with zero along +Y toward +Z. Minima point at the four brake outlets and maxima sit between them. Area by polar integration is **63.897 m²** (+10%); the maximum tip-to-tip span is **9.43 m**.

Against the same analytic guarded cone, quarter-turn symmetry gives all four outlet clearances. Sampling 384 generators at each of **41 sections** between x = −0.20 and +0.20 m and measuring to a 1,440-edge screen outline gives **84.28 mm** minimum, indistinguishable from the original circular control in this grid. This samples a constant contour across that band, not the actual rim/support solid or a plume temperature model.

Integrate the extra radius over each accepted cell and each 60° pod. Use distance from the outline rather than subtracting the guard only along the local radius: the 100 mm clearance and 1° drift can come from any azimuth. Two quadratures give 72.949 and 72.947 m³ effective, or **about 73 m³** vs 55.61 m³ for the existing width. No clash, access or rejection credit is assigned to the new strip.

**Upper bound with this layout held fixed:** for any additive 10% outline preserving the disk, every added usable cross-section point moves radially outward into the added shield band when the projection and guard are restored. That outward map cannot decrease its area. Even if all 5.809 additional shield m² reached the existing 6.907 m of accepted cells, 80% packing gives at most **87.70 m³ total**. This bound does not apply to a changed cell layout, a relocated store or a new food system. It does rule out reaching the low four-person 90 m³ reference by simply reshaping this +10% add-on.

Same diagnostic +1.16 t rim as for the expanded circle: the 0.417 MW shoulder-only brake margin would fall to **0.311 MW** even before new radiator occlusion or storage hardware. A shaped rim is worth considering if it helps a two-person store or another layout constraint; it is not a solution for four.

```sh
node tools/check_r1_screen_lobes.cjs docs/evidence/r1-cargo-pods/summary.json
```

## Reproduce

```sh
blender -b models/integration-r1/Orion-Integration-R1.blend --python-exit-code 1 \
  --python tools/check_r1_cargo_pods.py -- /tmp/orion-shoulders.json
blender -b models/integration-r1/Orion-Integration-R1.blend --python-exit-code 1 \
  --python tools/check_r1_cargo_hot_view.py -- /tmp/orion-pod-view.json \
  tools/check_r1_expansion.py /tmp/orion-shoulders.json
```

[Axial cells and bank data](evidence/r1-cargo-pods/summary.json) · [Earlier crew and three-loop check](r1-system-check.md).
