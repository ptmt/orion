# Orion's brake coolant loop and radiator glow

**The modeled warm loop can carry the extra heat if both sets of lines are insulated.** At three-fin brake onset, 26.4 kW of propulsion heat reaches the habitat system in the trial. With bare 600 K feed surfaces it rises to 211.1 kW and overwhelms warm cooling. These estimates concern the shell, spine and warm panel. Predicting occupied-room temperatures still requires a wall and ventilation model.

![Section through the proposed brake coolant circuit with insulation and heat loads](evidence/mission/thermal-route.svg)

## A route with no external pipe across the crew decks

Each forward housing gets a separate 1,500 K leg running aft and a 1,300 K return. The lines pass on opposite sides of the brake arms, enter the spine near x = 6.4 m, run straight to x = 103 m, then turn 30° in azimuth to clear the fin roots. The opposing pair at 30° and 210° connects to the header at 108.4 m. The spare pair connects at 109.3 m. Isolate a leaking circuit at both ends and transfer braking to the opposite pair. Switching and spare warm-up remain untested.

The [Blender probe](../tools/probe_hot_return.py) found no unintended mesh intersections with 20 mm added to each 140 mm jacket radius. It includes the experimental windings and guarded plumes. The [eight routes](evidence/mission/hot-return-fit.json) total 904 m. The narrowest modeled spine section has a 740 mm internal radius and about 90 mm of radial space beyond the guard. This assumes a clear, sealed, unoccupied bore. The probe substitutes the structural tube dimensions for solid core and habitat reservation volumes. It checks straight segments and endpoint contact. No penetrations, pressure seals, bends, expansion loops, internal equipment or exchanger geometry have been qualified. In particular, header contact does not show that two 180 mm bores can fit inside a 204 mm double-pipe header. Use a separate manifold or exchanger at the interface and measure its pressure drop.

## Insulation and heat accounting

