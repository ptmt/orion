# Orion R5: whole-ship envelope and thermal rebalance

**New working study: 5.00 m circular shield radius.** Pilot configuration: keep the 56 m axial reference, use eight 25 m hot blades totaling 730 m², two independent groups of four, four berth envelopes and stepped midship stores. This is a dimensioned candidate on the evaluated R1 scene, not an installed ship. Do not replace the validated inputs or editable R1 file with the render.

![Blender engineering view of Orion R5, with a larger bronze screen, teal midship stores, blue cabin radiator envelope and eight hot blades](evidence/r5-layout/Orion-R5.webp)

## Stations and envelopes

| System | R5 candidate or retained reference | Open gate |
|---|---|---|
| Nose screen | Circular Ø10.00 m, 78.54 m², x ≈ 0. Added rim is +20.45 m² (+35.2%) over Ø8.60 m. | Real areal mass, thickness, stack, heat/mounts, secondary transport. Greater area also sweeps more material. |
| Fore brake | Keep 35° cant and x = 2.25 m. Move four outlet-envelope centres r = 3.70 → 4.40 m. | A load-rated connection and complete plume/heat geometry. The nominal housing meshes clear archived visible surfaces; no fitted brackets or supplies. |
| Magnets and cold radiators | Keep the prior compact bare D and the 18.60 m² pair of cryocooler panels at x = 12.0–18.2 m; A/B/C remain hidden. | Repackage all four with supports/leads. Field coverage, 20 K load, backup readiness, particle heat, and shield-dose response remain open. |
| Dedicated cabin heat sink | Two nominal envelopes 6.50 × 2.86 m, x = 11.65–18.15 m, y = ±3.20 m; each has 18.59 m² outward area. | Heat, moisture and peak loads; hydronics, fault independence, absorption and inward exchange. |
| Cabin and stores | x = 18.50–26.20 m, Ø6.0 m max outside, 175.57 m³ gross / 145.15 m³ screened upper bound before fittings. Stores occupy accepted cells within x = 18.65–26.05 m, up to ~9.13 m across. | Real pressure shell, habitable layout, loading access, equipment, spares, waste retention and food lifetime. |
| Hot system | x = 26.20–51.20 m; roots r = 2.00 m, outer edges taper from r = 4.05 to 3.60 m. Eight blades at 35° + 45° × i. | Fore and aft heat inputs, two isolated supply/returns, supports, temperature and pump installation. |
| Rear drive and energy | Keep x ≈ 52–56 m drive reservation and the existing aft energy-bay proxies; no validated source mass or envelope. | Actual thrust/heat split and propulsion feasibility. Energy source and containment remain explicitly fictional, not sized hardware. |

In 41 x-sections of the ±0.20 m guarded brake proxy, the old centres overlap the new outline by **616 mm**. The radial move recovers **84.3 mm**. Moving the old-radius housings aft 1.50 m instead gives 83.7 mm in the same proxy, and the moved housings also show no nominal surface hits. Keep both fit options; the render uses the radial move. Do not increase cant simply to clear the disk: preserving 35° keeps the same ideal trajectory and phase mass ratios. Neither choice has a connected, load-rated mount or continuous plume-clearance calculation.

## Cargo and pointing

The four stepped shoulder pods re-run at **153.67 m³ geometric / 122.93 m³ at 80% packing**, versus 55.61 m³ on the Ø8.60 m study. This keeps only cells whose padded envelopes avoid the visible R1 mesh. It fits the 90–120 m³ historical [four-person food reference](r1-heat-and-crew-audit.md) geometrically at **1°**, with only 2.93 m³ above its upper end. The same accepted cells fall to **116.8 / 102.8 / 83.6 m³** if the geometric incidence envelope is enlarged to **1.15° / 1.50° / 2.00°**; these are projections, not repeat clash or handling checks. Four is worth developing, not certified. Two is the fallback. No aft cargo pockets are needed for this particular comparison.

At 730 m² the nominal hot geometry leaves **+458 mm** shadow at 1° before the 100 mm test guard; it does not fit the disk at 2°. Do not trade the whole new radius for area: the 870 m² candidate fails even at 1.15°. These are straight-ray screening bounds, not a flight attitude specification or validated dust/ion protection. Re-run the material and coil transport for the new obstacle geometries; preserving geometric shadow proves neither magnet deflection nor crew dose.

## Loaded reference and drive cooling

Use the original ideal 0.50c exhaust and cruise, 0.10 g proper acceleration and braking, 4.37 ly path, 13.02 years onboard, 35° canted braking. Shield-area change alone adds **4.09 t** at the diagnostic 20 g/cm² added-rim column; no material or actual protection thickness is selected. With 7.30 t of trial fins and the old 100 t non-fin/rim placeholder, the modeled masses are **112.45 t arrival / 429.93 t brake onset / 1,289.80 t departure**, not a weighed vehicle or a verified propellant budget. The corresponding nominal thrust scale is **1.26 MN departure / 0.422 MN axial at brake onset**. At the same load pickup, the 0.70 m radial move **changes the moment vector** by about 148 kN·m, opposing the existing moment in this particular comparison; it does not add 148 kN·m to its magnitude. The load-path controls below give the resultant and reactions. Do not count wrapped stores, pumps, new hardware or retained waste twice if already inside the 100 t placeholder.

| Emitting area | 1° shadow before guard | Hot rejection / required at departure | Derated one-bank brake margin | Bank + adjacent arc |
|---:|---:|---:|---:|---:|
| 590 m² | 808 mm | 31.94 / 30.09 MW | −0.12 MW | −3.89 MW |
| 690 m² | 558 mm | 36.44 / 30.31 MW | +1.92 MW | −2.38 MW |
| 730 m² | 458 mm | 38.21 / 30.40 MW | +2.72 MW | −1.79 MW |
| 790 m² | 308 mm | 40.92 / 30.54 MW | +3.95 MW | −0.89 MW |
| 870 m² | 108 mm | 44.44 / 30.72 MW | +5.56 MW | +0.30 MW |

