# Orion: early hull sizing around the enlarged habitat

The [fixed habitat](mission-habitat-basis.md) is Ø12 × 22 m nominal, with Ø12.37 × 22.58 m exterior fittings to check. The new aft envelope starts at x≈41.1 m in this calculation, at the end of the habitat envelope with no installed interface clearance credited. Keep four crew, 0.10 g and 0.50c. This is a comparison for selecting meshes; it is not a new measured Blender prototype.

## Compare width with length

The Ø16 × 115 m stretch recovers the old bay lengths but not their capacity. Its tanks sit farther down the 1° geometric shadow, so the 40 m bay holds about **1,936 m³ instead of 2,110 m³**. The stretched hull needs about 1,899 m³ even with no habitat mass increment. There is only **3.62 t** of additional retained mass before the working-fluid volume inequality goes negative in this model.

| Shield diameter × hull length | Tank / fin axial length, m | Working-fluid capacity / requirement before habitat mass increment, m³ | Extra retained-mass ceiling, t | At +20 t: volume / departure heat / weaker brake bank margin |
|---|---:|---:|---:|---:|
| Ø16 × 115 m | 40 / 29.1 | 1,936 / 1,899 | 3.62 | −169 m³ / −1.83 MW / +1.24 MW |
| Ø17 × 115 m | 40 / 29.1 | 2,276 / 1,976 | 29.10 | +94 m³ / +6.90 MW / +5.56 MW |
| Ø16 × 130 m | 50 / 34.1 | 2,290 / 2,014 | 26.87 | +71 m³ / +4.18 MW / +4.35 MW |
| Ø18 × 115 m | 40 / 29.1 | 2,642 / 2,057 | 51.42 | +379 m³ / +15.48 MW / +9.81 MW |

Reproduce from the [hull sweep](../tools/sweep_r5_hull.mjs): tank-first; replace station 26.2 with 41.1 m and use fin length `L - 45.9 - lt`; select twelve capsules, 1,000 kg/m³ density, 0.65c nominal exhaust, 1,300 K, 0.40 direct-sky proxy and balanced brake-onset inventory. Add the net retained habitat/frame increment once to the dry mass excluding tanks (`m0`); compact habitat mass is already in that ledger. Its modeled marginal costs are 10.29 m³/t, 0.493 MW/t at departure and 0.211 MW/t on the brake bank. The +20 t case is a sensitivity, not a habitat mass estimate. Use the same ideal 35° cant and 50% conversion only as bookkeeping: the old forward path fails the larger-shield geometry. The heat proxy does not include real source deposition or crew dose.

## A straight flip does not remove the tank-fault gate

Run the [straight-brake control](r5-separated-bays.md#straight-brake-control-before-sizing-an-aft-shield) at +20 t retained habitat/frame mass. Unlike the balanced sweep above, charge tank mass against all installed capacity, not only loaded fluid. Add no aft protective mass yet. Measure the effect of one geometrically full equal cell becoming inaccessible at brake onset, with its mass retained. For 1,000 kg/m³, cubic meters and tonnes are numerically equal, so use installed capacity divided by twelve for trapped mass. The working-fluid requirement is 4.371206 times retained dry mass plus 5.371206 times trapped mass. The balanced comparison instead uses 1.134837 × dry / (11 − 1.134837) for trapped mass.

| Shield diameter × hull length | Volume margin, balanced / full retained cell | Max independently trappable mass, before / with +20 t additional retained aft hardware |
|---|---:|---:|
| Ø16 × 115 m | +433 / −248 m³ | 115 / 99 t |
| Ø17 × 115 m | +650 / −167 m³ | 159 / 142 t |
| Ø16 × 130 m | +643 / −178 m³ | 158 / 141 t |
| Ø18 × 115 m | +886 / −79 m³ | 205 / 189 t |

A straight flip buys room with balanced inventory but **none of these four cases passes the full-cell test even before the aft shield**. The caps are arithmetic limits, not demonstrated isolation or policy. The first mesh pair is **Ø17 × 115 m versus Ø16 × 130 m**, with Ø18 × 115 m as the higher-margin sensitivity. Fit the actual habitat interface, guarded tanks, full forward and reverse shadows, radiator views and load paths; then retest with a stated maximum trapped inventory and the measured habitat/frame mass. Aft protection and source fit are still open. Keep the compact study and film meshes unchanged.

## Axial cell split: single-half and common-pair faults

Keep twelve radial slots but split each working-fluid envelope axially in two. Use the same worst-end inner radius for both halves, a 0.40 m central interface plus one extra pair of curved ends per slot, and the same outer end allowances. **+40 t** retained dry mass means +20 t habitat/frame and +20 t aft allowance on paper, not measured hardware. Charge tank mass on all geometric capacity as in the straight flip control above. This is a working-fluid volume comparison, not a brake selection or allowance for fitted isolation hardware.

| Shield diameter × hull length | Split capacity | One full half trapped | Both full halves trapped | Max total inventory in one shared fault domain |
|---|---:|---:|---:|---:|
| Ø16 × 115 m | 1,877 m³ | +65 m³ | −355 m³ | 90.3 t |
| Ø17 × 115 m | 2,202 m³ | +213 m³ | −279 m³ | 131.5 t |
| Ø16 × 130 m | 2,235 m³ | +216 m³ | −284 m³ | 133.4 t |
| Ø18 × 115 m | 2,551 m³ | +374 m³ | −197 m³ | 175.9 t |

Use the existing twelve-slot inner radius `r` and tank bay length `lt` in `C = 24 × 0.9 × π × r² × ((lt − 0.10 − 0.40)/2 − 2r/3)`. For the 1,000 kg/m³ control, `W = 4.371206 × (m0 + 40 + 0.05C) + 5.371206 × Z`, with trapped mass `Z = C/24` for one full half and `C/12` for both. Compare `C − W`; solve `W = C` for the shared fault-domain cap. Comparing 14, 16, 18 and 24 smaller capsules around the circumference instead gives about −199 to −321 m³ for Ø17 × 115 m and −216 to −348 m³ for Ø16 × 130 m. Repacking the ring does not pass this control.

For the preferred pair the common-fault cap is about **72% of a full pair at brake onset** before further additions. This is another sensitivity, not an operating rule: it requires a verified inventory limit and a worst-case distribution, not an average across the bay. Even with the axial split, the full-pair case fails. Model the shorter Ø17 × 115 m first and retain Ø16 × 130 m as comparison. Make shared failure domains visible and check installation, both shadow directions and bank sky views; do not treat two nominal boundaries as independent if they share a line, controller or local damage exposure. The table says nothing about energy-source fit or shielding performance.

For the habitat mass ledger, keep initial, brake-onset and arrival inventory distinct. Consumption by itself does not move mass off the ship; only a specified external loss changes the retained mass between burns. In the ideal straight control, each extra tonne carried through both burns adds 4.371 t of working fluid before tank feedback; if it actually leaves after acceleration and before braking with negligible impulse the control adds 1.135 t instead. Do not book the dry food proxy as new mass until checking what the compact ledger already includes.
