# Orion split hull · frame and backlog review

**Keep the Ø17 × 115 m exterior for film continuity. Test Ø19 × 115 m as a separate engineering candidate.** Once the study charges frame stock, interfaces and a reverse disk, the earlier single-cell reserve disappears. Ø19 m is the first half-metre step tested that recovers it. No trial closes the common-slot fault. Structural integrity remains unproven.

The [mission basis](mission-habitat-basis.md) takes precedence over the [older production backlog](exterior-design.md#production-backlog) and [R1 roadmap](roadmap.md). Keep the four crew, Ø12 × 22 m H1, 0.10 g, 0.50c, 4.37 ly and self-contained stop. Higher accelerations below are overload comparisons at fixed instantaneous mass.

## What changes the decision

[60 combinations](evidence/split-frame/frames.csv) · [Blender inputs](evidence/split-frame/inputs.json) · [Sensitivity results](evidence/split-frame/bounds.csv)

| Nose Ø × length (m) | Braces crossing guards | Single / paired trapped margin (m³) | Extra retained mass limit, single (t) | Ideal global critical load / departure force |
|---|---:|---:|---:|---:|
| 16 × 130 | 12 | −258 / −732 | −59.1 | 1.91 |
| 17 × 115 | 0 | −232 / −702 | −53.1 | 2.55 |
| 18.5 × 115 | 0 | −29 / −615 | −6.6 | 2.25 |
| **19 × 115** | **0** | **+44.6 / −583** | **+10.2** | **2.16** |
| 19.5 × 115 | 0 | +120 / −551 | +27.5 | 2.08 |
| 20 × 115 | 0 | +199 / −516 | +45.5 | 2.00 rounded, below 2 |
| 21 × 115 | 0 | +364 / −444 | +83.2 | 1.85 |

Each row uses the same braced concept with full assumed bending participation. Negative margins indicate an inventory that cannot be loaded. Associated force and temperature-budget rows describe demand only. Increasing diameter raises both capacity and departure load. At Ø19.5 m, half the assumed rail stiffness leaves a ratio of only 2.002. At Ø19 m, 25% participation gives 1.94 and 50% gives 2.08. The minimum effective share of the added H1 bending stiffness for a ratio of two is 31.8%. **The model has no shear web or measured joint stiffness to justify this share.** Two is a comparison target inherited from the [bridge exercise](cabin-bridge-sizing.md), with no certification meaning.

### Load path and failure of the first concept

The [Blender probe](../tools/check_split_layout.py) retains the axial envelope. Orange members in the generated trial are twelve Ø180 × 8 mm tubular rails on a 6.06 m radius, clocked between cell axes, seven Ø100 × 4 mm intermediate ties at 3 m pitch and two Ø240 × 10 mm end rings. Tie centres run from x=20.5 to 38.5 m. End planes are x=18.21 and 40.80 m. Two sets of twelve Ø240 × 10 mm diagonal tubes connect those planes to the spine at (x, radius) = (14.21, 1.20) and (44.80, 1.80) m. These replace the old decorative bay datums in the trial. The aft ring extends beyond the previous fittings box. The checks include its vertices. The height of an end ring leaves only 5 mm radial allowance to the old 6.185 m radius.

- The probe checks member surface intersections against the H1 shell, fins and 50 mm inflated cells. It checks the forward and reverse shadows at 1°. New widths inset fin tips by 1 mm because the control mesh reports 149.96 mm where the earlier text rounded to 150. The Ø19 result is 150.96 mm. This tiny surplus does not cover deformation or alignment errors. Member ends meet proxy solids intentionally. There is no joint cut, hatch, plumbing or installation clearance credit.
- At Ø19 the original flat Ø180 × 8 mm radial spoke trial puts ~212 kN transverse load on a 5.31 m cantilever. Linear beam theory returns 6.31 GPa and 9.42 m tip motion, outside the small-deflection regime. Reject this idealization. With diagonals, equivalent peak fore/aft member loads are 333/309 kN, ideal pinned ratios 2.51/3.13 and regular-polygon hoop stress magnitudes 69/60 MPa. The 3 m rail ratio is 5.81. Losing a tie to give a 6 m span reduces it to 1.45.
- Aft thrust pushes through the aft frame, tank saddles, aft adapter and H1 to the forward pickup. A flip preserves that sign in ship coordinates. A forward brake pushing aft reverses the cut inventory. Pulling aft from the tail instead places the forward stock in tension. The axial spine is a reserved contour. Tank saddles, thrust joint, shield attachments and the R0 pickup have no validated connections. The 12 aft diagonals intersect guarded cells on the Ø16 × 130 m alternative. Do not copy the arrangement there.

### Structural method and limits

[Calculation](../tools/check_split_frame.py) · [Member loads](evidence/split-frame/connections.csv) · [Station ledger](evidence/split-frame/stations.csv) · [Phases](evidence/split-frame/phases.csv)

The uniform stock radius is 0.75 m. Stepped radii are 1.20, 0.75, 1.80 and 0.90 m, changing at x=18.21, 40.80 and L−4.8 m. Use ideal isotropic proxies of 70 GPa and 2,700 kg/m³ for aluminium, 200 GPa and 7,850 kg/m³ for steel. The Ø19 comparison gives critical-load ratios of 0.147 for uniform 10 mm aluminium, 0.409 for stepped 10 mm aluminium, 0.757 for stepped 20 mm aluminium and 0.574 for stepped 5 mm steel. The ring and diagonal cases credit the same ideal composite H1 section. The diagonal case carries more connection mass.

For each constant section propagate displacement and slope under y″ = −P y/(EI), starting at zero displacement and unit slope. Locate the first zero at the opposite pin by bisection. The uniform control recovers [π²EI/L²](https://ocw.mit.edu/courses/2-002-mechanics-and-materials-ii-spring-2004/bc25a56b5a91ad29ca5c7419616686f7_lec2.pdf#page=12). The comparison imposes the full end force along the entire column, separately from the station loads. Axial shortening uses Σ(PL/EA), about 81 mm for the braced Ø19 trial. The 6 m local-column result in the CSV assumes real lateral restraint at both ends of each span. Internal rings alone cannot pin the whole ship in space.

The departure axial force is 4.825 MN. The peak absolute edge stress proxy combines P/A and |M|/Z on each section and reaches 86.3 MPa. At 0.50 g and 1 g the ideal global ratios drop to 0.432 and 0.216. These are screening loads. A free accelerating vehicle needs distributed inertial and follower loads, shear compliance, joint rotation and mode shapes. Local shell instability, imperfections, yield, combined pressure, torsion, vibration, fatigue, slosh, thermal strains and impact damage are unresolved. See [NASA SP-8007 Rev 2](https://ntrs.nasa.gov/citations/20205011530) for the separate shell buckling problem.

### Mass, feed and trim

- Start from the [split control](r5-split-layout.md), including the nominal +40 t H1 increment and 5% installed-capacity tank charge. Assume no replacement credit against the old length allowance or other undetailed mass. This can overstate the increment. Add 31.57 t of spine and rails, 13.09 t of rings, diagonals and joint allowance (25% of longitudinal stock), and 55.11 t for the Ø18.73 m aft control at the same 0.2 t/m² sensitivity as the forward screen. Dry mass is 488.06 t. Reconcile actual parts before spending any of the headroom.
- Use the existing straight 0.65c exhaust and 50% conversion ledger. At 1 t/m³, required volume is 4.371206 × dry tonnes + 5.371206 × trapped tonnes. Of 2,805.94 m³ installed, 2,761.39 m³ are required for one trapped cell. The maximum isolated inventory is 125.21 t against 116.91 t per cell. An isolation boundary may strand only 8.29 t beyond that cell. A shared manifold or common support losing both halves removes this credit. Require separate withdrawal, isolation, power, sensing and failure containment before treating a half as independent.
- For each phase the mass ledger keeps source equivalent separate from working fluid. At departure they are 1,670.80 and 2,761.39 t. Source location is unknown. Moving that entire placeholder from x=29.5 to 110.2 m changes launch axial centroid from 51.43 to 78.83 m. The force through the x=40.8 m cut with aft push changes from 1.756 to 0.117 MN. Station masses are lumped at section midpoints, shell increments at the respective screens, H1 at x=29.5 and residual dry mass at 110.2. The two pickup lumps split all ties and interface allowance equally. Each cut is just aft of all co-located masses. Rows at the same x share the cut result.
- With all other mass centered, one full cell at 15° azimuth and equal healthy draw, lateral offset grows from 0.321 m at brake onset to 1.231 m at end. Centered-line torque grows from 0.544 to 0.730 MN·m. The end value is the limit immediately before thrust cutoff. Cells A and B have different axial positions. The CSV tests both. No trim authority is credited.

## Remaining backlog by subsystem

| Gate | Finding and next required evidence |
|---|---|
| Hot, warm and cold loops | Ø19 braced mesh gives 154.59 MW all-on, 73.39 MW guarded weaker bank and 54.99 MW after removing its strongest remaining fin. Margins are +16.03 MW departure, +21.56 MW braking and +3.15 MW damaged braking. Adding braces changed no sampled sky ray at the fine grid. With the 5 MW base load, permitted deposition is only 0.280 ppm of 534.25 TW jet power. At 1 ppm the deficit is 384.66 MW. Fit headers, test transients and net exchange, then close independent cabin and cold loops. |
| Braking, forward and reverse shadows | The old 5.08 m forward clearance radius overlaps the new nose radius by 4.42 m. The full aft disk obstructs the axis. Covering even the forward disk in reverse would require Ø23.31 m aft at 1° plus 150 mm, far above the charged Ø18.73 control. Reprice both mass and sky after a real stop and turn layout. At 1° the pointing translation at 22/100 m is 0.384/1.746 m before mechanical error. |
| Passive shield and route | Scaling the [uniform capped exposure](capped-baseline-loads.md) by area gives 319 kW peak incoming gas power and 502 GJ incident dust energy on a continually forward Ø19 disk. Deposition, secondaries, large grains and flank exposure need the route column, layer stack and turn history. At 0.10 g the two burns alone require 3.00 ly for 0.50c and 25.07 ly for 0.90c, from 2c²(γ−1)/a. The latter cannot fit the reference trip. |
| Active shield, three reserves and optics | No fitted coil or sensor on this mesh. Retain the [paired transport checks](r1-material-transport.md) and 140 MeV benchmark before the separate 145.15 MeV mission evaluation. No protection credit for backup switching, neutral grains or passive warning. Need matched material geometry, failed-channel data, quench behavior, target distribution and warm-background response. |
| Power and source | The [compact source study](r5-drive-radiation.md) remains adverse. The ledger assigns mass only. No containment, life, escape fraction, nozzle, standby or crew-dose result. A departure assist would still leave 1.692 MN at brake onset. |
| H1, stores and access | Four crew × 15 Julian years = 21,915 person-days. [Food rates](mass-and-stowage.md) give 14.68 t dry **or** 40.10–52.38 t packaged and 103–138 m³. If the upper packaged mass replaces the entire +40 t allowance it already exceeds Ø19 headroom by 2.19 t before shell or equipment growth. Record the original food credit first. Reconcile water, waste, spares and life support once, with locations. |
| Film and crew operations | Keep the 115 m film model separate. H1 galley and section checks reran. The four-person cutaway, flight station, protected access, repair route and 15-year operations remain open. No P2 finish changes in this audit. |

### Equipment route in H1

The [Blender transfer test](../tools/check_h1_transfer.py) sweeps a 1.77 × 0.80 × 1.00 m box in ship XYZ. Each straight move uses the full swept box against evaluated mesh triangles. [Contacts](evidence/split-frame/transfer.json) show the inboard approach touching the service collar and closed guard. Rotating the footprint also hits the spine. The mirrored opening hits the uncut galley slab. The original side approach hits a fixed guard.

The separate trial pivots the three +Z guard bars out by 90° about x through (y,z)=(2.82,0.75) m. Stage the box at (28.35,2.2,1.65), move to z=0, lower to x=31.35 and exit to z=2.0. All three translations clear the visible set in this open pose. The turn itself, a real hinge, gate interlock, hand clearances, hoist, operator access, omitted liners and pressure seals remain untested. This is one equipment route through a cutaway. It cannot establish independent medical access or safe evacuation.

## Reproduce

Run from the root with Blender 5.2 and Python 3. The default split probe remains unchanged. The optional drawing writes an editable trial and PNG locally. The CSVs and compact inputs are sufficient for the numerical rerun.

```sh
B=${B:-blender}
out=renders/design-audit
mkdir -p "$out"
"$B" -b -t 4 --python-exit-code 1 -P tools/check_split_layout.py -- "$out" --frame-sweep --draw-frame
python3 tools/check_split_frame.py "$out/frame-sweep.json" "$out/results"
python3 tools/test_split_frame.py "$out/frame-sweep.json"
"$B" -b models/habitat-h1/Orion-H1.blend --python-exit-code 1 -P tools/check_h1_transfer.py -- "$out/results/transfer.json" --save-trial "$out/H1-transfer.blend"
diff -r docs/evidence/split-frame "$out/results"
```

With only the checked-in evidence, run `python3 -m unittest tools.test_split_frame` and `python3 tools/check_split_frame.py docs/evidence/split-frame/inputs.json renders/design-audit/numeric`. Ray results may differ slightly across Blender builds.
