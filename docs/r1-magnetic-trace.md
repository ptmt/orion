# R1.1: what the R0 magnets deflect

**Conclusion.** On this grid, R0 did not show that channel A or any of the three backups could replace the physical screen. At 0.9c and 30 MA-turns all tested charged particles hit the nose screen first. At 100 MA-turns all 17 He⁺ rays per pair still hit the screen. A stronger field is not necessarily better protection: some protons bypass the screen at that setting, but some trajectories hit spacecraft components. Here, 100 MA-turns is a numerical test, not an engineering estimate of achievable current.

## Model and limits

- The actual flange centerlines in the [R0 model](../models/shield-r0/Orion-Shield-R0.blend) represent current-filament pairs, as in the [R0 check](../tools/probe.py). Both filaments in an active pair have the same ampere-turns and the R0 winding direction. Only one of A/B/C/D is active in each case. The other pairs remain physical obstacles.
- The vacuum field uses the exact Biot–Savart integral for each straight segment. An RK4 integrator advances the unit direction u and position in path length s: dr/ds = u, du/ds = (q/p) u × B, p = γmv. Setting q = 0 gives a straight line. See also [CERN's definition of magnetic rigidity](https://repository.cern/records/m9sg2-6j435/files/CERN-THESIS-2015-195.pdf?download=1#page=13).
- Rays start parallel to +X at x = −320 m. The center and eight azimuths on rings of radius 1.50 and 2.95 m give the same 17 rays for each pair, speed, and species. The study considers 0.5c and 0.9c; H⁺, He⁺, and He²⁺ at 0, 10, 30, and 100 MA-turns per filament; and H⁰ and He⁰ as straight-line controls. Field-OFF duplicates are retained for grouped comparisons. This is neither a flux sample nor a probability map. The R0 requirement of ±2° is not included.
- The test finds the first intersection of a step chord with evaluated triangles of the nose, catcher, supports, or magnets in collections 01–08, including modifiers and excluding utility markers and cameras. If there is no hit, it records a crossing at x = 22 m inside or outside radius 3 m, a return through the entrance, or an exhausted path-length budget. A crossing outside the radius does not prove a safe miss of the whole spacecraft. Hitting a screen also does not imply absorption.
- No material transport, secondary particles, plasma, failures or backup switching, braking turn, actual currents, or cooling were modeled. Do not convert these results into thermal load, dose, or permitted speed.

## Findings at 0.9c

Protons, 100 MA-turns, starting at −320 m:

| Active pair | Nose screen | Spacecraft hardware | Outside the circle at x = 22 m |
| --- | ---: | ---: | ---: |
| A | 13 | 1 | 3 |
| B | 14 | 0 | 3 |
| C | 14 | 0 | 3 |
| D | 16 | 0 | 1 |

All 17 He⁺ rays in each row hit the nose screen first, including with a −640 m start. In the baseline He²⁺ run, 16 of 17 hit the nose with A (one crossed the plane outside the circle); all 17 hit it with B/C/D.

## Checks and stability

- Analytic tests cover a zero field, a circle in a uniform field, and the field at the center of a circular filament. The original R0 quadrature reproduced its saved JSON. Exact segment integration refines the on-axis integral from −13.02 to −12.81 nT·m per ampere-turn for A and from −3.94 to −3.92 for D. This checks scale, not shielding.
- Each run has 1,904 trajectories. All 680 field-OFF records hit the nose first, including 272 neutral controls. Halving the near-ship step from 0.25 to 0.125 m reproduced all categories and first objects, with hit positions changing by no more than 1.3 mm. Away from the geometry on approach, the step can grow to 16×.
- Moving the entrance from −320 to −640 m changed 16 of 1,904 categories and 30 first-object labels; the farther run introduced two magnet hits at 0.5c. Neither long run crossed the protected circle, but 28/27 trajectories were unfinished at the path limit. Preliminary close-start runs (−40/−80 m) did produce crossings. They establish neither a robust penetration nor the safety of a longer run.
- See [all trace records](evidence/r1/trajectories.csv) and [repeat checks](evidence/r1/checks.json). The CSV records each stopping point, not the full track.

## Reproduce

From the repository root (tested with Blender 4.3.2):

```sh
blender -b models/shield-r0/Orion-Shield-R0.blend -t 1 --python-exit-code 1 \
  -P tools/trace_r1.py -- --output /tmp/orion-r1-v2-base.csv
blender -b models/shield-r0/Orion-Shield-R0.blend -t 1 --python-exit-code 1 \
  -P tools/trace_r1.py -- --step .125 --output /tmp/orion-r1-v2-half.csv
blender -b models/shield-r0/Orion-Shield-R0.blend -t 1 --python-exit-code 1 \
  -P tools/trace_r1.py -- --start -640 --output /tmp/orion-r1-v2-far.csv
python3 tools/summarize_r1.py /tmp/orion-r1-v2-base.csv \
  /tmp/orion-r1-v2-half.csv /tmp/orion-r1-v2-far.csv
```

**Next.** Retain the physical screen and do not lock down magnet packaging. Before comparing spaced and compact backups, stabilize the incoming boundary conditions; add ±2° and an outer ring around the shadow to check focusing toward the spacecraft; and replace the path-length cutoff with a robust escape check. Compare the variants on the same grid, then add the A-to-backup transition.