- Keep the existing source and working-fluid feeds inside their 100 mm radius envelopes. Test a low-emissivity jacket with effective infrared emissivity 0.05 facing the shell. Compare with 0.8 at the same 600 K surface temperature. This deliberately stresses the [earlier 400 K study](thermal-crosstalk.md). Route retained heat to the aft loop. A passive coating cannot enforce that temperature by itself.
- On both new coolant legs, reserve a 180 mm bore, 2 mm wall and a 48 mm radial allowance out to a 280 mm diameter jacket. Trial 40 spaced refractory foil shields in vacuum, effective surface emissivity 0.05 on each side, and low-conductance supports. Use independently sealed sections, leak detection, thermal breaks at clamps and an exterior vent path away from the crew. Jacket wall, joints and spacers must share that allowance. The ideal calculation uses the full gap.
- For each concentric gap of radii a and b, sum resistances proportional to `1/(εa) + (1/ε − 1)/b`. Divide `2πσ(T⁴ − 285⁴)` by that sum and add a support path of 0.01 W/(m K) per line. [NASA's multilayer insulation research](https://ntrs.nasa.gov/citations/20060019134) motivates treating conduction and radiation together. The assumed properties and service life need testing at temperature.
- Two hot and two cooler lines lose 50.7 kW over the conservative 113.4 m run. Charge the habitat with all 10.1 kW lost along the 22.59 m crew section. Add 12.3 kW from the existing feeds and 4.0 kW from other modeled propulsion paths. Deduct full line losses from fin duty before reusing the previous radiation fractions. The local case assumes the rest leaves elsewhere. The stress case sends all 50.7 kW to the habitat. Both cases charge pump electricity to the warm loop. Neither credits an increase in sink temperature.

| Three-fin brake onset | Heat to habitat, local case | Spare warm capacity | Spare if all line leakage reaches habitat |
|---|---:|---:|---:|
| 40 shields, clad feeds | 26.4 kW | +91.1 kW | +50.5 kW |
| 10 shields, clad feeds | 51.2 kW | +66.3 kW | −74.0 kW |
| 40 shields, foil emissivity 0.15 and triple support conduction | 48.1 kW | +69.4 kW | −58.3 kW |
| 40 shields, bare feeds | 211.1 kW | −93.6 kW | −134.2 kW |

The reference stress case still has about 43 kW left if every unfinished radiation path also lands on the habitat. These are endpoint sensitivities. The previous ray fractions omit the new exposed bends. Converter leakage, local hot spots, vacuum loss and pipe rupture are outside this steady calculation.

## What limits the design

The mission solver carries an extra **24.24 t** for the filled circuits, including backup. This covers 8.47 t of wall at 8,200 kg/m³, 10.35 t of liquid and 5.42 t for jackets and supports at 6 kg/m. The previous 2.8 t aft-loop allowance stays in place. New exchangers, pumps, expansion hardware and feed cladding still require weighing. The trial leaves 1,373 m³ of working-fluid margin. The selected ship and renders remain unchanged.

At brake onset the converter deposits 38.55 MW. Size the two parallel circuits for that full duty using trial liquid properties of 450 kg/m³ and 4,200 J/(kg K). A 200 K drop requires 45.9 kg/s total at 2.0 m/s. A Darcy factor of 0.018 and fitting loss coefficient of 12 per round trip give 31.3 kPa line loss and **4.57 kW electric** at 70% pump efficiency. Equal-density static heads cancel over the closed circuit. Coolant phase, compatibility, density changes, magnetic drag, startup, freeze protection and exchanger losses are open.

At the same duty a 160 mm bore requires 7.91 kW, exceeding the worn emergency bus margin under repair load. A 100 K drop with the larger pipe needs 36.5 kW. The older 180 mm winding fixture allowed **4.1 kPa** of additional series loss under its emergency-repair assumptions. Do not use that allowance with the later [electrical inventory](electrical.md): the comparison below supersedes it for current braking cases. The winding exterior also intercepts about 0.48 kW before accounting for new bends. Its cold-stage load remains unknown.

For the next test, run a jacketed section with a real bend, clamp, isolation valve and representative exchanger. Measure the heat leak and pressure drop together. Recheck emergency power with the measured losses and a reduced repair schedule before committing to the bore. The default flight simulation does not enable these trial circuits.

## Pump headroom with the electrical inventory

Use the [electrical inventory rows](evidence/mission/electrical.csv) for the Ø19.5 m braking case, with windings, the medical payload and the 86-camera electrical overlay. The forward pumps already draw **5.036 kW at the equipment**; only charge the additional work of the manifold, valves, root and exchanger here. At the same trial flow (about 47.42 kg/s total), density (450 kg/m³), pump efficiency (70%) and electrical delivery (95%), each additional kPa of equal series loss in both active paths costs **0.1585 kW at the generator**:

`ΔP_source[kW] = (47.42 / 450) × Δp[kPa] / (0.70 × 0.95)`

For unequal path losses, the calculation instead sums the product of each branch flow and its pressure drop at that branch's operating point. The equal-drop screen does not establish flow sharing or a pump curve.

| Operating case at brake onset | Normal margin (kW) | Emergency margin (kW) | Extra head on emergency (kPa) | Emergency margin with +5 kPa (kW) |
| --- | ---: | ---: | ---: | ---: |
| Braking | +4.833 | +0.026 | 0.16 | −0.766 |
| Repair and charging | +0.623 | −4.185 | none | −4.977 |
| Repairs + peak medical | −8.859 | −13.667 | none | −14.459 |
| Load-shed rescue | +7.863 | +3.055 | 19.28 | +2.263 |

**Do not use the normal repair margin as emergency headroom.** Even on normal power, repair allows only 3.93 kPa extra at this flow. In the trial with virtual-window demand reduced to 200 W/m², routine emergency braking would have 2.121 kW spare (13.39 kPa), but emergency repair would still be short by 2.089 kW before new loss. With 5 kPa extra, full nominal emergency repair would need about 4.98 kW of source-side shedding or additional generation. Treat external repair/charging and combined peak work as unavailable on emergency power unless a revised inventory closes them; do not borrow the already load-shed rescue row for routine work.

First price the combined pressure drop at the 180 mm line-to-header transition and fin root with a representative valve and exchanger. Compare single-path startup, switching, and steady-state cases separately; demonstrate safe reduced loads before changing the fin area. These are fixed-flow planning bounds, not a closed hydraulic or heat-transfer design. Added electrical demand also needs a heat destination, and the optional lock/scout loads remain outside the inventory. No pump, valve, fluid, pipe fit, or radiator size has been selected by this comparison.

### One path during a brake-loop handover

A cold spare pair is not an instantaneous full-duty replacement. Screen the interval with only one equivalent housing path available, **before** crediting any cross-feed or thermal storage. Hold the trial 200 K temperature drop, fluid properties and efficiencies fixed. At the two-path operating point, each path carries 23.71 kg/s. The two paths together carry **39.83 MW** of converter-loop heat in this electrical-inventory case; this is not the total heat at the fins.

Use 5 kPa of unmeasured interface loss per path at 23.71 kg/s. Let all path losses vary as flow squared and take the pair's existing generator demand as `5.036 / 0.95 = 5.301 kW`. At a flow ratio `r` relative to one nominal path, the single path draws `[(5.301 + 0.792) / 2] × r³ kW` from the generator. Carrying the whole duty in one path would need `r = 2` and **24.37 kW** for that pump path alone. This is a fixed-efficiency screen, not proof that the pump or the piping can run at either flow.

| Emergency operating case | Generator power available to the path after other loads | Heat carried by one path | Heat not carried at full duty |
| --- | ---: | ---: | ---: |
| Routine braking | 5.33 kW | 23.99 MW (60%) | 15.84 MW |
| Load-shed rescue | 8.36 kW | 27.88 MW (70%) | 11.95 MW |

Even with **zero** added series loss the single-path screen carries only about 63% in routine emergency braking and 73% in rescue. Ten seconds at full duty with one path available and the 5 kPa trial would leave **158 MJ** to account for in routine braking. That assumes a steady residual during the interval and does not say where the heat is deposited, or that any component can absorb it without damage.

Do not credit an uninterrupted full-duty transfer after isolation. Compare a verified overlapping transfer for planned switching, and a separate fault case with a measured interruption, a justified heat destination or an immediate reduction in converter heat. The last option requires a new trajectory and braking-reserve check; thermal duty fraction is not assumed to be thrust fraction. If isolation is required before the spare can open, the planned overlap does not cover that fault. The check is against the existing 55 kW emergency basis, not the unverified twin-generator fit. No change to fins, pipe geometry or the reference mission is made here.

### Planned overlap: keep the two banks separate

The clearance model ends each housing route at its assigned header: the active pair at x = 108.4 m and the spare pair at x = 109.3 m. The [probe](../tools/probe_hot_return.py) checks contact with those endpoints, not connectivity inside either header, mixed-pair heat delivery, or simultaneous flow. Do not count a cross-bank connection that is not modeled.

Compare two hypothetical **planned** transfers at full aggregate flow. Let `x` be the fraction transferred from old to new across the two pairs. The ratios below use one path's nominal flow as the unit. As above, each path draws `3.0467 × r³ kW` with the 5 kPa interface trial, independent pumps and fixed efficiency.

| Transfer | Path flow ratios (old pair; new pair) | Midpoint pump draw | Highest draw over the transfer |
| --- | --- | ---: | ---: |
| One path at a time | `[1, 1−x; x, 0]` for the first half of the operation; mirror for the other path | 3.81 kW per step | 6.09 kW |
| Both paths together | `[1−x, 1−x; x, x]` | 1.52 kW | 6.09 kW |

The lower midpoint does not solve the endpoints. Routine emergency power falls **0.77 kW** short there for either sequence. In the existing load-shed rescue inventory, the endpoints leave **2.26 kW** for all unpriced switching loads combined. That is an electrical budget, not evidence that rescue or switching can run with those loads. Start with the intact-pair transfer, which does not require the mixed-pair assumption. It still requires both banks to operate independently at the same time and converter heat to follow the flow split; neither has been demonstrated. The cubic relation does not include common-header or valve-throttling losses, minimum controllable flow, or fixed pump overhead. Check the effect of using both opposing pairs on braking separately.

For the conservative 113.4 m leg, the 180 mm bore holds about **1.30 t** at the trial density. At 23.71 kg/s the mean parcel transit is about **55 s one way**, or 110 s at half that flow. This is not a valve delay, pressure-signal delay or time to first heat absorption. In the next transient, track heat accepted at the housing, stored in fluid and metal, and delivered at the fin separately. A short valve overlap alone does not establish that an unconditioned bank can accept full duty. The unplanned isolation case above is separate. No geometry, fin area or mission inputs change.

### When the spare bank first receives hot coolant

A transfer that fits the electrical budget can still remove the old bank from duty before the spare receives hot coolant. Screen the intact-pair transfer on the **load-shed** electrical basis, without claiming that the switches or heat exchangers fit. Make the fraction sent to the spare rise linearly from zero to one over `T` seconds, holding combined flow and converter heat at **47.42 kg/s** and **39.83 MW**. Assume the heat source can deposit its assigned share into each flowing pair immediately. Model the two spare supply legs as identical plug-flow pipes, initially at trial return temperature (1,300 K), with incoming hot coolant at 1,500 K. Ignore dispersion, wall exchange, ambient losses and the return transient. Treat heat arriving at the fin inlet as available to the fin, not as heat already radiated.

The nominal one-way parcel time is `τ = 54.77 s`. The leading hot parcel arrives once `∫ x(t) dt = τ`, where `x` is the spare flow fraction. This gives `sqrt(2τT)` when the front arrives during the ramp, and `τ + T/2` when it arrives afterward.

| Linear transfer time | First hot coolant at the spare fin inlet | Time without hot spare flow after old flow stops | Energy held in spare supply liquid at ramp end, above the initial state |
| --- | ---: | ---: | ---: |
| 10 s | 59.8 s | 49.8 s | 0.20 GJ |
| 55 s | 82.3 s | 27.3 s | 1.10 GJ |
| 120 s | 114.6 s | none in this screen | 2.18 GJ |

Before arrival, the old fin inlet still receives its share, `(1−x) × 39.83 MW`, but the spare inlet receives none of the new converter heat. That difference is accounted for as rising enthalpy in the spare supply liquid, not as heat left in the converter. At first arrival the two legs contain **2.18 GJ** above their assumed starting state. This is modeled moving inventory, **not** proven local storage or an allowable thermal excursion. With an already conditioned spare at incoming temperature, this idealized front disappears; holding it in that state has an unpriced standby heat and power cost.

Do not use the 120 s comparison as a minimum transfer time or a pass. It only avoids a complete interruption of hot inlet flow in this model; just before arrival, about **38 MW** is still in transit rather than reaching either inlet. For the next model, track the return leg and wall/panel temperatures, actual net rejection and source temperature limits; compare a conditioned bank against a controlled reduction of converter heat before touching radiators or the braking profile. The abrupt one-path failure remains a separate case.

### Stage the transfer before sizing standby preheat

Keep the same intact banks, ideal plug flow and load-shed electrical comparison. In the staged case, ramp spare flow from zero to half in 10 s, hold half until the modeled front first arrives, then ramp to full in 10 s. The first ramp displaces 2.5 nominal-flow seconds of fluid. The hold lasts `2 × (54.768 − 2.5) = 104.54 s`. Compare with a linear ramp of the same **124.54 s** total duration. Using front arrival to end the hold is a modeling device, not a control command.

| Profile | First hot arrival | Initial spare supply at 1,300 K: peak inlet deficit | Initial spare supply at 1,400 K: peak inlet deficit | Ideal pump electricity over the transfer |
| --- | ---: | ---: | ---: | ---: |
| Linear | 116.80 s | 37.36 MW | 18.68 MW | 379 kJ |
| Staged | 114.54 s | 19.92 MW | 9.96 MW | 220 kJ |

Deficits are measured against instant delivery at the **fin inlet**, not against actual radiation. The staged case keeps half of the duty on the old pair until first arrival instead of leaving it with only 6% just before first arrival in the linear case. For uniform initial spare supply temperature `T₀`, let `h = (T₀ − 1300 K) / 200 K`. Before first arrival the displaced liquid carries the preloaded share into the fin inlet. The remaining inlet deficit is `39.83 MW × x × (1 − h)`, and the two supply legs contain `2.182 GJ × h` of initial preheat above the 1,300 K reference. Neither profile changes the 2.18 GJ ideal inventory at first arrival above that reference. A 1,500 K initial supply is the zero-deficit control, not a target standby temperature.

At an **illustrative** peak inlet deficit of 10 MW, the linear case needs about 1,446 K and 1.60 GJ of initial supply preheat; the staged case needs about 1,400 K and 1.09 GJ. The difference is about **0.51 GJ** of energy to put into standby ahead of the transfer, not additional radiator capacity. The pump-energy column integrates `6.093 kW × [(1−x)³ + x³]`; both profiles still peak at 6.09 kW and fail the routine emergency endpoint budget. It excludes fixed loads, valve work and preheat.

Use the staged transfer as the first intact-bank transient to check, not as the selected operating procedure. Price heat and power to bring the reserve to temperature and hold it there. Require usable fin rejection and acceptable converter/return temperatures before the final ramp. This screen does not establish mixed-bank braking behavior, hardware limits, or safe abrupt isolation. No change to geometry, radiator size or reference flight.

### The return temperature can limit the final ramp

Supply preheat lowers the fin-inlet deficit, but a warmer **return at the converter** reduces the heat the converter can put into the fluid at the same flow and outlet temperature. Keep the 47.42 kg/s flow and a trial 1,500 K converter outlet ceiling. Hold the old return at 1,300 K and let `x` be the spare flow fraction. For a spare return temperature `Tᵣ` at the converter, the upper bound on heat acceptance is `39.83 MW × [1 − x × (Tᵣ − 1300 K) / 200 K]`. It assumes perfect heat exchange and no hardware or pump penalty beyond the prior screen.

| Spare return at converter | At 50% spare flow | At 75% spare flow | At 100% spare flow |
| --- | ---: | ---: | ---: |
| 1,300 K | 39.83 MW | 39.83 MW | 39.83 MW |
| 1,350 K | 34.85 MW | 32.36 MW | 29.87 MW |
| 1,400 K | 29.87 MW | 24.90 MW | 19.92 MW |
| 1,450 K | 24.90 MW | 17.43 MW | 9.96 MW |

For example, with a 1,400 K spare return, even a half-flow hold requires about 10 MW less converter heat input or an independently demonstrated sink for the difference; full transfer raises that gap to about 20 MW. If converter heat can actually be reduced by 10 MW, full transfer at this flow and outlet ceiling would still require the spare return to be about 1,350 K or cooler. The earlier 10 MW **fin-inlet** deficit was only a comparison and does not establish that the converter can tolerate or shed 10 MW. Supply and return temperatures are independent inputs to this screen; a 1,400 K standby supply does not imply a 1,400 K return.

For a timing control only, give the return leg the same fluid volume as the supply leg and omit exchanger and panel residence. The parcel that first reaches the spare fin at 114.54 s reaches the converter again at **171.80 s** under the earlier ramp, **47.27 s after** old flow stops. Return flow exists earlier; this is a parcel marker, not a first-flow or temperature result. Holding half flow until that marker would put it at **224.07 s**, with full transfer at **234.07 s**. The extra 109.54 s costs about 167 kJ in the ideal pump term alone, not including standby heat, auxiliaries or continuous losses. The hold does not change the full-flow power shortfall on routine emergency supply.

Use measured or modeled net fin rejection, return temperature at the converter, and the remaining source/storage margin as separate inputs to the final-ramp decision. The next comparison needs panel and pipe heat capacity plus a converter load-shed limit, so it can resolve those inputs over at least one full circulation. The parcel marker is not a switch command. No layout or flight-profile change follows from this screen.

### Brake handover checks: heat, power and arrival

These are independent controls for the Ø19.5 m × 115 m integration study. The planned case keeps both banks intact. The abrupt case removes that premise. Neither changes the reference flight, the hull or the assumed drive.

**Planned transfer: extra flow is not free.** At a spare return of 1,400 K, old return of 1,300 K and trial outlet ceiling of 1,500 K, restoring the full 39.83 MW at spare fraction `x` requires a total flow multiplier `r = 1/(1 − 0.5x)` relative to 47.42 kg/s. The intact-pair screen then charges `6.0934 kW × r³ × [(1−x)³ + x³]`, with the same 5 kPa interface trial and fixed pump efficiency.

| Spare share | Coolant flow for 39.83 MW | Ideal pump electricity demand | Within 8.36 kW load-shed budget? |
| --- | ---: | ---: | --- |
| 50% | 63.23 kg/s | 3.61 kW | Yes, with two intact pairs |
| 75% | 75.87 kg/s | 10.92 kW | No |
| 100% | 94.84 kg/s | 48.75 kW | No |

The rising branch crosses that optimistic budget around 70.33% spare. With only the spare in use, the maximum flow is about 1.111 times nominal and the return must be about 1,320 K or colder to carry 39.83 MW. At 1,400 K it can accept at most **22.13 MW** under these assumptions. This is not a switch threshold: real pump curves, auxiliaries, pressure limits and net fin rejection may tighten it. Recompute parcel travel using the actual flow history rather than the fixed-flow timing marker.

**Finite heat inventory check.** Independently hold nominal flow and both return temperatures fixed. Assume 10 MW less converter heat as a trial input, not a demonstrated capability. Ramp spare share from 50% to 100% in 10 s. The unaccepted heat rate is `max(0, 19.915 × x − 10) MW`: its integral during the ramp is 49.36 MJ, with 9.915 MW still unaccepted at the endpoint. If that endpoint is deliberately held for another 47.27 s as a stress test, the integral is **0.518 GJ** total. This is energy an independent sink would have to accept if the load stays on, not available storage and not the earlier standby supply preheat saving. The 47.27 s is an imposed duration, not a prediction of hot return. A passing transient must track both storage capacity and charge rate and balance deposited heat against net radiation and energy remaining in the hardware and coolant.

**Abrupt fault: a stop must occur at the same target.** Use an independent 1D check at 0.50c with nominal longitudinal proper deceleration 0.10 g. Impose 60% of nominal for 120 onboard seconds at brake entry. The 60% is a test input, not a conversion from available cooling. For `a = 0.980665 m/s²`, `y = atanh(0.5)`, `f = 0.6` and `d = fa × 120 s / c`, define `D(y,d) = 2 sinh(y − d/2) sinh(d/2)`. Resuming nominal braking leaves a miss `Δx = (c²/a)(1/f−1)D(y,d)`. For a recovery window `R` immediately after the fault interval, subtract `(c²/a)(1−1/g)D(y−d,gaR/c)` for a recovery at factor `g` before returning to nominal. A zero residual is a fixed-target stop; it need not occur at the original arrival time.

| Prescribed recovery | Fixed-target check |
| --- | --- |
| Resume nominal immediately | Stop 8.308 million km beyond target; cross it at 127.65 km/s, despite only 48 extra onboard seconds to zero speed |
| Recover only lost rapidity over one hour (+1.333333%) | Still overshoot by 101.10 km |
| Solve for position over one hour (+1.333350%) | Zero target miss by construction; hardware feasibility unknown |

A 10-minute position match needs about +8.00%. Applying the separate [intact static audit](ship-thermal-audit.md)'s 195.01 TW jet and 0.25 ppm placeholder locally gives about 3.90 MW extra deposition, more than its 3.30 MW intact fin margin. One hour gives about 0.65 MW extra on that basis, not a post-fault pass. Do not mix that static margin with the converter-loop budget above. The existing [range and fault screen](../tools/mission.py) samples a prescribed trajectory. A coupled case needs to integrate the actual longitudinal acceleration and along-track position with the selected mass and steering conventions, then report velocity at the original target and the location of zero speed alongside heat rejection and pump margins. Do not credit above-nominal thrust until the surviving thermal, electrical and propellant limits allow it.

### Six-minute coolant and panel energy screen

Run `node tools/brake_handover.mjs` for a reduced-order transient. Each bank has a supply and return pipe with the prior 54.768 s nominal displacement time. The converter apportions accepted heat by available return-side capacity without exceeding a 1,500 K outlet. Heat transfer into each bank uses effectiveness `1 − exp(−UA / (ṁ cₚ))`. One lumped panel per bank radiates as `kT⁴`. Choose `UA` and `k` so that 1,500 K supply, 1,300 K return and 1,250 K panel balance at 39.83 MW and nominal flow. This is a calibration by construction, not a measured fin or exchanger. The spare panel starts at a trial 1,000 K; its liquid starts independently at the temperatures below. Use 6 MJ/K panel heat capacity, with 2 and 12 MJ/K sensitivities. Pipe-wall capacity, external heating, preheat energy supply and switch losses remain unpriced.

The intact transfer ramps to half flow in 10 s, then completes the ramp either at 114.54 s or after the 224.07 s nominal marker time. These schedules are imposed, not triggered by a simulated sensor. The abrupt case removes the entire old bank at time zero and **grants instantaneous full nominal spare circulation**. The latter is an intentionally favorable hydraulic boundary, not the prior one-path failure case or a pump-power pass.

| Case, initial spare supply / return | Peak unaccepted converter heat | Unaccepted over 360 s | Net radiation at 300 s |
| --- | ---: | ---: | ---: |
| Intact staged, 1,300 / 1,300 K | 0 MW | 0 GJ | 40.59 MW |
| Intact staged, 1,400 / 1,300 K | 0 MW | 0 GJ | 41.41 MW |
| Intact longer hold, 1,400 / 1,300 K | 0 MW | 0 GJ | 42.59 MW |
| Abrupt loss, 1,400 / 1,300 K | 0 MW | 0 GJ | 36.73 MW |
| Abrupt loss, 1,400 / 1,400 K | 19.92 MW | ≈0.99 GJ | 36.81 MW |
| Same warm return, with an imposed 10 MW heat reduction | 9.92 MW | ≈0.48 GJ | 31.42 MW |

Radiation can briefly exceed converter input because the intact case also discharges thermal inventory, including from the old still-warm fin. Conversely, in the abrupt cold-return case zero converter deficit does not mean full rejection: the modeled surviving pipe fluid and panel end 1.91 GJ above their initial state. For the abrupt case with 1,300 K initial return and the trial reduced heat input, varying panel capacity from 2 to 12 MJ/K changes radiation at 300 s from 32.32 to 29.69 MW. Neither initial return temperature nor panel capacity is established for Orion. The sign of the spare's performance is sensitive to which inventory is credited at the start, not just how warm the supply starts.

Each run checks energy closure across converter input, unaccepted heat, circulation inventory and emitted energy. Refining from 64 to 128 cells per leg and from 0.1 to 0.05 s changed integrated rejection or unaccepted heat by less than 0.04 GJ in these cases. No converter buffer is credited. The next gate is to constrain the initial return and panel conditions and couple feasible pump flow to the fault; only then compare an explicitly finite buffer against a reduced-thrust trajectory at the fixed target. No geometry change or safe braking result follows from this screen.


### Reserve startup under an electrical cap

Extend the preceding six-minute screen without changing the coolant inventory, panel parameters or nominal flight. Remove the old bank at time zero and **assume both paths of the spare pair remain available**. Grant a linear startup from zero flow to the allowed flow in 10 s; compare instantaneous and 30 s startups. There is no model of the switch or pump acceleration. With the earlier 5 kPa interface trial and the cubic fixed-efficiency proxy, cap the spare flow fraction at `min(1, (P_available / 6.0934 kW)^(1/3))`. The routine emergency budget (5.327 kW) allows 95.62% of nominal flow, about 45.34 kg/s; the 8.36 kW load-shed budget allows nominal flow with 2.27 kW left for unpriced loads. Neither result proves the real pump can supply that flow. No over-nominal flow is credited. Advance each pipe cell using the integrated actual flow, including the startup ramp, rather than a fixed parcel-arrival time.

All cases below start the spare supply at 1,400 K and its panel at 1,000 K with the trial 6 MJ/K capacity. The 10 MW reduction is imposed from the fault instant, not derived from thrust or demonstrated converter behavior.

| Spare startup / budget | Initial return | Imposed reduction | Unaccepted heat over 360 s | Net radiation at 300 s |
| --- | ---: | ---: | ---: | ---: |
| Instantaneous / routine | 1,300 K | 0 MW | 0.08 GJ | 36.05 MW |
| 10 s / routine | 1,300 K | 0 MW | 0.28 GJ | 35.74 MW |
| 30 s / routine | 1,300 K | 0 MW | 0.68 GJ | 35.17 MW |
| 10 s / routine | 1,300 K | 10 MW | 0.12 GJ | 30.15 MW |
| 10 s / routine | 1,400 K | 0 MW | 1.28 GJ | 35.87 MW |
| 10 s / routine | 1,400 K | 10 MW | 0.69 GJ | 30.57 MW |
| 10 s / load-shed | 1,300 K | 0 MW | 0.20 GJ | 36.38 MW |
| 10 s / load-shed | 1,400 K | 0 MW | 1.18 GJ | 36.47 MW |
| 10 s / load-shed, imposed 80% flow limit | 1,300 K | 0 MW | 0.78 GJ | 36.15 MW |

The peak deficit at the beginning of a zero-flow startup approaches the whole imposed load (39.83 MW, or 29.83 MW in the reduced-load cases). The energy column is the cumulative heat not accepted by the converter loop, not an available buffer capacity or stored energy in the flowing coolant. An independent sink covering the entire deficit without discharge would need at least that much usable energy capacity and the corresponding instantaneous acceptance rate. With nominal spare flow, a 10 s cold-return ramp alone produces the triangular deficit `39.83 MW × 5 s ≈ 0.20 GJ`, even before a warm return can reach the converter. A faster restoration of electrical power cannot remove the deficit during a zero-flow interval. Pump electricity is counted separately (about 1.88 MJ routine or 2.15 MJ load-shed during 360 s); its heat destination is not included in the hot-loop energy balance.

These are results from `node tools/brake_handover.mjs`, using 128 cells per leg and 0.05 s steps; the 64-cell / 0.1 s comparison stays within 0.05 GJ of the reported totals. An additional 256-cell / 0.025 s check of the no-reduction routine cold/warm return and load-shed warm return changes the integrated unaccepted heat by up to 0.032 GJ, so the values are approximate. All checked energy balances close to within 0.002 J numerically. That verifies bookkeeping, not the physical assumptions.

**Next integration gate:** a finite independently available heat sink, an allowable converter temperature excursion, or an explicitly imposed interruption of the fictional heat input. Do not equate any of these coolant fractions with available longitudinal acceleration. The loss of only one surviving path, real pump curves, electrical transients, standby conditioning and thermal capacity remain separate unknowns. No hull, coolant material, hardware, fin geometry or braking profile is selected by this result.


### A thermal buffer must recover, not merely survive startup

Extend the preceding trial to 1,800 onboard seconds with a purely abstract extra heat inventory. Assume the store starts empty, is independently available after loss, and has separately imposed usable energy, maximum acceptance rate and maximum discharge rate. At each step, the store can accept only the remaining heat that the converter loop cannot accept, up to both its rate and its remaining capacity. It can discharge only into spare **converter-loop acceptance capacity** after the current heat input is carried. That energy travels through the same pipe and panel model before being emitted; dispensing heat into a loop is not immediate radiation. No separate radiator, instantaneous reset, real heat storage material, hardware mass, or source temperature response is credited. This mathematical trial is not a storage design.

Keep the preceding 10 s startup and full imposed 39.83 MW heat input, 1,400 K spare supply and 1,000 K initial panel, with both spare paths available. Compare two illustrative capacity brackets: 0.35 GJ with the cooler initial return and 1.40 GJ with the warmer initial return. Both are given a hypothetical 40 MW charge limit and 5 MW discharge limit unless noted. They have not been derived from a component.

| Initial return / electrical case | Trial store | Store at 360 s | Store at 1,800 s | Heat still unaccepted over 1,800 s |
| --- | ---: | ---: | ---: | ---: |
| 1,300 K / routine | 0.35 GJ | 0.00 GJ | 0.35 GJ | 0.14 GJ |
| 1,400 K / routine | 1.40 GJ | 0.32 GJ | 1.00 GJ | 0.00 GJ |
| 1,300 K / load-shed | 0.35 GJ | 0.00 GJ | 0.00 GJ | 0.00 GJ |
| 1,400 K / load-shed | 1.40 GJ | 0.09 GJ | 0.08 GJ | 0.00 GJ |
| 1,300 K / routine, 20 MW acceptance limit | 0.35 GJ | 0.00 GJ | 0.35 GJ | 0.19 GJ |
| 1,400 K / routine, no discharge | 1.40 GJ | 1.28 GJ | 1.40 GJ | 0.35 GJ |

The cold routine case is a particularly important counterexample: by six minutes the store has emptied and no residual heat has been lost from the balance, which looks favorable. By 30 minutes it is full again and a further 0.14 GJ cannot enter either the loop or the store. Reducing the acceptance-rate limit to 20 MW additionally leaves 0.052 GJ unaccepted during early startup, even though room remains in the store. The warm load-shed case accepts all imposed heat over the half hour but has not reset its store. These are not repeated-fault passes.

An independent equilibrium calculation explains the slow return of the deficit. In the existing lumped fin calibration, at the outlet ceiling, let `h = f × ṁ_nominal × cp` and `e = 1 − exp(−UA/h)`. Solve `h e (1500 K − T_panel) = k T_panel⁴`. At routine 95.618% nominal flow, the calculated equilibrium rejection at the ceiling is **39.35 MW**, approximately **0.48 MW below** the imposed 39.83 MW. A finite store cannot close that sustained imbalance; in the model it eventually fills again. At nominal flow the calibration gives 39.83 MW exactly, leaving no sustained surplus for resetting a nonempty store. The surviving system needs an independently demonstrated heat-input reduction, additional rejection/transfer capacity, or another heat destination before a buffer can be credited as a renewable reserve. The 0.48 MW is a property of the trial panel/UA calibration and pump proxy, not a measured shortfall or a selected hardware requirement.

Reproduce with `node tools/brake_handover.mjs`: the long-horizon runs use the same 128-cell, 0.05 s grid, with 64-cell / 0.1 s controls. Integrated radiation, unaccepted heat and final store energy differ by less than 0.05 GJ; numerical energy closure including both moving thermal inventory and abstract store is within 0.06 J. The equilibrium equation is a separate calculation, not based on interpreting a transient plot. The next comparison must separate a real recovery margin from an added reservoir and establish what can be assumed about heat input; do not map the heat deficit to a thrust fraction or select new geometry based on these limits alone.


### Separate a recovery margin from a reservoir

Keep the same 30-minute model, routine electrical cap, 10 s startup and 0.35 / 1.40 GJ abstract inventory cases. Compare two independent **imposed thermal-accounting premises**, not proposed hardware: either reduce heat entering the modeled system by a constant amount from the fault instant, or give the store a separate heat destination of the same nominal capacity. In the latter case the source input stays unchanged. Independent rejection can draw only from the actual stored energy, and its energy is recorded separately from fin radiation. Charge and release through the existing loop still obey the previous limits. The added destination has no selected mechanism, temperature, area, power cost or mass and must not be interpreted as a rated radiator. No additional coolant flow is granted.

| Imposed change from fault instant | Cooler initial return: store at 30 min | Warmer initial return: store at 30 min | Warmer return: last time above 10 MJ |
| --- | ---: | ---: | ---: |
| None | 0.35 GJ (full; 0.14 GJ unaccepted) | 1.00 GJ | Beyond 30 min |
| Heat input −0.5 MW | 0.00 GJ | 0.13 GJ | Beyond 30 min |
| Heat input −1.0 MW | 0.00 GJ | 0.00 GJ | 379 s |
| Heat input −2.0 MW | 0.00 GJ | 0.00 GJ | 314 s |
| Independent rejection +0.5 MW | 0.00 GJ | 0.095 GJ | Beyond 30 min |
| Independent rejection +1.0 MW | 0.00 GJ | 0.00 GJ | 337 s |
| Independent rejection +2.0 MW | 0.00 GJ | 0.00 GJ | 240 s |

All twelve changed cases have zero unaccepted heat in this finite trial. The last-time column is a retrospective inventory marker, not a sensor threshold, an operating procedure or a guarantee of later reserve availability. In the baseline warm case the store has room at 30 minutes but still experiences a persistent steady-state deficit. A half-MW allowance is barely larger than the modeled 0.481 MW deficit and does not restore the warm inventory within the test window. The independent-rejection +1 MW warm trial removes about 1.003 GJ through the extra destination during the half hour; it must not also be credited to the modeled fins. Even with this premise the early transient still demands the separately imposed high-rate heat acceptance, not merely a low steady rejection.

The 0.5, 1 and 2 MW comparisons are a sensitivity scale for a fictional source load. They do not establish that any reduction is available from the source, that an independent destination could fit or survive, or that braking performance is maintained. A favorable inventory trace is not a repeated-fault qualification: it says nothing about standby conditioning, the unavailable bank, common failures, allowable temperature excursion or restoration of the original thermal state. Reproduce in `tools/brake_handover.mjs`: 64/128-cell comparison of the twelve new cases changes the integral of each heat destination or final store by less than 0.032 GJ; all checked balances close within 0.06 J. No geometry change follows. The next layout comparison should clearly distinguish the unresolved source/thermal assumptions from the fixed crew shell, rather than promote a bigger reservoir as a completed solution.

## Radiator glow and the SpaceX comparison

![Fin temperatures, visible glow and comparison with published SpaceX AI1 power](evidence/mission/thermal-glow.svg)

Use the single-bank row for the proposed dedicated routing. The eight-fin braking row assumes an additional thermal connection between banks. At departure all fins work. In darkness expect red surfaces, fading almost completely on coast and returning brighter under single-bank braking. Losing one more fin makes the remaining three brighter still. The load bars include loop mass and trial incident heating before diverting small leaks. At damaged brake onset 43.65 MW becomes 43.55 MW at the fins after diversion.

The model scales the existing 1,300–1,250 K profile by the fourth root of load over available capacity. Apparent peak temperature is an equivalent design estimate that includes the model's wear and bank derating. Peak luminance integrates Planck spectral radiance at 10 nm intervals with the [CIE photopic response](https://www.cie.co.at/datatable/cie-spectral-luminous-efficiency-photopic-vision) and assumed visible emissivity 0.9. The colors are illustrative. Coating spectra, sunlight, camera exposure and adaptation change what an observer sees.

[SpaceX AI1](https://new.spacex.com/spacexai/starmind) lists 175 kW average and 250 kW peak compute power. [SpaceX's prospectus](https://content.spacex.com/cms-assets/FINAL_Documents%20and%20Updates/SpaceX%20-%20EU%20Prospectus%20%28Approved%20by%20Bafin%29%20-%20June%205%2C%202026.pdf#page=84) describes orienting radiator panels toward deep space. The 306× comparison divides Orion's modeled departure heat by AI1 peak electrical payload. Neither source gives a comparable demonstrated radiator rating, panel temperature or specific mass. There is no basis to rank Orion as best in class. Its fins see open sky in about 45% of weighted directions. Proving heat transfer through the manifold, fin joints and coating is more useful than increasing the assumed maximum temperature.

## Matched Blender views

![Orion in the same three-quarter view with eight red fins, dark coasting fins and four brighter braking fins](evidence/current/Orion-phases.png)

[Departure](evidence/current/Orion-departure.png) · [Coast](evidence/current/Orion-coast.png) · [Braking](evidence/current/Orion-braking.png) · [Blender model](../models/current/Orion.blend)

Open the model in Rendered view or press F12. The timeline holds three separate steady states. Frame 1 is departure, frame 2 is coast and frame 3 is single-bank braking. These views use the visible experimental windings and brake loop mass, so the loads differ slightly from the unwrapped comparison above. The plumbing remains a mass and thermal assumption. The exterior geometry is unchanged.

| Frame | Active fins | Peak to aft surface | Peak luminance |
|---|---:|---:|---:|
| 1 · Departure | 8 | 1,078–1,037 K | 13.41 cd/m² |
| 2 · Coast | 8 | 548–527 K | <0.001 cd/m² |
| 3 · Brake onset | 4 | 1,140–1,096 K | 43.82 cd/m² |

The [shader builder](../tools/render_radiators.py) assigns the two broad faces of each fin to its alternating bank. Seven panels occupy 98.9% of each emitting face. The narrow edges and joints have no thermal emission. Cycles traces spill from the faces. Inactive blades still reflect their neighbors. Braking assumes bank A takes the full duty with bank B cold. The states omit warm-up, cooldown and any residual heat in the idle bank.

The [color calculation](../tools/radiator_light.py) samples 17 axial positions and integrates visible Planck radiance with [CIE 1931 observer data](../tools/data/README.md). It maps out-of-gamut colors to nonnegative linear RGB while preserving photopic luminance. One neutral scene-linear unit represents 85 cd/m² before AgX tone mapping. This is a fixed viewing choice. All three shots use a 76 mm lens, the same exposure and the original studio lights at half power. The real coating spectrum, ambient starlight and camera response remain unknown.

## Reproduce

The [saved results](evidence/mission/hot-return.json) use the [thermal model](../tools/hot_return.py) and [graphic generator](../tools/thermal_graphics.py). The first command is optional with the saved fit.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/probe_hot_return.py
python3 tools/hot_return.py
python3 tools/thermal_graphics.py
python3 -m unittest discover -s tools
```

To render the three stills from the saved model, run the following commands. The comparison sheet uses Playwright with Chrome or Chromium. Rebuild the scene with [render_current.py](../tools/render_current.py) if the thermal inputs change.

```sh
blender -b models/current/Orion.blend --python-exit-code 1 -P tools/render_radiators.py
python3 tools/radiator_sheet.py
```
