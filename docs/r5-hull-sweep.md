# Orion R5: shield diameter, ship length and isolated reserve sweep

**Recommendation for the next geometry comparison, not a selected vehicle:** try **Ø16 m × 100 m** with the tank bay ahead of the hot bay; keep **Ø16 m × 90 m** as the compact control and **Ø14 m × 120 m** as the narrow control. The sweep finds cases that pass an explicit working-volume and illustrative heat screen, not proof of propulsion, radiation protection, source stowage, or even a collision-free geometry. The current R5 scene is unchanged.

## Search space and guardrails

The mission is first arrival, entirely onboard stopping, 0.50c cruise and 0.10 g, with nose-forward 35° braking. The screen varies Ø10–18 m nose disk, 56–140 m hull length, 4–12 equal tank cells, 10–60 m tank-bay length, bay order, 1,000 or 1,300 kg/m³ working-mass density, 0.50/0.65/0.75c physical exhaust, 1,200/1,300/1,400 K hot face and assumed direct-sky fraction 0.40/0.54. The 82,140 evaluated cases are the combinations left after screen prerequisites, such as a minimum 20 m hot bay and positive mass equations; they are not 82,140 unique ships or CAD runs. Straight-flip and exposed departure tanks remain separate studies, not mixed into this protected whole-working-load sweep.

The forward systems keep 26.2 m and the aft services allowance is 4.8 m. Between them there are two non-overlapping bays, a tank ring around an assumed 2.05 m central keep-out and eight straight radial hot fins. Both taper inside the simple 1° geometric shadow with 150 mm radial allowance. Tank radius is limited by the protected radius and adjacent-cell spacing; each capsule gets a 50 mm inward envelope allowance and 90% fill. Only the working fluid has a volume, and that volume is sized for the modeled trajectory. Headroom is unused bounding volume, not verified bay or tank capacity.

Dry mass has explicit sensitivity placeholders: 112.45 t at the old reference plus 0.2 t per added m² of frontal screen, 0.6 t per added hull metre, 10 kg per net added m² of hot fin, and 50 kg per m³ of working-liquid capacity actually required. The selected width is a disk diameter, not a promise of useful free space behind it. The disk number is a mass debit, not an actual protection thickness. The temperature, direct-sky fractions and tank structural mass are hypotheses, not material selections. Radiator estimates retain the previous emissivity, profile decline and 5% one-bank debit.

## Representative cases

Reference rows use 1,000 kg/m³, 1,300 K, assumed sky factor 0.40, 50% jet conversion and bounded trapped inventory following verified distribution at brake onset (except where noted). Both retained unusable fluid and the extra consumables required to carry that fluid are included. No reserve is credited for radiation exposure or unverified delivery paths.

| Disk × length | Case | Working volume required / geometric capacity | Departure mass | Hot emission area | Indicative thermal margins (departure / one bank braking) |
|---|---|---:|---:|---:|---:|
| Ø10 m × 56 m | Existing reference: no room for both new bays | — | — | — | — |
| Ø14 m × 120 m | 0.65c exhaust, 10 cells, 50 m tanks then 39 m hot | 1,964 / 1,966 m³ | 3,444 t | 1,984 m² | +7.4 / +5.3 MW |
| Ø16 m × 90 m | 0.65c exhaust, 12 cells, 35 m tanks then 24 m hot | 1,725 / 1,892 m³ | 3,042 t | 1,756 m² | +6.2 / +4.2 MW |
| **Ø16 m × 100 m** | **0.65c exhaust, 12 cells, 40 m tanks then 29 m hot** | **1,818 / 2,110 m³** | **3,206 t** | **2,061 m²** | **+18.0 / +10.0 MW** |
| Ø16 m × 100 m | 0.65c exhaust, 10 cells, 29 m hot then 40 m tanks | 1,980 / 2,003 m³ | 3,472 t | 2,385 m² | +28.1 / +15.1 MW |
| Ø16 m × 100 m | 0.75c exhaust, 12 cells, hot first, trapped at modeled fill cap | 1,732 / 1,779 m³ | 3,625 t | 2,385 m² | +2.1 / +0.4 MW |

