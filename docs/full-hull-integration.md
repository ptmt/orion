# Orion: full-hull integration check

![Vector plate showing the radiator placement, shield outline and cryostat flange protrusions](evidence/full-integration/Orion-Full-Fit.svg)

This check installs the [four-blade concept](integrated-layout-r0.md) into the unchanged Layout A film mesh at frame 1. It evaluates all **583 render-visible mesh, curve, surface and text objects that yield triangles**, removes 134 old radiator pieces, and checks replacement blades with the fixed hull and the existing [forward brake probes](fore-brake-frame.md). It does not update the film asset or certify any of the components.

## Radiators: the clearance costs area

The R0 blockout's 345 m² arrangement is **not installable as drawn**: the plates and headers cross the aft truss and energy-bay canisters. Screened 18 azimuths (0–85° in 5° steps) and four inner radii for bare intersections, then an expanded 50 mm envelope over 18 azimuths and four radii from 1.85 to 2.00 m. The outer edges stay at the same taper. A checked expansion adds to rectangular plate extents and radial header/edge dimensions; it is a conservative proxy check, not a continuous measured nearest-distance certification.

| Four-blade candidate | Emitting area | First listed clearance outcome (plates, edge tubes, headers) | Direct rejection at 1200 K | Allowed fraction of jet power as drive heat |
|---|---:|---|---:|---:|
| R0: 45°, inner radius 1.55 m | 345 m² | Intersections without any expansion | Not a usable installed layout | — |
| 35°, inner radius 1.85 m | 285 m² | Bare clear; +20 mm intersects | 24.9 MW | 0.273 ppm |
| **35°, inner radius 1.90 m** | **275 m²** | **+20 mm clear; +50 mm intersects** | **24.0 MW** | **0.261 ppm** |
| 45°, inner radius 2.00 m | 255 m² | +50 mm clear; +100 mm intersects | 22.2 MW | 0.236 ppm |

The 50 mm sweep cleared only the tested 2.00 m inner radius. With the [same test basis](integrated-layout-r0.md#compare-screens-and-brake-attitude) of 100 t before radiators, 10 kg per emitting m², emissivity 0.90 and a 5 MW allowance, the 275 m² case leaves **0.82 MW** at a 0.25 ppm drive loss. The 255 m² case misses by **0.99 MW**; with unchanged materials and sky view it would need about 1213 K, which is a sensitivity, not a temperature recommendation. Do not spend the figure as design margin. This is the straight-exhaust departure control. The [phase-coupled R1 ledger](integration-r1.md#first-linked-test-heat-during-acceleration-and-braking) puts the 275 m² nose-forward layout **4.18 MW short** when it carries the extra braking reserve. The two view samplings (8 × 8 × 64 and 12 × 12 × 96 per face) differ by 0.41 and 1.93 percentage points respectively for these cases; even the more favorable coarse estimate puts the 255 m² case below the 0.25 ppm drive target at 1200 K.

In the 275 m² case the remaining ideal nose-disk shadow at 1° is **143 mm for the plate faces** and **108 mm for the outer edge tubes**. The latter is only 8 mm above the nominal 100 mm shadow allowance. Do not add lines outside that edge by default. Simple standoff probes intersect the intended cross members, with aft intersections on the integral thrust frame. They are attachment reservations, not fitted brackets. No bending, pipe routing, deployment tolerance, heating by plume or scattering is modeled.

## Brake and magnetic protection are different gates

- **Brake packaging:** all four existing tucked housing and 100 mm guarded plume proxies at 30°, 120°, 210° and 300° stay clear with the trial wings installed. All 3,201 incident rays at each aperture are intercepted by the existing nose absorber in the sampled test. No backflow, deposition, steering tolerance, failure mode or true shielding follows.
- **Cryostat packaging:** all eight legacy flanges are outside an 8.20 m disk even on-axis. The farthest reaches radius **6.364 m** on-axis and **6.602 m** in the worst 1° projection. Covering the unmodified flange set by disk diameter alone would take **13.20 m** at 1° without margin, versus 9.39 m in the earlier wing contingency. Enlarging from 8.20 to 13.20 m would multiply the projected disk area by roughly 2.6. A uniform disk is not the selected protection design. The actionable next step is to repackage the legacy coil ends within a specified swept envelope and recheck field coverage with the brake geometry retained; do not move a single flange mesh and count that as a magnetic redesign.

The [D-only dry-fit](compact-d-dry-fit.md) is the next check: two rebuilt winding envelopes clear the retained geometry, with the old D service hardware removed. No full magnetic assembly is yet packaged.

Keep the 275 m² candidate for the next packaging/thermal comparison and the 255 m² version as a standoff-versus-heat control. Neither is ready to replace the film model. [Numerical sweep summary](evidence/full-integration/summary.json).

## Reproduce

```sh
blender -b models/exterior/Orion-Exterior.blend -t 4 --python-exit-code 1 \
  --python tools/check_full_integration.py -- /tmp/orion-full-fit.json
python3 tools/assemble_full_integration.py /tmp/orion-full-fit.json /tmp/Orion-Full-Fit.svg
```
