# Orion engineering roadmap

## Ship model

[Integrated study, results and remaining evidence](mission-study.md) · [Flight and failure runs](evidence/mission/failures.json) · [Run the dashboard](mission-study.md#reproduce)

The fixed mission has been run on Ø17, Ø19 and Ø19.5. The reference drive exceeds the installed capacity. The [selected fictional converter](../mission_design.json) passes the modeled flight screens on both larger ships. A check mark records a completed study, including a negative result. Open items below have partial numerical work and still need evidence.

| Remaining evidence | Evidence so far | What would close it |
|---|---|---|
| Drive and isolation hardware validation | [Service meshes and drawdown](mission-study.md#propulsion-and-isolation) | Bench-test the assumed segregation, flow limits and joint load paths |
| [Radiation verification](#radiation-verification) | Protection architecture complete. [Crew dose](crew-radiation.md) remains unknown. | Constrain the route and drive emissions, calculate individual exposure and test fault cases against the assumed treatment limits |
| Habitat and rooms | [Retained ledger](mission-study.md#flight-and-failure-results) and [room cases](mission-study.md#crew-and-service-trials) | Weigh the fitted interior, demonstrate reverse operation, measure crew response and panel loads |
| [Power generation and thermal management](#power-generation-and-thermal-management) | [Electrical inventory](electrical.md) and [twin generator fit](generator-fit.md) | Verify cooling, shielding and independent operation through failures and restarts |
| Cameras, robots and installation | [Coverage, fleet and charges](mission-study.md#crew-and-service-trials) | Test the [86-camera retrofit](mission-study.md#camera-and-rail-retrofit), seals, towing and protected exchanges |

### Technologies to be invented

These are fictional premises for Orion. The status column identifies where each assumption enters the calculations.

| Invention | Capability in the story | Status in the model |
|---|---|---|
| [Direct converter](../mission_design.json) | Converts annihilation energy into directed exhaust at 0.85c | Selected, with 90% jet efficiency and 0.12 ppm onboard deposition |
| [Nonmagnetic antimatter cartridges](r5-drive-gates.md) | Store and meter antimatter separately from shielding magnets | Selected, with an independent hardware and standby budget |
| [Room-temperature superconducting windings](habitat-magnets.md) | Sustain multi-mega-ampere-turn currents around the crew compartment | Experimental layout only. Structural loads, quench protection and stored energy still matter |
| [Universal cancer and radiation-repair cell therapy](cosmic-rays.md#biological-protection) | Clears cancers, repairs tissue and temporarily increases tolerance to intense radiation | [Autonomous D4 rescue](medical-support.md) has a trial payload and outage schedule. Physical exposure is unchanged. |

- [x] **[Plan medical support for four people](medical-support.md).** The 15-year trial budgets equipment, kits, monitoring, crew time, power and heat. It compares normal service, outages and permanent loss with all four crew unconscious. Treatment outcomes and measured exposure remain separate.
- [x] **[Check D4 rescue geometry in Blender](medical-support.md#d4-transfer-geometry).** Two retracting gates and sliding water plugs clear the carrier. Each trunk reaches all four berth positions with the other entry closed.
- [x] **[Compare individual exposure during rescue](crew-radiation.md#exposure-during-rescue).** A hypothetical hour-long burst tests nine rescue schedules against individual career budgets. The last arrival retains 6.44 mSv of margin with one trunk unavailable. Actual rates and crew outcomes remain unknown.
- [x] **[Schedule rescue within 21 minutes with one trunk unavailable](medical-support.md#all-four-unconscious-at-minute-zero).** Three carriers share one trunk. The fourth handoff finishes at minute 19 and sealing finishes at minute 20. Losing a carrier as well pushes sealing to minute 23.
- [ ] **Demonstrate autonomous rescue under load.** Retrieve all four crew from cabins and workstations without a conscious operator. Verify patient fit, staging for two waiting carriers, powered docking, release, empty return and pod reload. Confirm sealing by minute 21 with each trunk blocked in turn. Repeat under both thrust directions, in coast and with a failed controller.


### First · mass, power and heat

- [x] **[Inventory the missing inputs](ship-inventory.md).** Give each unknown a unit, source or explicit fictional assumption, and optimistic, nominal and pessimistic values where defensible. Leave unsupported values open. Reconcile additions with the [existing dry mass](r5-frame-audit.md) to avoid double counting.
- [x] **Fit the drive and source.** [The first Blender fit](drive-fit.md) clears a trial exhaust opening but leaves the mount disconnected and reverse protection open. [Nose-forward braking](fore-drive.md) clears a 20° plume at x = 6 m. The [pickup study](fore-pickups.md) reserves two arms per outlet and four source routes. Fit the joints and partner links. Budget the engine, thrust frame, conversion efficiency and exhaust clearance. Reserve separate space for fictional nonmagnetic cartridges and their ordinary-matter partner. Track storage hardware, standby power, heat and redundancy.
- [x] **Verify working-fluid isolation.** [Twin headers](fore-pickups.md) reach the forward cell guards. Fit tank supports, pumps, 24 branch shutoffs and the departure feeds. Show what a single failure can strand and rerun the independent-cell and shared-slot cases through braking.
- [x] **Define the radiation protection architecture.** Orion combines the bow shield and [forward ion deflector](r1-magnets-and-loads.md), [experimental habitat windings](habitat-magnets.md), the [20 cm D4 water shelter](water-study.md), [fictional cell therapy](cosmic-rays.md#biological-protection) and [autonomous rescue](medical-support.md). [Radiation verification](#radiation-verification) remains open.
- [x] **[Adopt reversible interiors](mission-habitat-basis.md#reversible-interiors).** Both faces of each deck bay support walking. Robots relocate furniture one room at a time during coast. Essential services work throughout.
- [x] **[Check the D2 bunk and desk changeover](deck-briefs.md#d2-changeover-during-coast).** A wall robot moves one module at a time. The desk turn leaves 34.5 mm at the screen plane in the trial bay.
- [ ] **Validate the changeover on all six decks.** Integrate D2 with H2, check robot and latch loads, utility connections, rescue access and recovery from a stalled turn. Repeat for the other decks and keep D4 available throughout.
- [ ] **Weigh H1 and its supplies.** [H2](habitat-h2.md) fits six transverse levels in the H1 envelope and prices shelter water and make-up losses. Test reversed gravity and weigh the fitted equipment. Locate the pressure shell, equipment, life support, food, water, waste and spares for four crew over the 15-year planning case. Track where retained mass moves.
- [x] **Balance energy by phase.** Account for jet power, escaping energy and onboard deposition through departure, coast, braking and shutdown. Report any unexplained energy and keep crew exposure separate from heat.
- [x] **[Establish preliminary power and cooling budgets](mission-study.md#energy-cooling-and-frame).** The flight model tracks hot, warm and cold loads separately and assumes 60 kW continuous and 55 kW emergency power. Generator and coolant hardware remain open.
- [x] **Test frame stiffness.** Replace ideal rail coupling with joint and shear stiffness estimates. Check lateral loads, buckling, vibration, fatigue and thermal expansion under both thrust directions and off-axis inventory.

### Power generation and thermal management

- [x] **Check radiator geometry and damage.** The [eight aft fins and warm cylinder](radiator-research.md) have modeled sky exposure, temperature margins and one-bank and three-fin braking cases.
- [x] **Trace heat from the forward engines.** The [habitat heating study](thermal-crosstalk.md) and [insulated brake circuit](hot-return.md) compare feed jackets, pipe routing, heat leaks and pump demand. The circuit remains a trial installation.
- [x] **[Build a first electrical consumer inventory](electrical.md).** Compare work, sleep, repairs, deck changeover and rescue. Price the eight virtual windows by area. The combined braking case exceeds the assumed supply when medical care and repairs overlap.
- [ ] **Measure demand and confirm operating schedules.** Check the display modes in the [room trials](#crew-views-and-exterior-maintenance), life support, actuators, pumps, communications and charging. Capture startup peaks and how long each load can wait.
- [x] **[Compare 100 kW primary generators](generator-trade.md).** The fictional antimatter converter and compact fission plant have 15-year fuel estimates, mass budgets, module envelopes and dedicated radiator trials. Carry the converter forward for a layout study.
- [x] **[Adopt two independent 100 kW antimatter generators and check their fit](generator-fit.md).** Opposite bays 10 m behind the bow each have a separate radiator bank, coolant routes and a feeder to the habitat boundary. The Blender trial leaves the reference flight unchanged.
- [ ] **Verify both power trains.** Check simultaneous damage at the bow, separate fuel inventories, crew exposure, panel supports, thermal transients and lifetime. Test isolation, single-generator operation and restart on storage against the [electrical inventory](electrical.md#generator-sizing).
- [ ] **Design energy storage and distribution.** Size storage for switching, startup and overloads. Route independent buses, isolate faults and test automatic load shedding during autonomous rescue.
- [ ] **Replace the 5 MW base heat allowance.** Identify each heat source, temperature and destination. Count electrical losses once and keep converter deposition separate.
- [ ] **Design the coolant circuits.** Select fluids, exchangers, pumps, valves and fin internals. Measure pressure loss and heat transfer through a complete fin and its root. Isolate a leak, change banks and restart from cold.
- [ ] **Design cabin climate control and refrigeration.** Model ventilation, humidity, wall temperatures and room heat. Regulate the warm cylinder through coast, prevent freezing and verify the cold stage under magnet faults.
- [ ] **Integrate and test the installation.** Fit generators, storage, buses, pipes and service access in Blender. Feed masses, power and thermal losses back into the flight model. Test combined failures, transients and recovery in every phase.

### Next · compare designs and build geometry

[Exterior integration trial](exterior-integration.md): reserve a thinner deflector behind the shield cameras, rotate the habitat camera ring, and trial two near-axis robot locks. Check independent capture and root transport paths before freezing their mounts. The [static robot route trial](robot-routes.md) checks two approaches and single blockages at two holds. The [tow sweep](robot-routes.md#tow-through-the-bends) clears four paths with 1.30 m along-route spacing and trial lock guides. The [single-anchor tow](robot-routes.md#recovery-loads-under-thrust) exceeds 200 N at the turn under both thrust directions. Fit a separate powered carriage, check independent supports and services, then demonstrate loaded door transfer.

- [x] **Extend the [solver sweep](../tools/ship_model.py).** Vary hull length, shield diameter, tank layout, radiator area and temperature, and frame sections and materials. Report the first failing constraint and remaining margins for each design. Run speed and acceleration sensitivities separately from the baseline.
- [x] **Build an interactive dashboard.** Let a reader edit assumptions and compare mass, thrust, heat and fault margins. Display unknowns and reproduce the command-line results for the same inputs.
- [x] **Drive Blender from the same model.** Generate the engineering cutaway, H1 interior and cinematic exterior from shared dimensions. Change one input and verify the resulting geometry, guarded clearances, radiator views and solver inputs agree.

### Crew views and exterior maintenance

Use the [camera and robot trial](cameras.md) as a starting point. Keep the 15-year planning case and record which assumptions change the result.

- [x] **Find the smallest useful camera layout.** The [sampled minimum](mission-study.md#camera-and-rail-retrofit) requires revised fin latches and 86 units. Compare 24, 36 and 48 fixed units on the same 115 m mesh with four science instruments held constant. Map lines of sight, pixels across each service target and blind zones. Repeat after losing one camera and then a shared power or data branch. Flag any critical exchange that loses its independent second view.
- [ ] **Test the rooms under failure.** Compare a dark panel, live exterior and simulated daylight for glare, comfort and task errors. Freeze a feed, cut wireless access and isolate the crew network. Verify that crew recognize stale imagery and reach independent controls from the shelter. Repeat with gravity reversed. Measure panel power and heat at day and night settings.
- [ ] **Size the maintenance fleet.** Compare patrol and on-demand inspection with 14 robots and smaller fleets. Sweep failure rates, travel and recharge times, spare consumption and a blocked rail. Report repair delays, unavailable camera hours and stranded jobs. Demonstrate a cartridge exchange and disabled robot recovery under both thrust directions. Test rear shield access separately for continuous coverage.
- [x] **Charge the installation to the ship.** Include panels, cameras, processors, wiring, robots, docks, transfer lock, rails and spares in the [inventory](ship-inventory.md). Check penetrations, peak bandwidth, standby and repair power, waste heat and remaining mass margin before selecting counts.

### Then · verify the mission

- [x] **Simulate the complete flight.** Track mass, center of gravity, trim, temperatures, equipment degradation and reserves over time. Inject individual and shared failures at different phases. Report whether each case can stop at the destination and identify the first unmet requirement.

### Radiation verification

The [H2 coverage study](habitat-h2.md#what-can-surround-the-crew), [D4 material tests](shield-layers.md) and [cosmic-ray trials](cosmic-rays.md) cover individual layers. The [crew audit](crew-radiation.md) still needs a whole-ship exposure estimate for each of the four crew members.

- [ ] **Define converter emissions.** Specify the fictional drive’s particle types, rates, energies and directions during departure, standby and braking. Keep these assumptions separate from the [heat budget](mission-study.md#energy-cooling-and-frame).
- [ ] **Calculate individual mission doses.** Combine the [route and speed cases](#r1-checks) with drive emissions. Track charged particles, neutrals and secondaries through both magnetic fields, the hull, changing tank levels and penetrations. Use time spent at each station and in D4 to estimate cumulative and organ doses over 13 years.
- [ ] **Verify magnetic protection and failover.** Test the forward deflector and habitat windings together, including loss of a winding and transfer to a backup. Check structural loads and size the switching and energy dump hardware. Budget magnets, cold reserves, refrigeration and switching power separately from cartridge storage.
- [ ] **Define the limits of fictional cell therapy.** Specify which injuries each cycle repairs, recovery time and the degree of temporary tolerance. Track physical dose independently of treatment.
- [ ] **Verify the integrated design in normal operation and emergencies.** Compare each person’s exposure and ability to resume duty during routine flight, radiation bursts, magnet failures and medical outages. Repeat the [rescue cases](crew-radiation.md#exposure-during-rescue) with calculated rates during transfer and shelter sealing. Identify when crew survival depends on treatment.

## R1 checks

For geometry and trajectory studies, attach a labeled Blender render where practical. Show comparisons from the same camera. A render does not replace numerical evidence.

- [ ] **Mission profile.** Compare 0.5c and 0.9c through acceleration, cruise, and braking. Constrain neutral gas along the selected line of sight; study dust and rare large grains separately. Neither route nor speed is selected.
- [x] **22 m versus 100 m screen spacing.** Compare at identical pointing and mechanical alignment tolerances, including load on the aft screen, not just the forward area. R0's 22 m is the distance to the protected plane, not the gap between layers. Projected area sensitivity: 52/145 m² at ±2°, 38/55 m² at ±0.5°, 35/38 m² at ±0.1°.
- [ ] **A plus three backups.** R1.5 did not improve both criteria. Pause current sweeps in the old geometry; first compare a field-OFF material control with representative first contacts for heating and secondaries. A sectional interceptor has not been selected. Do not lock down either layout: both showed magnetic focusing into the protected zone. Analyze switching dynamics, mutual induction, quenches, and common-mode failures; static A → B snapshots are insufficient.
- [x] **Heat and turn-around.** Separate incident energy, local heat deposition, and secondary radiation. Check the screen shadow and radiator view during cruise and the start of braking.
- [x] **Passive optics.** Test sensitivity to rare large targets and background from warm parts of the spacecraft. Do not rely on optics for continuous protection.

### Current packaging studies

- [Coil shape, cryogenic power, and the 1 g load case](r1-magnets-and-loads.md). R0 cryostats protrude beyond the screen; no verified load path. Magnetic design remains open. Unfinished traces are reported separately for the 0.5c proton subset; the next physical test compares transport with field ON/OFF using identical material geometry.
- Cryocooler radiator dry fit: rotating the panels cleared the D service blocks, but flanges block part of the view.

### Completed studies

- **R1.1:** Static tracing on R0 geometry: four pairs tested separately; thermal and failure cases remain open.
- **R1.2:** Backup-spacing comparison on a tilted grid and first static A → B snapshots.
- **R1.3:** Local grid and 24 ideal peripheral rings. The rings change neither the field model nor the underlying traces; this is a first-contact and packaging check.
- **R1.4:** Two polarity variants on local and wide grids. Reversal relocates crossings; opposing energization redistributes equipment hits.
- **R1.5:** Four intermediate currents and a field-OFF control. No profile reduced both counts on both grids.
- **R1.6:** [Paired first-contact export and first graphite benchmark run](r1-material-transport.md). Next, refine the experimental beam and angular response, assign spacecraft materials, and connect transport to the paired contacts.
