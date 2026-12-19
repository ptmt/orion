# Ship model input inventory

**The first mass decision is how much food the inherited budget already covers.** With one full cell trapped, Ø19 needs at least 29.91–42.19 t of packaged food already included. Ø19.5 needs 16.20–28.47 t. Even full food credit leaves Ø17 short. These thresholds spend the entire available margin before adding any other hardware.

Run `python3 tools/ship_inventory.py` from the root for the [nine comparisons](../tools/ship_inventory.py). The [mission](mission-habitat-basis.md) stays at four crew, 15 years of supplies, 0.10 g and 0.50c over 4.37 ly. The [solver](ship-model.md) retains the straight braking control, ideal frame and measured 115 m hulls. No scenario changes [the defaults](../ship_model.json).

## What the dry mass already includes

| Retained component (t) | Ø17 | Ø19 | Ø19.5 |
|---|---:|---:|---:|
| R5 reference | 112.45 | 112.45 | 112.45 |
| Additional forward disk | 29.69 | 41.00 | 44.02 |
| Added length | 35.40 | 35.40 | 35.40 |
| Hot fin area change | 14.49 | 19.14 | 20.31 |
| Split study allowance | 40.00 | 40.00 | 40.00 |
| Installed working-fluid tanks | 104.89 | 140.30 | 149.91 |
| Spine and rails | 31.57 | 31.57 | 31.57 |
| Pickups, bracing and joints | 13.09 | 13.09 | 13.09 |
| Reverse disk | 44.01 | 55.11 | 58.08 |
| **Dry total before rounding** | **425.59** | **488.06** | **504.83** |
| **Remaining fixed mass** | **−53.08** | **10.19** | **23.91** |

- [R5](r5-layout.md) carries a 100 t lump sum for non-fin hardware before rim additions. There is no itemized food, drive or equipment credit. Keep its original fins and rim in the 112.45 t subtotal.
- The [split probe](../tools/check_split_layout.py) charges 0.2 t/m² of added forward disk, 0.6 t/m of added length, 0.01 t/m² of hot fin change from 730 m² and 0.05 t/m³ of **installed** tank volume. The audit recovers the fin change as the remainder of the saved base subtotal. It cannot independently verify fin area.
- The [early split study](r5-habitat-hull-screen.md) divided 40 t between habitat/frame and aft provisions. The [frame audit](r5-frame-audit.md) treats the same 40 t as H1 growth and charges the frame and reverse disk separately. Follow the latter convention. No part of the 40 t is confirmed as food. The old length allowance may overlap the spine. Keep both until a parts list identifies replacements.
- For each new item, record its gross mass and the amount already assigned to that same item. Enter only the positive difference once. A reduction requires revising the inherited ledger. Put fixed additions without a dedicated field in `hull.extra_retained_t`. Trapped fluid, usable fluid, antimatter and partner are separate solver inventories.

## Food sensitivity

[Historical packaged food rates](mass-and-stowage.md) give 1.83 and 2.39 kg/person-day. For 21,915 person-days those correspond to 40.10 and 52.38 t. The midpoint has no special evidence as a nominal ration. The separate dry-only comparison uses 0.67 kg/person-day and omits packaging and water. Assume all mass stays aboard, including waste.

| Remaining fixed mass (t) if all food is additional | Dry only | Packaged low | Packaged high |
|---|---:|---:|---:|
| Ø17 | −67.77 | −93.19 | −105.46 |
| Ø19 | −4.49 | −29.91 | −42.19 |
| Ø19.5 | +9.22 | −16.20 | −28.47 |

The CSV reruns the solver for each gross charge. For initial headroom H ≥ 0 and gross food F, the minimum existing food allocation is max(0, F − H). A blank means H was already negative. This tests mass alone. Neither the 103–138 m³ of historical packaged volume nor preservation for 15 years has been verified in H1.

## Register of all 17 unknowns

