# Thermal model audit: power, heat path and rejection

Companion to the [ship model](ship-model.md#energy-and-heat) and the [thermal roadmap](roadmap.md#first--mass-power-and-heat). This check does not change model defaults, fill in unknown parameters or select hardware. It uses the two 115 m controls, the 0.10 g / 0.50c mission, one isolated trapped cell and the existing small aft disk. Do not reuse the sky capacities for the enlarged full-shadow disk.

## What the apparent margin means

The Blender measurement is exposure to open sky, not a measured heat load. The quoted capacities combine that exposure with assumed emissivity, a 1,300→1,250 K emitting-surface profile and derating. The solver currently subtracts `5 MW + 0.25 ppm × P_jet` from those capacities. Neither the 5 MW nor the absorbed fraction is a solved heat path.

| Control | Jet departure / brake onset | Optimistic rejection: departure / braking, three fins | Remaining hot margin with three fins | Largest hot coupling to jet scale, three fins |
|---|---:|---:|---:|---:|
| Ø19 m | 534.25 / 187.34 TW | 154.59 / 54.99 MW | 3.15 MW | 0.26684 ppm |
| Ø19.5 m | 556.13 / 195.01 TW | 160.26 / 57.06 MW | 3.30 MW | 0.26694 ppm |

The last column is `(Q_reject − 5 MW) / P_jet`, with 1 MW/TW = 1 ppm. At the modeled 50% efficiency the non-jet power equals the jet power numerically, so those entries would also be the maximum fractions of non-jet power **if that stream used the entire variable hot allowance**, with no other contribution. At a different efficiency the denominators are not interchangeable. This is a required upper bound, not a measured coupling or evidence of escape. Widening from 19 to 19.5 m barely changes this bound because it raises jet power too.

The Ø19 m control has 534.25 TW of non-jet power at departure. The hot allowance above the 5 MW placeholder is only 149.59 MW. Closing this requires more than a larger radiator: the balance must identify where essentially all of the non-jet stream goes. Unknown is neither escaped nor absorbed.

## Proposed separation of accounts

1. **Track source destinations by phase.** For the present rocket ledger, net escaping jet power is a separate output. For each non-jet channel, split emitted power into escape, deposited heat by receiver and any unassigned residual. Require zero unexplained power before calling the source model closed. If jet energy returns to the ship, do not count it as both escaped and deposited; verify its momentum effect separately. Crew dose is a distinct transport result. Put external heating from intercepted gas, dust and sunlight in a separate environmental account.
2. **Connect each load to a sink by temperature.** For each phase record source, collection temperature, destination, transport limit, pump power and installed radiator view/capacity in that state. Track the engine's hot loop, the habitat's warm loop and the magnetic shield's cold load separately. The cryocooler rejects its lifted heat **plus** its electric work into a specified warmer sink. Cartridge standby power and rejected heat stay separate and unknown; count conversion and electrical losses once. A cold-side or warm-side shortfall does not disappear because the hot panels have margin.
3. **Test coast and transitions separately.** Coast has zero modeled jet power, not zero electrical or thermal demand. Account for cabin, refrigeration, cartridge standby and available generation without borrowing peak thrust power. During startup, shutdown or loss of a route, the residual heat integrates into stored thermal energy. Do not use the steady-state margin as a transient endurance claim.

As a unit sensitivity, moving an additional 1 MW from 350 K to a 1,300 K sink consumes at least 2.71 MW of work and deposits at least 3.71 MW at that sink for a reversible pump. It already exceeds either modeled three-fin braking margin. That is not a cabin load estimate. It is a check against allocating the warm load to the hot blades for free.

See [NASA's thermal control overview](https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/) for energy balance and radiator view and the [Orion heat-path trial](radiator-heat-path.md) for the distinction between surface temperature and coolant temperature.

**First implementation test:** retain the old 5 MW / 0.25 ppm case as a reproducible control, add explicit unknown deposition destinations, and require independent warm/cold/power closure before promoting a candidate. Test nominal departure, coast, one-bank and three-fin braking, and shutdown. Choose radiator area or temperature only against a specified path and worst phase.
