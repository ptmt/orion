# R1.4: changing field polarity instead of adding a ring

**Conclusion.** Reversing the entire field moves crossings to the opposite side of the spacecraft rather than eliminating them. Opposing currents substantially reduce crossings on both grids, but more than double first hits on magnets and trusses on the wide grid. That warrants further study of field shape, not selecting opposing currents for the spacecraft.

### Wide R1.2 grid

| Layout | Upper/lower currents | Crossings within r = 3 m | New crossings vs. baseline | First hits on magnets and trusses |
|---|---|---:|---:|---:|
| Spaced | +/+ | 29 | 0 | 284 |
| Spaced | −/− | 29 | 29 | 284 |
| Spaced | +/− | 12 | 12 | 656 |
| Compact | +/+ | 36 | 0 | 257 |
| Compact | −/− | 36 | 36 | 257 |
| Compact | +/− | 4 | 3 | 620 |

Reversing the field preserves the category totals in both layouts, but not the rays that make up those totals. Outer-ring crossings move from −45°, 0°, and +45° to 135°, 180°, and 225°. Two inner compact crossings also change sides. The local grid is centered on the original side; its drop from 533 and 527 crossings to 18 and 20 would falsely suggest that reversal solved the problem.

![Crossing azimuths in the spaced layout](evidence/r14/outer-ring.svg)

Opposing currents drop the local counts to 44 and 53. On the wide grid, however, 482 spaced rays and 447 compact rays move into the category of first hits on magnets or trusses. Subtracting rays that moved out gives net increases of **372 / 363**. For example, the outermost modeled windings of A receive 120 / 118 new geometric first hits across upper and lower sides. These are geometric contacts, not measured winding dose or power deposition. The same path limit leaves 156 / 174 unresolved trajectories.

Keep both variants as diagnostic cases. Future field shapes need to reduce **both** protected-zone crossings and first contacts on critical hardware. Separate windings, cryogenic feeds, structural connections, and dedicated catcher material rather than lumping all hardware hits under “particle stopped.”

## Experiment

Both previous layouts, spaced and compact, retain the same screen, magnets, and trusses. There are no added R1.3 rings. Only one pair A/B/C/D is active. Each filament keeps the earlier magnitude of 30 or 100 MA-turns; only the signs of the upper and lower filaments change:

- `same` (+/+): R1.2–R1.3 baseline.
- `reversed` (−/−): reverse the pair's entire field.
- `opposed` (+/−): oppose the filament currents. Transverse components cancel on-axis, as checked; the longitudinal component need not vanish. This does not hold throughout the volume.

Use identical incoming rays: 6,000 charged rays per layout on the wide R1.2 grid and 1,405 on the local R1.3 grid. The local grid is denser near baseline crossings, so it cannot select a field on its own. The grids overlap; do not sum them as independent samples. Neutral trajectories were not recalculated: with q = 0 and the same Blender mesh, they remain ballistic regardless of current sign.

The far-field correction and first-mesh-intersection method are unchanged. A plane crossing within radius 3 m at x = 22 m is distinct from a hit on a magnet case or structure; the latter are grouped as “magnets and trusses.” Hitting the screen, crossing outside r = 3 m, or crossing back at x = −120 m does not prove safety. The path limit leaves unresolved traces. Equal absolute ampere-turns do not imply equal stored energy, winding forces, cooling, or feasibility. Heating, secondaries, and failure currents are not modeled.

## Reproduce

Blender 4.3.2. First generate the baseline CSVs from [R1.2](r1-layout-comparison.md) and [R1.3](r1-peripheral-interception.md). The commands below refer to them as `runs-r12` and `runs-r13`. Run from the repository root:
```sh
mkdir -p runs-r14
run() {
  OPENBLAS_NUM_THREADS=1 blender -b models/shield-r0/Orion-Shield-R0.blend \
    -t 1 --python-exit-code 1 -P tools/trace_r14.py -- "$@"
}
for lo in spaced compact; do
  for v in reversed opposed; do
    for g in broad local; do
      run --layout "$lo" --variant "$v" --grid "$g" \
        --output "runs-r14/$lo-$v-$g.csv" || exit 1
    done
  done
done
python tools/summarize_r14.py runs-r14 runs-r12 runs-r13 --make-subsets || exit 1
for lo in spaced compact; do
  run --layout "$lo" --variant same --grid broad \
    --subset "runs-r14/$lo-broad-subset.json" \
    --output "runs-r14/$lo-same-broad-reference.csv" || exit 1
  for v in reversed opposed; do
    for chk in half far; do
      case "$chk" in half) set -- --step .125;; far) set -- --start -640;; esac
      run --layout "$lo" --variant "$v" --grid local \
        --output "runs-r14/$lo-$v-local-$chk.csv" "$@" || exit 1
      run --layout "$lo" --variant "$v" --grid broad \
        --subset "runs-r14/$lo-broad-subset.json" \
        --output "runs-r14/$lo-$v-broad-$chk.csv" "$@" || exit 1
    done
  done
done
python tools/summarize_r14.py runs-r14 runs-r12 runs-r13
```

Compare by full ray key. The half and far variants change the near-ship step from 0.25 to 0.125 m or the entrance from x = −320 to −640 m. The wide-grid repeats cover all crossings in any of the three polarity modes and one changed ray for each observed group (pair, speed, ion, ampere-turns, before/after outcome). The entire local grid is repeated. [Outcomes and paired transitions](evidence/r14/checks.json).

The set of crossings was unchanged in all numerical repeats. The wide-grid subsets cover 528 spaced and 514 compact cases per variant. Up to two non-crossing categories changed per repeat with opposing currents, and a few first-object labels changed. Baseline polarity reproduced saved coordinates and first contacts exactly in both wide subsets. All local outcome categories were unchanged.

```sh
python tools/plot_r14.py docs/evidence/r14/checks.json docs/evidence/r14/outer-ring.svg
```
