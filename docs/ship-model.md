# Orion ship model

**Detailed interior design follows the [reversible interior requirements](mission-habitat-basis.md#reversible-interiors).** Show both walking surfaces and the changeover during coast. Keep essential services available throughout.

[Edit the inputs](../ship_model.json) · [Run the solver](../tools/ship_model.py) · [Measured hull inputs](evidence/split-frame/inputs.json) · [Regression tests](../tools/test_ship_model.py)

**How much hardware can we add before Orion can no longer stop?** The Ø19 × 115 m control has **10.19 t** of additional fixed mass available. This is a shared allowance for everything missing from the dry mass estimate. A heavier drive raises the working fluid and energy inventory, which in turn raises the required thrust and drive mass. The solver closes this loop before checking each limit.

**Story premise.** Sealed nonmagnetic cartridges store and meter antimatter. Their technology is fictional. Magnets belong exclusively to the radiation shield, with a separate cold stage and power demand. No shielding effectiveness, bulk storage density or containment lifetime is assumed. The ordinary annihilation partner and the fluid expelled for thrust are separate inventories.

See the [17-input register and dry mass reconciliation](ship-inventory.md) before assigning new loads or replacing allowances.

## What to edit

| JSON section | Inputs and treatment |
|---|---|
| `mission` | Four crew, 15-year stores plan, 4.37 ly, 0.50c, 0.10 g. Equal straight burns with a coast. The mission takes 13.02 years aboard. The calculator rejects a speed that requires more distance than available for the two burns. |
| `hull` | Pick a measured diameter and length. Set 0, 1 or 2 full trapped cells. Enter net retained and stores increments in tonnes and unallocated bay volume in m³. The [frame ledger](r5-frame-audit.md) already includes an illustrative 40 t H1 increment, frame, tank charge and both disks. Keep the 12 × 22 m H1 fixed. |
| `drive` | Physical exhaust speed in fractions of c, source-to-jet efficiency and **incremental** engine tonnes per MN of peak thrust. Include all retained propulsion hardware above the existing allowances. Enter its required bay volume separately. |
| `nonmagnetic_cartridges` | Extra retained storage hardware for both source inventories, expressed in kg per tonne of antimatter at launch. Enter their combined required bay volume, standby electric kW and total warm rejection kW directly. These are external requirements on the fictional module. |
| `radiation_shield_magnets` | Extra shield hardware tonnes, total cold-stage load in watts and cooler electrical watts per cold watt. For the [older sensitivity](r1-magnets-and-loads.md), 50 W × 80 means 4 kW electric and 4.05 kW rejected warm. This sensitivity has no connection to cartridge cooling. |
| `thermal` | Fixed hot MW and absorbed ppm of jet power. Enter other warm loads, installed warm capacity in kW and incremental cooling-system mass per MW of warm demand. Include cabin, pumps and relevant losses once. |
| `power` | Other continuous electric kW, installed supply kW and incremental supply tonnes per MW of demand. Include duration-dependent energy reserves in retained mass separately. |

Every `null` is an unknown. The output lists them. The 17 unknown inputs in the default file receive no incremental mass or load charge. The resulting demands are optimistic. A null margin means the budget is incomplete. A known load exceeding a supplied capacity fails even with other loads missing. Electrical input and total rejected heat are distinct entries. Include dissipated electrical power in the appropriate thermal input once. Supply and cooling mass coefficients apply to known demand, with any spare hardware charged separately.

The [nose-forward variant](fore-drive.md) uses separate departure and braking mass ratios and engine ratings. The straight control below remains the default.

## The equation

Let **M** be the mass remaining at cutoff, including trapped fluid. Use tonnes, a 1 t/m³ working-fluid proxy and the [straight propulsion ledger](r5-propellant-budget.md). For cruise speed b and exhaust speed v in units of c, efficiency η and proper acceleration a in m/s²:

```text
γ = 1 / sqrt(1 − v²)
k = (γ − 1) / η
R = exp(atanh(b) × (1 + k) / (γ v))       mass ratio per powered leg
w = (R² − 1) / (1 + k)                    usable fluid tonnes per cutoff tonne
u = k w / 2                               antimatter tonnes per cutoff tonne
f = a R² / 1000                           peak MN per cutoff tonne

B = inherited dry mass + known fixed additions + trapped fluid
e = engine t/MN
s = combined storage hardware kg/t of antimatter
g = e f + s u / 1000

M = B + g M  ⇒  M = B / (1 − g)
```

At g ≥ 1 no positive finite solution exists under this scaling law. Below 1 the ship can still exceed installed capacity. Departure mass is R²M, brake-onset mass is RM and required fluid is wM plus the trapped amount. Launch carries uM each of antimatter and ordinary partner. The two are already included in R²M. In this control the stored energy supplies only the powered legs. Coast retains both inventories and has zero jet output. Auxiliary power generation, endurance and startup transients still need a separate design.

The minimum of the tank, ideal frame and selected hot-loop mass ceilings limits the solution. For a limiting cutoff mass H, extra fixed mass allowed is H(1−g)−B. Negative means a deficit. The engine-only and storage-only outputs each spend the **same** remaining allowance, so do not add them. Bay fit, guard clearance, stores duration and known auxiliary shortfalls are separate checks. They can reject a row even with positive mass headroom.

## What the current geometry allows

| Braced hull | Fluid reserve | Ideal frame ratio | Extra fixed mass | First mass constraint |
|---|---:|---:|---:|---|
| Ø17 × 115 m | −232.0 m³ | 2.55 | −53.08 t | Tank capacity |
| Ø19 × 115 m | +44.6 m³ | 2.16 | +10.19 t | Tank capacity |
| Ø19.5 × 115 m | +120.4 m³ | 2.08 | +23.91 t | Frame |
| Ø20 × 115 m | +198.9 m³ | 1.995 | −1.57 t | Frame |

The frame target of two comes from the [structural comparison](r5-frame-audit.md) and assumes full rail participation. At half participation Ø19.5 already falls to 2.002 before further mass. The solver holds the measured tank and radiator geometry fixed. Widening, moving equipment, changing the drive path or adding fins requires new geometry checks. A bay volume comparison cannot verify placement.

For Ø19, spending every spare tonne on just the engine would allow 2.077 additional t/MN. Spending it all on just storage would allow 11.998 kg/t of antimatter. As an arithmetic test, set the two coefficients to 1 and 5 respectively. Departure rises from 4,920.24 to 4,994.56 t and the remaining fixed allowance falls to **1.04 t**. Neither coefficient represents actual hardware. The [drive fit](drive-fit.md) reruns this trial with separate source sleeves and new sky measurements for an open aft disk.

The [full reverse-shadow check](r5-reverse-screen-budget.md) uses the same solver with a larger aft disk charged as extra fixed mass. Both positive-headroom candidates fail that variant before the radiator sky view is recalculated.

## Energy and heat

The Ø19 control carries 2,761.39 t working fluid, 835.40 t antimatter and 835.40 t ordinary partner. At launch the engine needs 4.825 MN and 534.25 TW of jet power. At 50% conversion the source supplies 1,068.50 TW. The other 534.25 TW requires an escape and deposition model. No radiation safety result follows from this budget.

One ppm of one TW equals one MW. The provisional hot load in MW is 5 + 0.25 × jet TW. Installed rejection comes from the Blender ray samples.

| Condition | Hot demand | Rejection | Margin | Maximum deposition |
|---|---:|---:|---:|---:|
| Departure, all fins | 138.56 MW | 154.59 MW | +16.03 MW | 0.280 ppm |
| Brake onset, one bank | 51.83 MW | 73.39 MW | +21.56 MW | 0.365 ppm |
| Brake onset, three fins | 51.83 MW | 54.99 MW | +3.15 MW | 0.267 ppm |

For example, 0.27 ppm already fails damaged braking while departure still clears. The hot loop cannot pay a warm or cold deficit. The fixed 5 MW continues during coast as a sensitivity. The model tests peak powered heat under constant deposition and does not integrate storage, heat soak, radiator switching, quench events, incoming particle heating or secondary radiation.

## Run locally

Use Python 3 from the repository root. No Blender installation is needed for the saved layouts.

```sh
python3 tools/ship_model.py
python3 tools/ship_model.py --sweep
mkdir -p renders
cp ship_model.json renders/trial.json
# Edit the copy, then run either a single hull or every measured hull.
python3 tools/ship_model.py renders/trial.json
python3 tools/ship_model.py renders/trial.json --sweep
python3 -m unittest tools.test_ship_model tools.test_split_frame
```

The single-hull report includes phase masses, heat, power, volume, unknowns and remaining checks. The sweep changes only the measured hull and keeps the selected fault and user assumptions. Its strongest positive status is **conditional only**. The first open decisions are the incremental dry mass allocation, the cartridge and drive envelopes, and the independent warm and continuous-power budgets.
