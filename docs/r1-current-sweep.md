# R1.5: intermediate currents in the two windings

**Decision: stop sweeping currents in this geometry.** None of the four variants reduced protected-zone crossings and first hits on equipment on both grids. On the wide grid, each raised magnet and truss hits relative to baseline. This is a practical dead end for the current search strategy, not proof that no field can help.

| Upper/lower current | Spaced: crossings / equipment | Compact: crossings / equipment |
|---|---:|---:|
| +1 / +1, baseline | 29 / 284 | 36 / 257 |
| +1 / +0.50 | 37 / 360 | 33 / 350 |
| +1 / 0 | 4 / 536 | 3 / 512 |
| +1 / −0.50 | 10 / 648 | 13 / 612 |
| +0.75 / +0.75 | 66 / 389 | 53 / 380 |
| 0 / 0, ballistic control | 0 / 480 | 0 / 480 |

There are 6,000 charged test rays per layout at 0.5c and 0.9c. The +1 / 0 variant yields four and three crossings, respectively, including two and one **new** relative to baseline. Of rays that originally passed outside the protected radius, 221 / 208 move into magnets or trusses. The same variant improves **both** counts on the local grid: 533/520 → 55/343 and 527/535 → 57/316. This is another example of why a field cannot be selected just around known crossings.

In the field-OFF control, 4,080 of 6,000 rays per layout hit the nose first, 480 hit equipment, and 1,440 pass outside the protected radius. Zero direct crossings in this test **do not** show that passive shielding is sufficient. The geometric solver stops at the first contact and cannot see transmitted primaries or a secondary cascade.

### What to check instead of more current profiles

Start with a material benchmark for the screen without a field and identical inputs at 0.5c and 0.9c: nose and peripheral contacts, including a cryostat, structural connection, and winding. Specify the material, areal density, incidence angles, and direction toward the habitat. Tally energy deposited in each part separately from the spectrum and energy of primaries and secondaries that emerge downstream. Validate transport against a simple benchmark with published measurements before comparing field-ON and field-OFF using a physical metric rather than the identity of the first mesh hit. For motivation, not numerical transfer, [NASA's MAARSS study, §13](https://www.nasa.gov/wp-content/uploads/2017/07/niac_2012_phaseii_westover_radiationprotectionandarchitecture_tagged.pdf#page=60) found that a field can redirect particles toward habitation modules after interactions with components. Its spectrum and geometry differ; it is not an Orion dose calculation.

## What was compared

Geometry, both layouts, and individual channel activation are unchanged from [R1.4](r1-field-variants.md). No rings were added. In each active pair, multiply the earlier 30 and 100 MA-turns per filament by these factors:

| Profile | Upper/lower | Role |
|---|---:|---|
| `trim_plus` | +1 / +0.50 | Weaker lower winding, original direction |
| `upper_only` | +1 / 0 | Lower winding off; housing left in place |
| `trim_minus` | +1 / −0.50 | Weaker lower winding, opposing direction |
| `matched_same` | +0.75 / +0.75 | Symmetric control with the same sum of magnitudes as either half-strength trim |

These are prescribed currents, not a power architecture, quench model, or stored-energy calculation. The current limit is the same, but the comparison is not normalized by power, mass, or winding forces. The metrics remain crossings of the protected section and first hits on magnets or trusses. Counts describe the test grid, not the natural distribution of particles. To pass this preliminary screen, a configuration must reduce both counts on **both** grids for one layout. Even that does not establish a viable design if crossings, unresolved rays, or new equipment hits remain.

The field-OFF control reuses neutral rays with identical incoming coordinates and speeds. The multiplicities of the original charged tests are preserved. This gives straight-line first contacts at matching coordinates without assuming the surface absorbs the particle or emits no secondaries.

## Reproduce

Blender 4.3.2. First generate the baseline CSVs from [R1.2](r1-layout-comparison.md) and [R1.3](r1-peripheral-interception.md), referred to below as `runs-r12` and `runs-r13`. Run from the repository root:
```sh
mkdir -p runs-r15
run() {
  OPENBLAS_NUM_THREADS=1 blender -b models/shield-r0/Orion-Shield-R0.blend \
    -t 1 --python-exit-code 1 -P tools/trace_r15.py -- "$@"
}
for lo in spaced compact; do
  for p in trim_plus upper_only trim_minus matched_same; do
    for g in broad local; do
      run --layout "$lo" --variant "$p" --grid "$g" \
        --output "runs-r15/$lo-$p-$g.csv" || exit 1
    done
  done
done
python tools/summarize_r15.py runs-r15 runs-r12 runs-r13 --make-subsets || exit 1
for lo in spaced compact; do
  run --layout "$lo" --variant same --grid broad \
    --subset "runs-r15/$lo-broad-subset.json" \
    --output "runs-r15/$lo-same-broad-reference.csv" || exit 1
  for p in trim_plus upper_only trim_minus matched_same; do
    for trial in half far; do
      case "$trial" in half) set -- --step .125;; far) set -- --start -640;; esac
      run --layout "$lo" --variant "$p" --grid local \
        --output "runs-r15/$lo-$p-local-$trial.csv" "$@" || exit 1
      run --layout "$lo" --variant "$p" --grid broad \
        --subset "runs-r15/$lo-broad-subset.json" \
        --output "runs-r15/$lo-$p-broad-$trial.csv" "$@" || exit 1
    done
  done
done
python tools/summarize_r15.py runs-r15 runs-r12 runs-r13
```

The baseline near-ship step is 0.25 m and the entrance is x = −320 m. Each repeat varies one parameter. Checks cover the entire local grid and selected wide-grid cases: all crossings in baseline or any variant, plus deterministic examples of changed categories, including new equipment hits. Exact segment fields were checked against the previous implementation both near the filaments and far ahead of the spacecraft. The speedup does not change the field model. [Machine-readable results](evidence/r15/checks.json).

The wide-grid repeats use 625 spaced and 635 compact rays per profile. No crossing changed in these subsets. Up to four outcomes per wide subset changed at half step. On the full local grid, half-step repeats changed crossing status for two rays in two separate comparisons; changing the entrance did not change local crossings. Baseline polarity reproduced all coordinates to saved precision and all first contacts in both wide subsets. This tests numerical stability, not the physical completeness of the model.