In the same 1,000 kg/m³, 1,300 K and 0.40 sky slice, **no 0.50c-exhaust case passes** the bounded-inventory volume and heat test, and no **0.65c-exhaust** case passes if a cell can remain trapped at full geometric load. For 0.65c and the bounded-inventory case, raising the working density to 1,300 kg/m³ admits a tight Ø14 × 80 m branch (only 17 m³ model volume surplus). Lowering the temperature to 1,200 K admits an Ø16 × 100 m branch with a different bay allocation and only about 0.08 MW at departure; this is effectively marginal. The 100 m tank-first reference above has an analytic dry-mass allowance of roughly 28 additional tonnes at unchanged assumptions before a volume or illustrative thermal inequality fails. The 90 m control has about 13 t. These are mass-growth sensitivities, not allowances validated for the energy-source installation.

**Independent reserve-only control:** even if departure working mass were stored elsewhere and the new reserve bay blocked no sky, the original fins are not enough once the reserve is carried. Eight equally loaded cells at brake onset need about 264 m³ of dense working fluid before hardware in the 0.65c-exhaust model. The same 5 MW + 0.25 ppm of jet comparison rises to 45.48 MW at departure and 22.33 MW at braking, against the clean R5 capacities of 38.21 and 18.06 MW. Adding 10 retained tonnes raises those comparative loads to 49.08 and 23.87 MW. This is a separate brake-reserve inventory check, not a smaller tank for the entire departure load.

## Numerical gates for evaluated geometry

For the two tank-first 0.65c controls, preserve the originally modeled loaded mass and temperature profile when comparing to these figures. The second power is the **weaker of two banks after the 5% debit**, not half of any reported global average. If area or load changes, recompute the cutoff.

| Tank-first variant | Minimum all-on departure rejection | Minimum guarded weaker-bank brake rejection | Equivalent weighted direct-sky fraction, all / weaker bank |
|---|---:|---:|---:|
| Ø16 × 100 m | 92.03 MW | 42.25 MW | 0.3346 / 0.3234 |
| Ø16 × 90 m | 87.57 MW | 40.35 MW | 0.3737 / 0.3624 |

The fraction in the weaker-bank column is before deducting capacity; apply the 5% debit once to that bank's rejection. These are legacy jet-deposition demands, not allowances for additional non-jet heat or success at the crew-dose gate.

The radiator-first 0.75c row is only marginal when a cell is capped at **144.37 t**, i.e. required installed working volume divided by 12. It is not a pass if a nominal cell is allowed to hold the geometric maximum of **148.26 t**. Re-budgeting the retained liquid and consumables at that fill gives a **−0.28 MW** guarded brake margin, or **−0.43 MW** when the placeholder tank structural mass is charged for all of the geometric capacity. Both keep the same nominal radiator view assumption. The balanced 0.65c cases do not use this full-cell assumption.

## Why this is not a closure

- At brake onset, balanced fill limits one trapped cell to about 46 t of working fluid in the recommended row. This requires distribution and isolation that are not established. The full-cell sensitivity instead assumes an isolated cell keeps its whole *modeled installed and capped* capacity aboard, regardless of earlier transfers. The full-cell branch is much harder; do not describe the balanced case as unconditional one-cell fault tolerance.
- For an expelled working mass W and q = (γₑ−1)/η, the vehicle expels mass (1+q)W. For straight/canted powered-leg ratios R, the working mass needed per tonne retained is (R−1)/(1+q). Use αᵦ for braking, αᴅ for both powered phases. If the unusable mass at brake onset is Z, needed departure working mass is Z+αᴅ(M_dry+Z). Solving Z=(required brake-only working mass plus Z)/N for a guaranteed balanced fill yields Z=αᵦ M_dry/(N−1−αᵦ). For a full-capacity cell use αᴅ in its place. Tank mass feeds back into the dry mass. The fuel-equivalent source mass is carried in the propulsion ledger; its physical dimensions, containment and added shielding are still unallocated.
- The heat screen assigns 5 MW base load and 0.25 ppm of **jet kinetic power** to the ship. It gives the extra non-jet source energy zero heating credit by assuming it escapes, not by demonstrating a route. At 50% conversion the non-jet power equals the jet power; in the preferred row the residual departure thermal margin is only on the order of **0.05 ppm** of the non-jet power if everything else remains unchanged. This is not a material efficiency, a safe dose, or a claim that the source fits.
- Beam/jet paths, structural joints, added forward footprint and dust collection, actual view factors, shield and cabin volumes, integrated supply paths and reserves are open work. The preferred hull therefore stays a bounding box until a cheap evaluated-geometry overlay and ray check reproduce the predicted capacity and view factors. Keep the existing 56 m hull as a comparison, not a constraint.

Reproduction: [enumerator](../tools/sweep_r5_hull.mjs) and [machine-readable results](evidence/r5-hull-sweep/summary.json).
