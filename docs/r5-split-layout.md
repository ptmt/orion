# Orion R5: split-bay Blender envelope

**Next exterior study: Ø17 m forward screen × 115 m body.** Compare it with the Ø16 × 130 m layout; neither is selected for flight. Both preserve the four-person Ø12 × 22 m habitat and [transverse-deck basis](habitat-h1-basis.md). This is an exterior model; the crew module is a closed envelope, not an interior revision.

![Blender envelope with nose disk, habitat, two colors for the two axial sets of working-fluid cells, aft radiators and an optional reverse-shadow disk](evidence/split-layout/Orion-split-115.webp)

[Editable Blender scene](../models/split-layout/Orion-split-115.blend) · [Raw checks](evidence/split-layout/summary.json) · [Script](../tools/check_split_layout.py)

**Mass update.** The [frame comparison](r5-frame-audit.md) adds explicit structural and reverse-disk charges to the controls below. The Ø17 single-half margin changes from +156 to −232 m³ with the diagonal frame. Keep the original table for reproducing the geometry study.

## Fit, failure and cooling are separate tests

| Guarded comparison | Ø17 × 115 m | Ø16 × 130 m |
|---|---:|---:|
| Working-fluid capacity with 24 cells | 2,098 m³ | 2,117 m³ |
| Lost single full tank, twelve unsplit slots | −291 m³ | −306 m³ |
| Lost one full half, split slots | +156 m³ | +150 m³ |
| Lost both full halves in a single slot | −314 m³ | −323 m³ |
| Geometric aft disk for the modeled hardware | Ø16.74 m | Ø16.57 m |
| All hot fins, forward disk only / both disks | 136.18 / 131.46 MW | 137.60 / 133.59 MW |
| Weaker guarded bank, both disks | 62.40 MW | 63.41 MW |
| Legacy split-cell load control, departure / braking | 98.68 / 37.85 MW | 99.87 / 38.27 MW |

The clearance probe uses 50 mm inflated tank meshes and a conservative cabin fittings envelope (radius 6.185 m, x=18.21–40.79 m). The tank radius has been backed off 32 mm at the same slot centers from the earlier analytic packing, leaving about 150 mm total forward-shadow residual on the complete modeled envelope. The limiting points are now the fin tips. No guarded cell surfaces intersect another guarded cell or the cabin/axial/fin proxies. The guarded nominal axial gap between habitat and tanks is 0.26 m; no actual service interface is fitted. The model uses the authored outer profile for the cabin and has no feeds, mounts, frame sizing, drive or energy-source volume. The blue envelopes are **working fluid**, not antimatter.

The aft disk covers modeled hardware in the reversed 1° geometric check at the 150 mm allowance. The fore disk and its mounts are excluded from that sizing control; the shorter layout is tank-limited and the longer layout is limited by the conservative habitat fittings envelope. The disk is shown to test reverse shadow and cold-sky occlusion. It does **not** close the turn, protection, or drive-clearance question. In particular, the full disk occupies the axis; adding it is not an interface solution for axial exhaust.

The all-fin and bank values are direct-sky exposure estimates from cosine-weighted rays against the guarded meshes, for 1,300→1,250 K with the prior emissivity and seam losses; the weaker alternating four-fin bank has a 5% derating. The finer sampling row changes all-fin results by less than 0.10 MW with both disks. That is a repeatability check, not an uncertainty bound. The legacy load uses +40 t illustrative retained mass, 0.65c physical exhaust, 50% conversion, 0.50c cruise, the straight braking control and one full cell trapped, with only 5 MW and 0.25 ppm of modeled jet power. Cryogenic and cabin loops, real source heat and radiation/dose remain unvalidated.

The short layout is the better next geometry because it preserves the single-half margin without 15 m more hull. **One half can be lost only if it really is independent.** If the whole slot can fail, the short layout still lacks 314 m³. Neither adding the aft disk nor having nominal heat margin changes that. Next distinguish independent and shared service paths, price retained frame and interfaces, and examine stopping geometry separately. The [paper sizing comparison](r5-habitat-hull-screen.md#axial-cell-split-single-half-and-common-pair-faults) is a control with the original, larger radii and is not the measured mesh result.

## A trapped cell also shifts the center of mass

The volume screen does not prove that the ship remains balanced. Keep other dry and consumable source mass centered and draw the usable working fluid equally from 23 healthy halves. This is a first-moment control, not a measured mass distribution or a fitted trim system.

| Layout | Full trapped half / ring radius | Off-axis center of mass: start / halfway / end | Uncompensated torque for centered 0.10 g thrust |
|---|---:|---:|---:|
| Ø17 × 115 m | 87.4 t / 5.57 m | 0.306 / 0.619 / 1.148 m | 0.363 / 0.435 / 0.478 MN·m |
| Ø16 × 130 m | 88.2 t / 5.04 m | 0.275 / 0.558 / 1.034 m | 0.331 / 0.397 / 0.436 MN·m |

Halfway is halfway through the ideal constant-proper-acceleration burn on the ship clock. At proper-time fraction `f`, mass is `M=(dry+Z) × 2.851835^(1−f)` for trapped mass `Z=C/24`. Each healthy half has `b=(M−dry−Z)/[23(1+k)]` with `k=(gamma(0.65c)−1)/0.50`. The lateral first moment is `r(Z−b)`; divide by `M` for the offset, or multiply by 0.980665 m/s² for centered-line torque. Symmetric nominal draw in this ledger gives zero lateral moment by construction.

Keeping a full opposite half as ballast would restore lateral balance in the symmetric toy model but has the same volume cost as retaining two full halves. For the 115 m hull the existing volume margin buys at most **29 t** more retained liquid, not the 87.4 t needed for that full counterweight; spending the entire 29 t opposite still leaves a 0.72 m endpoint offset. Neither this calculation nor the 1° geometric screen authorizes a changed attitude or establishes an available thrust line. Add phase-dependent lateral moments and fitted masses to the frame and braking checks before selecting a frame material, fault case or thrust arrangement.

## Reproduce

```sh
blender -b -t 4 --python-exit-code 1 \
  -P tools/check_split_layout.py -- /tmp/orion-split
```

Verified with Blender 4.3.2. The command creates the mesh/ray JSON, the 115 m render and its compressed editable scene from scratch. No older Blender file is required.