The selected 730 m² control keeps the prescribed 1200–1150 K face profile, ε = 0.90, 1.1% seams, 0.25 ppm drive-heat hypothesis, and 5 MW unallocated heat. The bank-loss result uses the less productive hot bank and a further 5% debit; failed blades remain in place. Cargo solids and warm radiator proxies are counted as occluders, with no reradiation credit. At 730 m² the weaker bank has about **+2.72 MW** after a full bank loss. A bank loss plus loss of a live blade within a two-neighbour arc is **−1.79 MW** relative to nominal brake onset. In the same variable-thrust stopping model, that combined case takes **1.541 ly** from 0.50c instead of 1.499 ly. It moves the brake point about 0.042 ly earlier, or 31 days of nominal coast in the departure frame if known in time. The 870 m² test is the only one here to close both injected faults at nominal braking, but it sacrifices the 1.15° shadow test; 730 m² remains the balanced working candidate. The cold loop and warm loop below are separate and do not spend nominal MW budget by accident. All new hot plumbing power, real heat and incremental mass must be accounted for before any flight claim.

### Fore attachment: keep the aft option first for the next fit

At the R5 assumed brake-onset mass, a single balanced pair applies **210.81 kN axial and 147.61 kN radial inward per housing**. Compare the 30° outlet against the same x = 13.325 m, r = 1.42 m, 45° pickup. Use the [prior frame-control stations](fore-brake-frame.md#compare-one-and-two-frame-bays) with this R5 load, not the older 0.50 g reactions.

| Placement | Moment at first pickup | Front transverse equivalent, one / two bays | Rear transverse equivalent, two bays | Housing box shadow at 1° after 100 mm test guard |
|---|---:|---:|---:|---:|
| Radial, x = 2.25 m, r = 4.40 m (render control) | 1.001 MN·m | 727 / 437 kN | 290 kN | +159 mm |
| Aft, x = 3.75 m, r = 3.70 m | 0.927 MN·m | 684 / 416 kN | 268 kN | +833 mm |

The incompatible old placement gives 1.148 MN·m on the same datum. A two-bay span changes the static force equivalents more than moving either housing. Both candidates still have **−54.25 kN·m** torsion about x; a third contact must close it (about 27 kN at the older illustrative 2.008 m lever). These are not joint or brace allowables. The aft housings overlap the x = 3.615–4.432 m station range, so unmodeled magnets or cold services may eliminate this candidate. Keep the radial render as the control until both attachment paths, hidden hardware, load reversal and supports are checked.

Reproduce with `F = Fx × (1, −tan35° cos30°, −tan35° sin30°)` and `M = (p_outlet − p_pickup) × F`. At bay spacing L, use rear transverse reaction `(Mz/L, −My/L)` and front equal to the difference from the applied transverse force; this pair does not absorb torsion. For a conservative rectangular housing shadow use the larger absolute transverse box extent in each dimension and the aftmost x. This shadow bound is separate from the ~84 mm sampled plume gap.

## Cold and cabin checks, separate from the hot fins

- **20 K magnets:** the R5 view test with 730 m² fins, cargo and the two warm envelopes gives **5.345 kW** direct-to-sky from the 275 K pair. Direct exchange with the 1200 K uniform hot-face control takes roughly **25–26 W** from this. In the separate 400 km, Earth-IR-only case it leaves **4.208 kW**, just **158 W** above the provisional 4.05 kW reference (about **2 W** of extra 20 K lift at the old 81 W/W warm-end factor). The theoretical full-Sun shadow with the nose pointed to the Sun is about **4.80°** including the 100 mm guard and solar half-angle; reflected Earth light and real startup remain unresolved. Keep orbit pre-burn as before.
- **Cabin:** a Blender outward-ray control of the two lower-radius warm envelopes shows no sampled hull crosses at +50 mm and **6.17 kW per panel** at a 285 K emitting face in deep sky, direct only. This is headroom against the 5 kW illustrative load, not a verified cabin rating or redundant installed loop. Earth, hot structures, radiation onto the backs, piping, and the separate colder or active humidity-rejection path are unmodeled. A 285 K radiator alone cannot passively condense below the reference dew point. See the [earlier audit](r1-system-check.md).

**Next decisions:** attach the fore package and size the pressure-neck/frame around real loads; allocate (do not duplicate) protected stores and service mass; run installed radiator/line and particle/heat routing, including a common failure and orbit. Do not claim four-person capacity, propulsion, antimatter containment, or shield survivability from this first closure.

## Reproduce from the editable R1 scene

```sh
scene=models/integration-r1/Orion-Integration-R1.blend
blender -b "$scene" --python-exit-code 1 --python tools/check_r5_layout.py -- /tmp/r5.json
blender -b "$scene" --python-exit-code 1 --python tools/check_r5_brake_fit.py -- /tmp/r5-fore.json
blender -b "$scene" --python-exit-code 1 --python tools/check_r5_warm.py -- /tmp/r5-warm.json /tmp/r5.json
blender -b "$scene" --python-exit-code 1 --python tools/check_r5_cold.py -- /tmp/r5-cold.json /tmp/r5.json
blender -b "$scene" --python-exit-code 1 --python tools/render_r5_layout.py -- /tmp/Orion-R5.png /tmp/r5.json
```

[Measured Blender results](evidence/r5-layout/summary.json) · [Earlier R1 candidate](integration-r1.md).
