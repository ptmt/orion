# Orion · Integrated mission study

**Selected propulsion** is the [fictional converter](../mission_design.json) on the Ø19.5 × 115 m trial with two cell capacities reserved. The flight model assumes 0.85c exhaust, 90% jet efficiency and 0.12 ppm deposition. The converter is a story assumption without a demonstrated mechanism.

**The reference drive has a finite solution that exceeds the ship's capacity.** With two cells reserved on Ø19.5, it needs 1,398.25 m³ more fluid space and 23.24 MW more three-fin rejection. All three measured hulls fail with that drive. This is a result for the specified hardware, not an impossibility proof.

The selected converter passes the modeled propulsion, structural and thermal limits on Ø19 and Ø19.5. Both can stop in the numerical flight after a shared-slot loss. Neither is ready for crew. The original camera layouts have blind spots. The [retrofit](#camera-and-rail-retrofit) needs new hardware. Crew dose, reverse-gravity operations, long-term power and real component performance remain unresolved. Keep [ship_model.json](../ship_model.json) as the unchanged control.

![Ø19.5 cutaway showing the brake supports, six decks, twin headers, source sleeves and working cells](evidence/mission/cutaway-19.5.png)

## Reproduce

Run from the root with Python 3.11 or later. The dashboard and CLI call the same comparison function. The saved geometry suffices for both.

```sh
python3 tools/mission.py                 # Selected design
python3 tools/mission.py --compare       # All six dashboard rows
python3 tools/mission.py --speed .45 --accel .10 --cells 1 --cameras 36 --robots 11
python3 tools/mission.py --serve 8931
```

Open [the local dashboard](http://127.0.0.1:8931/). Expand a hull for failures and camera coverage. A blank fault limit in JSON means that trajectory reached rest. The first limit is the first failed screen in evaluation order before launch, then the earliest failed step during flight. The CLI reports invalid trajectories explicitly.

```sh
# Optional geometry rebuild with Blender 5.2. Append --save to retain editable scenes.
blender -b -t 4 --python-exit-code 1 -P tools/probe_mission.py -- --film
python3 tools/mission.py --write
python3 -m unittest discover -s tools
```

[Solver and flight](../tools/mission.py) · [Blender geometry](../tools/probe_mission.py) · [Additional trials](../tools/mission_trials.py) · [Tests](../tools/test_mission.py)

## Experimental render

The [Blender scene](../models/current/Orion.blend) combines [36 magnetic loops](evidence/current/windings.png) with [82 service camera positions](evidence/current/service.png). Orange windings run along the habitat and cyan windings sit at either end. The spheres mark camera clearance volumes. Hide both Trial collections to see the [baseline profile](evidence/current/profile.png). See also the [exposed structure](evidence/current/structure.png) and [deck section](evidence/current/decks.png).

The closest camera envelope clears a winding by 0.356 m. The windings block 8 of 32 previously clear habitat sightlines, leaving some targets with only one view on a branch. The [camera retrofit](#camera-and-rail-retrofit) requires two. The render keeps the studied positions so the conflict remains visible.

The axial structure ends at 114.75 m on the nominal 115 m ship. Both D4 water plugs are closed. The drive, source bays and structural core show allocated volumes. Finishes and seams are illustrative. The forward deflector remains a mass allowance. The four science cameras, mounts, bypass rail, robots and optional water sleeve are omitted.

Run from the repository root with Blender 5.2. The drawing script also requires ReportLab.

```sh
blender -b --python-exit-code 1 -P tools/render_current.py -- --hero-only
blender -b --python-exit-code 1 -P tools/render_current.py  # All six views
python3 tools/current_sheet.py                            # A2 drawing
```

## Inside the tank bay

[![Longitudinal section through tanks 03 and 09 with the habitat on the left and radiator roots on the right](evidence/current/tank-section.png)](evidence/current/tank-section.png)

[Editable section](../models/current/Orion-section.blend) · [Whole ship concept art](../references/Orion-tank-cutaway.png) · [Section script](../tools/tank_section.py)

The outer layer holds **24 tanks of liquid working fluid**. The drive accelerates this mass to produce thrust. The [departure manifest](evidence/mission/candidate.json) carries 1,587 t. The model assumes a density of 1 t/m³ and leaves the [composition open](habitat-h2.md). Cyan marks the entire tank envelope, regardless of fill level.

| Layer | Distance from bow | Contents |
|---|---|---|
| Outer, cyan | 41.1–60.9 m and 61.3–81.1 m | Two banks of 12 tanks, each 19.8 m long and 3.172 m across |
| Inner, gold | 45.2–62.7 m | Space for fictional sealed antimatter cartridges |
| Inner, violet | 63.1–80.6 m | Ordinary matter for annihilation with the antimatter |
| Centre, graphite | Throughout the tank bay | Structural spine, 3.84 m across |

Each inner bay wraps around the spine, so its upper and lower strips belong to **one annulus**. The 0.18 m radial gap between the spine and the bays carries service lines. The six crew decks are forward of the tanks. The [source bays](drive-fit.md) are space reservations. The cassette details in the ImageGen concept art are illustrative.

The section hides ten near-side tanks and their fittings, cuts four tanks and both source bays, and leaves the spine intact. Rebuild from the repository root with Blender 5.2. Add `--draft` to preview in `/tmp` and omit `--save` to keep the existing scene.

```sh
blender -b models/current/Orion.blend --python-exit-code 1 -P tools/tank_section.py -- --save
```

## Propulsion and isolation

Hold four crew, 15 years of supplies, 4.37 ly, 0.50c, 0.10 g in both directions and the H1 envelope fixed. The 20° fore outlets have one full-rated opposing pair in reserve. This comparison uses constant deceleration from brake onset. The earlier [pickup trial](fore-pickups.md) starts at 0.05 g and omits many installation charges. Its margins do not carry over.

| Hull × 115 m | Drive | Fluid margin, one cell m³ | Fluid margin, slot m³ | Three fins, slot MW | Rear arm ratio, slot |
|---|---|---:|---:|---:|---:|
| Ø17 | Reference | −1,036 | −1,545 | −22.13 | 2.39 |
| Ø19 | Reference | −749 | −1,430 | −22.84 | 1.67 |
| Ø19.5 | Reference | −670 | −1,398 | −23.24 | 1.53 |
| Ø17 | Fictional | +1,028 | +805 | +11.28 | 3.57 |
| Ø19 | Fictional | +1,580 | +1,281 | +15.72 | 2.50 |
| Ø19.5 | Fictional | +1,730 | +1,411 | +16.71 | 2.29 |

[All comparisons](evidence/mission/comparison.json) · [Ø19.5 ledger and equations evaluated](evidence/mission/candidate.json) · [Eight converter combinations and separate speed and acceleration tests](evidence/mission/sensitivity.json)

Only one of eight converter settings clears every static screen on Ø19.5 with a slot reserved. Assume a fictional direct conversion process with 0.85c exhaust, 90% jet efficiency and deposition of 0.12 parts per million of jet power. Holding deposition at 0.25 ppm still fails both damaged radiator cases. Holding exhaust at 0.65c still fails fluid capacity even at 90%. Removing refrigeration alone would leave these constraints in place. The fictional branch keeps the 20 K radiation magnet system and nonmagnetic cartridges separate. No underlying mechanism for this conversion or safe escape of the remaining power is established.

The [geometry file](evidence/mission/geometry.json) records contacts and direct-sky samples. The probe builds the guarded [split shape](r5-split-layout.md), [twin rings](fore-pickups.md), 24 shutoff envelopes, tank saddles, forward bypasses, aft pickups, 12 departure trunks, pump reservations, source channels, pins and mount webs. Forward partner delivery joins the existing source corridor at the sleeve face. The two contents require segregated bores throughout. Use equal 1 t/m³ packaged densities, 5 kg storage hardware per tonne of antimatter and 1 t/MN engine allowance as fictional inputs. Engine volume is the entire allocated envelope. Geometric fit checks compare mesh surfaces and designated interfaces. They cannot establish internal segregation, flow resistance, leak arrest, load transfer through the sleeves or manufacturing tolerances. Ø17 fails the guard and service checks.

| Shared camera | Ø19 | Ø19.5 |
|---|---|---|
| [Orbital film plate](../film/geometry/mission.py) | [View](evidence/mission/orbit-19.png) | [View](evidence/mission/orbit-19.5.png) |
| Exterior | [View](evidence/mission/exterior-19.png) | [View](evidence/mission/exterior-19.5.png) |
| Engineering cutaway | [View](evidence/mission/cutaway-19.png) | [View](evidence/mission/cutaway-19.5.png) |
| H1 interior with H2 fittings | [View](evidence/mission/interior-19.png) | [View](evidence/mission/interior-19.5.png) |

Changing diameter rebuilds the tank radius, axes, source volume, service endpoints and sky factors. The tests compare the rebuilt capacities to the independent split measurements and confirm the solver uses the new sky values. The six interior collections are imported from the existing 20 cm H2 scene. The workbench views show engineering envelopes. The optional Cycles plates reuse the film finish shaders and the project’s Pacific photograph (ISS036-E-036601) on those same meshes. Earlier flyby assets remain unchanged.

## Flight plan

[![Orion accelerates for 5.32 years, coasts at 0.50c for 2.38 years and brakes nose forward for 5.32 years. Proposed scouts assist near departure and arrival. Secondary radiation at the bow peaks at 34 kW. Crew dose is unknown.](evidence/mission/flight-plan.png)](evidence/mission/flight-plan.pdf)

[Full-size image](evidence/mission/flight-plan.png) · [One-page PDF](evidence/mission/flight-plan.pdf) · [Drawing script](../tools/flight_plan.py)

The horizontal axis follows the crew’s clock. The same trip takes 13.93 years in the frame where Earth and the destination are at rest. The [scout proposal](../README.md#optical-protection-and-autonomous-scout-drones) sets no deployment speeds, so the symbols mark events without specifying how long the drones fly.

Coast takes 18% of the time aboard and accounts for 48% of the modeled secondary energy at the bow. The orange curve assumes 10% of incoming gas and dust energy goes into secondary particles. Integrating that power over ship time gives 5.34 TJ across the trip. The model leaves [crew dose](crew-radiation.md) unknown.

Run `python3 tools/flight_plan.py` with Python Playwright and Chromium or Google Chrome to regenerate both formats. The drawing samples the nominal flight at 240 intervals per leg.

## Flight and failure results

[184 samples of a slot failure](evidence/mission/slot-flight.json) · [99 phase and fault cases plus two pump ratings](evidence/mission/failures.json)

The fictional Ø19.5 case departs at 3,541.68 t and 3.473 MN. Ship time is 5.321 years accelerating, 2.378 coasting and 5.321 braking. Each leg has 60 intervals. Rapidity varies linearly during each burn and mass varies exponentially. The trace retains duplicate phase boundaries to expose changes in power. Shutdown is an instantaneous endpoint. For each launch reserve of zero, one or two cell capacities, inject a fault halfway through each phase in separate runs. The simulation keeps that launch manifest fixed. Reserved capacity is carried as liquid, distributed across actual tanks. It differs from the quantity stranded when a failure occurs.

- Draw the aft cells first, then the fronts. An isolated cell keeps its contents. A slot removes both halves. Braking can only use healthy front cells and surviving taps. A lost pair or leaking ring removes one path under ideal instant isolation. With no reserve, a front cell or slot loss exhausts accessible fluid. Both sized reserve cases stop after the sampled losses.
- At brake onset 3.87 g/s is required. A surviving 3 g/s ring fails. The 5 g/s trial passes. Each departure slot is rated at 1 g/s. Each forward tap is limited to 0.5 g/s. With one ring and eleven accessible fronts, the 5 g/s pump limits the combined 5.5 g/s tap capacity. A single closed branch leaves 23 taps. Pressure uses a bounding 100 m path carrying the entire flow, a 10 mm bore, 1 mPa s viscosity, a fitting loss coefficient of 20 and adverse acceleration against a 200 kPa allowance. The leak plus stuck-open valve case fails isolation immediately. Losing both rings prevents braking. Losing both power feeds stops the simulation immediately. A failure result gives the last feasible part of the planned trajectory, without extrapolating a crash.
- Dry mass starts at x = 50 m as a lumped moment. A D3 food allocation at x = 28 m transfers to D6 waste at 37 m. The [food basis](ship-inventory.md) gives 40.10 t, with 1.66 t of additional make-up water. The 15.264 t shelter plus container remains at D4. D6 carries the loop fill, treatment hardware and spares. Each deck has a 1.5 t equipment allowance. The shell uses 6 mm aluminium over a cylindrical barrel and the floors use 12 kg/m². These are additions with no credit against undocumented older allowances. A fitted parts list, pressure test, stowage layout and actual weighed equipment remain necessary.
- The model calculates radial imbalance from individual cells and estimates steering demand from the engine lever arm, capped at 25 mrad. It assumes no slosh. Temperature estimates use equilibrium fourth-power scaling. Cooling and power capacities decline by 0.5% of initial rating per year. These assumptions do not establish transient stability or equipment lifetime.

## Energy, cooling and frame

The [twin generator layout](generator-fit.md) reserves two independent 100 kW antimatter plants behind the bow shield. Its geometry and cooling estimates are separate from the 60/55 kW flight control case below.

The [brake coolant trial and infographics](hot-return.md) trace an insulated route through the spine, estimate radiator glow and compare the heat load with SpaceX AI1 payload power. The trial adds 24.24 t separately from the selected flight.

The candidate JSON gives phase powers in `energy` and integrals in `integrated`. Both source inventories contribute their consumed rest energy. Subtract jet work and onboard deposition, assigning the remaining nonjet energy to escape by assumption. Residuals are zero under that partition. At coast and shutdown propulsion is off. A separate fictional plant supports 5 MW base heat and 60 kW continuous electrical capacity. Fifteen years at full rating require 2.395 PJ. The 6 t reserve allowance has no demonstrated generator or fuel technology.

The warm cylinder spans x = 21–36 m at radius 7 m. Use its measured outward view, 80% availability, emissivity 0.9 and 285 K. Two independent annular double-pipe headers at x = 108.4 and 109.3 m each feed four alternating blades through root connections. Eight coolant routes and pumps share the 2.8 t hot-loop allowance. Two warm pump envelopes connect directly to the cylinder. The headers cross the blade roots at designated interfaces. Insulation and thermal cross-talk still need testing. The separate shield stage carries 20 W active plus three 10 W cold reserves, with 65 W of cooling capacity and 80 W electric per cold watt. Repair operation draws 45.26 kW overall and rejects 48.31 kW warm. A 55 kW emergency feed is tested after a bus loss. The bank and three-fin screens use the measured weaker alternating bank and remove its strongest fin for the latter. The flight trace adds trial incident heating, separate from the static margins.

The 18 mm fore tube walls preserve the 380 mm outer diameter. The spine calculation puts two 200 MN/m joint springs and a 100 MN/m shear spring in series with each rail. It retains 78.9% of the rail contribution to bending stiffness. The Ø19.5 departure buckling ratio falls to 2.97. A 0.5% lateral force and off-axis reserve give a bending stress proxy. The lowest sectional rigidity sets a uniform-beam vibration estimate. A fictional cubic fatigue curve assumes a million cycles at 160 MPa range and 100,000 applied cycles. An 80 K change at 23 μm/m/K needs 212 mm of free expansion. Local buckling, weld data and thermal restraints remain open.

[480 solver comparisons](evidence/mission/sweep.csv) cross ten measured length, diameter and tank layouts with six frame sections or materials, full or 85% active area, full or 95% temperature and full or 95% usable capacity. This is the original straight-brake control, with its unknowns. Derating retains installed mass. The braced sky and contact tests are held fixed for frame comparisons. The 130 m hull has the 50 m tank bay, so length and bay effects are coupled. Fixed headroom is the legacy mass/heat limit and excludes the new joint, service and camera constraints.

## Crew and service trials

[Target maps](evidence/mission/geometry.json) · [Room, fleet, exchange and R1 trials](evidence/mission/trials.json)

The Ø19.5 mesh has 44 service targets across five zones. Four science cameras are held apart. For a 120° field, 1,920 horizontal pixels and a frontal 100 mm feature, require eight pixels and an unobstructed ray. Alternate adjacent units across two branches. The loss tests take the worst single camera or bus for each target.

| Total units | Blind | Below two views after one loss | Below two after branch loss |
|---:|---:|---:|---:|
| 24 | 24 | 40 | 44 |
| 36 | 22 | 36 | 38 |
| 48 | 20 | 28 | 36 |

**None qualifies.** A larger count at these stations leaves blind exchanges. The installation charge for 48 cameras and 14 robots is 3.534 t, 3.30 kW standby and 9.26 kW repair. Encoded traffic peaks at 2,180 Mb/s on a 2,500 Mb/s branch. The Blender probe verifies that four 12 mm radius cable bores at x = 20.75 and 36.5 m cross the shell and clear the warm panel and nearby routed hardware. Their seals and radiation paths are untested.

The 96 maintenance cases use one reproducible event stream per failure rate over 15 years, 40 spares and paired inspector/manipulator dispatch. With 30-minute travel, one-hour recharge and patrol, 0.02 failures per unit-year costs 70 camera-hours. At 0.08 the same run strands 27 jobs after spares run out. Only 14 robots retain two heavy units after losing one. A blocked rail cuts off every sixth target. The exchange sequences compare ±0.10 g with a 200 N anchor allowance. Rear access fails without a continuous second layer. Physical exchange and towing remain untested.

The 48 room cases cross day/night, both gravity directions, three display modes and four network states. Live image age above one second triggers a stale indication. The wattages are assumptions. Record recognition, task errors, glare, comfort and wired D4 control access in the null fields during an occupied trial. Repeat the [H2 trunk and gate checks](habitat-h2.md) with reverse furniture and the other trunk isolated.

### Camera and rail retrofit

**The smallest passing layout in the revised ring search uses 86 cameras.** Four remain dedicated to science. The other 82 divide across the shield (8), habitat (16), tanks (18), fins (32) and drive (8). This changes the eight fin targets by moving each exchange latch 150 mm inboard and 150 mm to one side. The original edge targets remain unresolved. The 48-camera installation remains the comparison basis for the selected propulsion run.

[Blender positions and rays](evidence/mission/geometry.json) under `service_layout` give each camera axis, bus and pixels per visible target. For each zone, search even populations from four to four times the number of targets, four angular offsets, three axial offsets and two aiming rules. Exclude heads within 65 mm of hardware or guarded plumes. Recheck credited rays against every other head. The result retains at least two eight-pixel views at all 44 targets after either bus fails, and at least three after one camera fails. This minimum applies to the sampled ring family. Supports, viewing angles on actual hardware and physical cable routing need verification.

[Repriced installation and 900 maintenance runs](evidence/mission/service-review.json) include 160 replacement cartridges, 14 robots, 4 kg per service mount, a 460 kg bypass rail and an 80 kg bus upgrade drawing 400 W. Peak traffic reaches 3,130 Mb/s. Each surviving 5 Gb/s branch has 1,870 Mb/s spare. The installation totals 5.350 t and draws 10.61 kW during repair. With those charges the fictional converter still stops after a slot loss, with 1,408 m³ of fluid margin and 16.62 MW of static three-fin margin. The retrofit reuses the measured radiator view pending a detailed mast and rail layout.

At 0.08 failures per camera-year, compare the same 100 event seeds per configuration over 15 years. With clear rails, 40 spares strand work in all 100 runs, 120 in four runs and 160 in none. The peak consumed is 128. A blocked rail strands work in every 160-spare run. Assuming a second path doubles travel time for affected targets, the bypass clears all jobs in those 100 runs. Mean downtime increases from 364 to 372 camera-hours. This simulation models access and inventory, without demonstrating a real transfer or a protected shield repair.

## R1 controls and remaining evidence

[D4 water coverage and sleeve trade](water-study.md) compares plug failures, pump clearances and radiator damage timing.

- **Route and incident energy.** At 0.10 g, 0.9c requires 25.073 ly for the burns alone. At 0.70 g the 0.9c trajectory has 0.788 ly left for coast. This is a kinematic comparison only. The [uniform medium](dust-flight.md) uses 0.20 H/cm³, neutral fractions of 10% and 90%, 1% dust and separate grain energies. No line of sight has been selected or measured. Nose-forward braking preserves the same geometry. At 0.50c the candidate sees about 340 kW incident including dust. The trace assigns 30% to local heat and 10% to secondaries, leaving 60% unassigned.
- **Screen spacing.** Use a 3 m protected radius and 50 mm mechanical offset at identical 0.1°, 0.5° and 2° pointing errors. Compare an enlarged front stop to equal disks using circular overlap. At 0.1° and 0.1% transmission the equal-disk aft input rises from 629 W at 22 m to 1,548 W at 100 m. Enlarging the front brings both to 31.9 W under the assumed transmission. These are incident loads, with no material qualification.
- **Field and transport.** Three [paired R1.6 entries](r1-material-transport.md) use the same assumed optical depths in both modes, 0.4 at the front and 0.08 at magnet hardware, scaled by inverse incidence cosine. Split intercepted energy 70/30 between heat and secondaries. A 10 kA, four-coil circuit with 1 H self and 0.1 H mutual inductance tests linear transfer, quench and shared loss over 1, 60 and 600 seconds. A one-second transfer demands 9 kV. A quench dumps 43.2 MJ in one time constant. Actual material transport, switching equipment, quench containment and recovery remain open.
- **Exposure.** The H2 directional columns and changing fill fraction modulate three independent hypothetical 1 mGy/year fields. Charged, neutral and secondary channels use 50%, 10% and 25% attenuation per covered layer. Results show sensitivity to open plugs and drawdown only. Absolute crew dose needs spectra, material transport and actual penetrations. No safety limit is inferred.
- **Passive optics.** A 100 K gray target with radii from 10 μm to 100 mm competes against 285 K or 1,250 K hardware in an assumed effective stray solid angle of 10⁻¹² sr. At 0.50c even 1,000 km gives at most 6.7 ms of travel time before sensor and processing losses. No protection credit is taken.
