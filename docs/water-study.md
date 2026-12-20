# Retained water on the converter-driven ship

**Keep the D4 shelter with its 20 cm jacket and two plugs.** The [selected mission](mission-study.md) already carries 15.264 t of water plus 0.763 t of containment. This water remains aboard through shutdown. The additional habitat sleeve is optional. Its mass and its effect on heat rejection make early radiator damage harder to tolerate.

## What changes with a sleeve?

The earlier [H2 study](habitat-h2.md) considered moving working fluid into a continuous annulus. On the integrated Ø19.5 m hull that envelope intersects both warm pumps. The [Blender fit](evidence/mission/water-fit.json) clears their meshes by leaving 0.4 m gaps centered on x = 22 and 35 m. Three sections extend from 20.5–21.8, 22.2–34.8 and 35.2–37.6 m. The outer radius stays at 6.90 m. The 8 cm option uses the outer portion of the checked 10 cm envelope and retains its sky measurements.

The new trial adds ordinary water at 1 t/m³, with 5% extra for containment. None of it feeds the engine. The solver includes its axial moment and recalculates launch mass, fluid, source inventory, thrust and heat. The baseline uses 48 cameras. The table includes the heavier [86-camera installation and bypass rail](mission-study.md#camera-and-rail-retrofit) in every row.

| Extra sleeve | Added retained t | Launch t | Fluid margin m³ | Hot margin at midpoint failure MW | Earliest passing damage test |
|---|---:|---:|---:|---:|---:|
| None | 0 | 3,549.83 | 1,408.00 | +3.78 | 40% of departure |
| 8 cm | 59.02 | 3,793.09 | 1,316.15 | +0.38 | 50% |
| 10 cm | 73.66 | 3,853.46 | 1,293.36 | −0.46 | 55% |

The timing sweep cuts cooling to three fins at 5% intervals through departure, holding commanded thrust fixed. The earliest passing sample is a bracket, not an exact transition. All three installations fail that damage at launch. All stop after individual shared-slot, ring or bus losses injected halfway through departure, coast or braking. The 10 cm case also passes when fin damage first occurs during coast or braking. The [full results](evidence/mission/water-study.json) report both camera installations and each failure separately.

## Water coverage at the shelter

Each point uses 10,000 approximately equal-solid-angle rays. Sum the actual paths through jacket and sleeve along each ray, excluding open plugs. The table shows directions crossing at least 20 cm of water. The sleeve has open ends and adds no water along the ship axis.

| Sample | Closed jacket | Both plugs open | Open with 8 cm sleeve | Open with 10 cm sleeve |
|---|---:|---:|---:|---:|
| D4 center | 100% | 97.86% | 98.30% | 98.40% |
| Near port A, x = 30.9 m, y = −2.2 m, z = 1.55 m | 100% | 71.30% | 72.72% | 73.10% |

Near the opening, closing both plugs restores 28.7 percentage points. The thicker sleeve recovers only 1.8 points while both plugs are open. At D4 center the pump gaps reduce directions crossing 10 cm of sleeve alone from 77.96% to 75.47%. Keep the plugs independently operable. The model omits joints, conduits, scatter and particle transport. These figures describe geometry only. The [crew radiation audit](crew-radiation.md) checks proton ranges and explains why absolute dose remains unresolved.

## One plug open: where people wait matters

A cross-section at x = 30.9 m was sampled on both port centerlines (y = ±2.2 m). Keep the 20 cm local jacket and omit the extra sleeve. For each point, subtract the chord of each open plug independently. The table uses 50,000 equal-solid-angle directions; take the smaller coverage and larger zero-water percentage across the two mirrored points. A separate 10,000-direction run reproduced the existing 71.30% near-port control; the tabulated worst-case percentages changed by less than 0.06 percentage points.

| z (m) | ≥20 cm, near plug only | ≥20 cm, far plug only | ≥20 cm, both | Zero local water, near only | Zero local water, both |
|---:|---:|---:|---:|---:|---:|
| 1.55 | 71.27% | 100.00% | 71.27% | 24.42% | 24.42% |
| 1.85 | 81.99% | 100.00% | 81.99% | 14.61% | 14.61% |
| 2.45 | 92.19% | 99.89% | 92.08% | 6.39% | 6.43% |
| 3.05 | 95.93% | 99.79% | 95.73% | 3.42% | 3.53% |
| 3.45 | 97.16% | 99.75% | 96.91% | 2.44% | 2.58% |

At the near opening, closing only the *far* plug does not restore local coverage. Moving the candidate waiting point along the sampled line to z = 3.05 m reduces the zero-water share by about 21 points with the near plug still open. In the next layout, keep the near-port segment for transit and test a more inward staging point with both controls independently operable. Do not prescribe a minimum clearance from these points: they are not checked routes, standing envelopes or proof of shelter during access, and zero local jacket water is not zero shielding or a dose estimate.

To reproduce the diagnostic with the repository's existing geometry, evaluate the following for each point and direction from `habitat_columns.directions(50000)`:

```python
# from tools import habitat_columns as h
closed = h.chord(point, ray, h.OUTER) - h.chord(point, ray, h.SHELTER_INNER)
a, b = [h.chord(point, ray, plug) for plug in h.SHELTER_PLUGS]
paths = [closed, closed - a, closed - b, closed - a - b]
# Count paths >= 0.2 - 1e-10 and <= 1e-10 independently.
```

## Reproduce

Run from the root. The saved Blender measurement is sufficient for the Python study.

```sh
blender -b -t 4 --python-exit-code 1 -P tools/probe_water.py
python3 tools/water_study.py
python3 -m unittest discover -s tools
```