Each row names a JSON path and unit. **Open** means no defensible optimistic, nominal or pessimistic estimate in the cited study. Single test points exercise the equations only. No value below is a selected design rating.

| Input | Unit | Evidence and treatment |
|---|---|---|
| `hull.extra_stores_t` | t | Open net increment. Use the food alternatives above after identifying existing credit. Add separately inventoried spares and makeup water once. |
| `hull.unallocated_bay_m3` | m³ | Open. [Split geometry](r5-split-layout.md) gives working cells. Their unused liquid capacity cannot house a drive or cartridges. Measure usable space after guards and access. |
| `drive.extra_engine_t_per_MN` | t/MN | Open. [Drive trade](r5-propulsion-trade.md) gives thrust demand. Include additional engine and local thrust mount mass above the frame ledger. |
| `drive.required_engine_bay_m3` | m³ | Open. [Frame audit](r5-frame-audit.md) finds an obstructed axis. A service length gives no usable nozzle volume. |
| `nonmagnetic_cartridges.extra_storage_kg_per_t_antimatter` | kg/t | Open. [Fictional cartridges](r5-drive-gates.md) and partner hardware including redundancy, scaled against antimatter alone. Exclude both contents. |
| `nonmagnetic_cartridges.required_combined_source_bay_m3` | m³ | Open. The [propellant ledger](r5-propellant-budget.md) supplies masses only. Require both packaged densities and separation. |
| `nonmagnetic_cartridges.standby_electric_kW` | kW electric | Open. Fictional cartridge monitoring, metering and backup readiness need a duty cycle. |
| `nonmagnetic_cartridges.warm_rejection_kW` | kW thermal | Open. Count total cartridge warm dissipation including relevant standby losses. Keep [drive deposition](r5-drive-radiation.md) separate. |
| `radiation_shield_magnets.extra_system_t` | t | Open. [Bare winding fits](compact-d-dry-fit.md) omit installed cryostats, reserves, supports and switching hardware. Include dedicated cold equipment here. |
| `radiation_shield_magnets.cold_load_W` | W thermal | [R1 test](r1-magnets-and-loads.md) assumes 20 W active plus 10 W per cold spare at 20 K. One active with zero, one or three cold spares gives 20, 30 or 50 W. Readiness differs across cases. |
| `radiation_shield_magnets.electric_W_per_cold_W` | W/W | [R1 sensitivity](r1-magnets-and-loads.md) uses 80 at a roughly 285 K warm end. At 50 W this draws 4 kW and rejects 4.05 kW. Other operating points remain open. |
| `thermal.other_warm_kW` | kW thermal | Open. [H1 basis](habitat-h1-basis.md) needs cabin, pump and equipment dissipation. Exclude cartridge and shield warm ends already summed. |
| `thermal.warm_capacity_kW` | kW thermal | Open. [Cold panel study](cryo-fin-area.md) cannot establish installed rejection at the required warm temperature on this hull. |
| `thermal.extra_cooling_t_per_warm_MW` | t/MW thermal | Open. Price additional warm loop hardware against demand. The [hot fin allowance](radiator-mass-closure.md) uses area and a different temperature. |
| `power.other_electric_kW` | kW electric | Open. [Mission basis](mission-habitat-basis.md) needs continuous habitat and service loads excluding shield cooler and cartridges. Track switching peaks separately. |
| `power.continuous_supply_kW` | kW electric | Open. [Coast](ship-model.md) has zero jet output. Require delivered continuous power and endurance independent of peak propulsion power. |
| `power.extra_supply_t_per_electric_MW` | t/MW electric | Open. [Power ledger](ship-model.md) scales additional supply hardware by demand. Put spare capacity and retained energy reserves in fixed additions once. |

For a joint fictional arithmetic test, the [solver example](ship-model.md) uses 1 t/MN and 5 kg/t. It leaves Ø19 only 1.04 t for all other additions. Neither coefficient bounds the technology. The next drive study needs a common drawing of the engine, mounts, exhaust path and two source inventories before assigning bay margins.
