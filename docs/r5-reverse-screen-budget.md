# Reverse screen: full-shadow mass check

**A fixed full aft disk fails the baseline mass screen if it must shadow the forward disk at 1°.** All ten measured hulls fail at 0.50c, 0.10 g and one full isolated working-fluid cell trapped. This rejects the full-shadow variant under the existing mass proxy, not the flip maneuver itself.

The [frame study](r5-frame-audit.md) charged a smaller aft disk that shadows the modeled habitat, tanks and fins. It excludes the forward disk. If the forward disk must also be in shadow during braking, the aft radius must reach at least `D/2 + L tan(theta) + 0.15 m` for two centered planes with nominal axial separation `L`. Take the larger of that and the existing aft radius. This is projection geometry, not a damage or radiation model.

| Hull | Charged → full-shadow aft disk | Extra retained mass | Remaining fixed mass | Working-fluid margin | Ideal frame ratio |
|---|---:|---:|---:|---:|---:|
| Ø19 × 115 m | 18.73 → 23.31 m | +30.27 t | −20.08 t | −87.78 m³ | 2.058 |
| Ø19.5 × 115 m | 19.23 → 23.81 m | +31.00 t | −7.10 t | −15.10 m³ | 1.979 |

The new mass replaces the old projected disk charge using the same 200 kg/m² assumption. Only the increment is added to the [coupled ship model](ship-model.md). Existing fin view, frame stiffness, interfaces and all 17 unpriced inputs stay fixed. For an opaque concentric extension in the same plane, added disk area cannot improve the existing direct-sky sample. No new sky rays or material transport were computed. The full disk still blocks the axial exhaust corridor.

### What would have to change

At the same 200 kg/m² and with **all** existing fixed mass allowance spent on the disk, the mathematical angular budgets are at most 0.271° (Ø19) and 0.759° (Ø19.5). These are not available pointing tolerances. Ø19.5 at 0.50° leaves 7.29 t for everything else in this optimistic model. At 1°, spending the same allowance would cap the *whole new disk's* areal mass at about 153 or 184 kg/m² respectively. That says nothing about whether either disk stops debris, how it is supported, or what happens to the forward screen if it is exposed.

Keep 1° and the 150 mm allowance for the nominal comparisons. The next comparison should separate components that must stay shadowed from surfaces that can be exposed during braking, and reserve a real exhaust corridor before tracing rays. Compare a nose-forward brake separately. Do not select either brake, change the film hull or inherit the full-disk assumption as a requirement.

[All ten rows](evidence/reverse-screen/sweep.csv) · [Calculation](../tools/check_reverse_screen_budget.py)

```sh
python3 tools/check_reverse_screen_budget.py
python3 -m unittest tools.test_ship_model tools.test_split_frame
```
