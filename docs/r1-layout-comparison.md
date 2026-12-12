# R1.2: spaced and compact backups

**Conclusion.** Moving the backups closer together does not eliminate penetration: on this grid, 29 test trajectories entered the protected zone in R0 and 36 in the compact layout. The field can draw in ions that would pass the spacecraft with the field off. Do not freeze magnet spacing or treat R0 as a finished shielding design.

| Crossings within radius 3 m at x = 22 m | A | B | C | D | Total |
|---|---:|---:|---:|---:|---:|
| Spaced R0 assemblies | 8 | 4 | 9 | 8 | 29 |
| Compact assemblies | 10 | 6 | 9 | 11 | 36 |

Each row covers 8,000 trajectories, including 2,000 neutral controls. The 0.9c cases account for 27/30 crossings, **all** from the outer 4.5 m ring. At 0.5c the counts are 2/6; two compact cases started on the 2.95 m ring. All 65 crossings persist with half the step, shifting the launch plane from −320 to −640 m, or allowing an additional 240 m of path. Without the far-field correction, 273/269 rays changed category when moved farther back; with the correction, no categories changed. The longer path resolved 182/194 cases, but 211/222 trajectories remained unfinished. Behavior outside this grid is unknown.

[An He⁺ trajectory and its neutral control](evidence/r12/a-helium-example.svg) show the mechanism. Both share the same asymptotic line (aim at +4.5 m when x = 0; −2° tilt in y). At 0.9c, channel A at 30 MA-turns brings He⁺ behind the nose screen to radius 2.62 m instead of the ballistic 3.73 m. Neither ray hits a screen or other mesh before the reference plane. A first hit on a bracket or magnet case in another run does not count as protection: geometry does not estimate secondary radiation. A passive screen remains necessary for neutrals and dust, but its current geometric shadow is not enough to judge protection against the charged component.

## What was compared

The nose screen, interceptor, catcher, trusses, and R0 protected plane stay fixed. In the compact variant, the three backup assemblies move as units, including their local service blocks. A stays at x = 3.26 m. The A/B/C/D centers are 3.26/6.63/10.00/13.37 m in R0 and 3.26/5.86/8.46/11.06 m in the compact layout. The axial pitch drops from 3.37 to 2.60 m; the last backup moves 2.31 m toward the nose. This is a parametric experiment, not an installation layout. Trusses and feeds were not repackaged; clearances, loads, mutual induction, and failure propagation remain unverified.

Only one pair is energized at a time. Both filaments in that pair carry 30 or 100 MA-turns as numerical test values. The test uses H⁺, He⁺, and He²⁺ at 0.5c and 0.9c, with neutral H and He on the same geometry as ballistic controls. Five directions: axial and ±2° in y or z. There are 25 aim points per direction: the center and three rings at 1.5, 2.95, and 4.5 m, eight rays each. The aim point is the unperturbed line's crossing at x = 0, not its launch-plane position. Rays are not area-weighted and do not give probabilities or flux fractions.

The starting point and direction include a first-order far-field correction: integrated magnetic deflection along the unperturbed trajectory and its first moment. A change of variable maps the semi-infinite integral to a finite interval. The self-test checks both moments against an analytic 1/|x|³ profile. The angular-grid test checks the ballistic aim point.

The first Blender mesh intersection stops each trace. Crossing within radius 3 m at x = 22 m counts as penetration of the modeled zone, not measured dose. Crossing outside the radius does not mean safe deflection. Crossing back at x = −120 m does not prove escape to infinity. An exhausted path budget is reported as unresolved. Collision checks use the step chord. This study does not include scattering, secondaries, heating, current dynamics, or whole dust grains.

## Switching A → B: static field snapshots

Separate R0 cases use A/B at 100/0, 75/25, 50/50, 25/75, and 0/100 MA-turns per filament, plus both off. Each state has 375 rays at 0.9c. The ideal filament fields are superposed; energizing both pairs in the model does not establish a realizable power architecture.

| A/B, MA-turns per filament | Crossings | Absent in both single-channel states |
|---|---:|---:|
| 100/0 | 1 | 0 |
| 75/25 | 3 | 2 |
| 50/50 | 2 | 1 |
| 25/75 | 1 | 0 |
| 0/100 | 1 | 0 |
| 0/0 | 0 | 0 |

The extra crossings are He⁺ from the outer ring; none changed at half step. At 0/0 these ballistic rays hit geometry or miss the 3 m radius. Zero grid crossings at 0/0 **do not** mean a safe power-down: material transport, secondary particles, and dosimetry are absent. The model omits current ramps, induced fields, heating, and quenches. The narrow takeaway: good static endpoints do not validate a transition. Test intermediate combinations, not just time with no field.

**Before failure modeling:** refine the ray grid in azimuth, radius, and angle near the crossings; separately examine space for peripheral interception and impacts on the hull. Then compare emergency current profiles on layouts that do not focus the outer flow into the protected volume.

## Reproduce

Blender 4.3.2, from the repository root:
```sh
mkdir -p runs
for layout in spaced compact; do
  for variant in base half far raw long; do
    case "$variant" in
      base) set --;;
      half) set -- --step .125;;
      far)  set -- --start -640;;
      raw)  set -- --no-tail;;
      long) set -- --after-origin 480;;
    esac
    OPENBLAS_NUM_THREADS=1 blender -b models/shield-r0/Orion-Shield-R0.blend \
      -t 1 --python-exit-code 1 -P tools/compare_r12.py -- \
      --layout "$layout" --output "runs/$layout-$variant.csv" "$@" || exit 1
  done
done
for state in BothOff A75_B25 A50_B50 A25_B75; do
  OPENBLAS_NUM_THREADS=1 blender -b models/shield-r0/Orion-Shield-R0.blend \
    -t 1 --python-exit-code 1 -P tools/snapshot_r12.py -- \
    --state "$state" --output "runs/snapshot-$state.csv" || exit 1
  if [ "$state" != BothOff ]; then
    OPENBLAS_NUM_THREADS=1 blender -b models/shield-r0/Orion-Shield-R0.blend \
      -t 1 --python-exit-code 1 -P tools/snapshot_r12.py -- \
      --step .125 --state "$state" --output "runs/snapshot-$state-half.csv" || exit 1
  fi
done
python tools/summarize_r12.py runs
```

Baseline: x = −320 m launch, 0.25 m near-ship step, and path budget |x_launch| + 240 m. Far from the spacecraft the step grows to 4 m. Runs are compared pairwise by ray ID.

Compatibility check: 476 R1.1 channel-A records at the original settings matched the published records byte for byte. See [machine-readable results](evidence/r12/checks.json) and [example coordinates](evidence/r12/a-helium-example.csv).
