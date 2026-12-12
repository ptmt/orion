# R1.3: what a ring behind the nose screen intercepts

**Conclusion.** A peripheral ring intercepts some focused ions but leaves other crossing trajectories and creates a new target for particles that would otherwise miss. Do not add a ring to the baseline layout; first test whether the field can stop focusing ions toward the habitat.

| Surface clear of the original mesh | Intercepted out of 533 crossings, R0 | Intercepted out of 527 crossings, compact | Previously missing neutral controls, R0 / compact |
|---|---:|---:|---:|
| x = 15 m, radii 3.34–4.10 m | 150 | 176 | 42 / 48 |
| x = 15 m, radii 3.34–4.60 m | 265 | 203 | 141 / 147 |
| Best tested pair by interception count in each layout | 397 | 204 | 150 / 147 |

The first ring intercepts the example He⁺ ray at r = 3.356 m and its neutral counterpart at r = 3.976 m. Without the ring, the ion crosses inside the protected radius and the neutral passes outside. The one-ray illustration therefore does not prove a benefit. Extending the outer radius by 0.50 m adds about 13.7 m² of ring area and noticeably increases neutral contacts on this grid. The added load in watts was not calculated.

The best pair by this metric sits at x = 12 and 15 m in the spaced layout and x = 15 and 18 m in the compact one. The radii are 3.34–4.60 m except for the rear compact ring (3.34–4.10 m). This is maximum geometric interception among the tested pairs, not a mass or dose optimum. The 4.60 m outer edge extends beyond the aft nose layer's 4.10 m radius. In the compact layout, the ring at x = 12 m with inner radius 3.34 m intersects assembly D. At x = 15 m, openings with radii of 3.00 m and 3.30 m both intersect the structural rails.

Convergence: halving the step and starting at −640 m preserved categories, crossing counts, and each ring-contact flag for every ray. A few first contacts changed object labels; 2 / 4 traces remain unresolved. All original-angle R1.2 cases matched by exact ray ID. The 533 / 527 counts come from a grid refined near known crossings and do not compare directly with 29 / 36 on the original grid. No crossings appeared in the added distant control azimuths; unsampled angles are not ruled out.

Next, compare field variants on the same rays without counting hits on magnets or trusses as a solution. For physical interception, consider sectors instead of a complete ring and account for secondary particles and heat. The R1.2 A → B switching snapshots remain a separate question.

![Projection of two trajectories and the trial ring](evidence/r13/a-collector.svg)

## Setup

The R1.2 geometries are unchanged: spaced and compact magnets, the same nose screen, and a 3 m radius protected disk at x = 22 m. The far-field correction and integrator are unchanged. Initial conditions describe where the unperturbed line crosses x = 0.

The grid is centered on **45 distinct positive R1.2 cases** pooled across the layouts. Around each case, sample ±0.25 m in nominal radius, ±7.5° in azimuth, and ±0.5° in one angular coordinate (the original tilt axis, or y for an on-axis ray). Control azimuths of 90°, 135°, 180°, 225°, and 270° keep the original radius and angle. Duplicate full keys were removed. Each layout has **1,764 rays**, including 359 neutral controls on the same lines (one per unique speed and aim). This grid diagnoses known problems; it is not representative of interstellar flux or a penetration fraction.

Each trace stops at the original first contact, protected plane, return plane, or path limit. An optional observer records where each step chord crosses the trial planes. The ideal ring does not change the magnetic geometry. A ring intersection counts as a potential first contact only if it occurs before the original endpoint. Crossings in either direction count. The sweep uses x = 12, 15, and 18 m; inner radii 3.00, 3.30, 3.34, and 3.55 m; outer radii 4.10 and 4.60 m. Each surface is evaluated separately; pairs use the union of their hits. Clearance checks slice the source mesh triangles but do not account for thickness, mounting, thermal clearance, or tolerances. No surface intersection does not mean there is room to install a part.

No material penetration, heating, ablation, secondaries, current dynamics, or channel-A failure is modeled. The ring does not replace the nose screen. A new geometric contact only relocates an impact; a neutral control that formerly missed is an added load, not a protection gain.

## Reproduce

Blender 4.3.2, from the repository root:
```sh
mkdir -p runs-r13
for layout in spaced compact; do
  for variant in base half far; do
    case "$variant" in
      base) set -- --clearance "runs-r13/$layout-clearance.json";;
      half) set -- --step .125;;
      far)  set -- --start -640;;
    esac
    OPENBLAS_NUM_THREADS=1 blender -b models/shield-r0/Orion-Shield-R0.blend \
      -t 1 --python-exit-code 1 -P tools/scan_r13.py -- \
      --layout "$layout" --output "runs-r13/$layout-$variant.csv" "$@" || exit 1
  done
done
python tools/summarize_r13.py runs-r13 docs/evidence/r12/checks.json
```

Baseline: near-ship step 0.25 m, launch at x = −320 m, and path limit |x_launch| + 480 m. Checks include exact IDs of previous crossings, neutral controls, interpolation of the example ray, and sensitivity to step size and launch distance. [Machine-readable results](evidence/r13/checks.json).
