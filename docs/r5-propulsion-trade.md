# Orion R5 propulsion trade

**Research goal:** find out whether any propulsion architecture can accelerate and stop Orion on the same mission, then identify the smallest explicit fictional assumption that would make a coherent design possible. No drive is selected.

## Verdict

**No examined architecture closes the nominal crewed mission with demonstrated technology or a defensible integrated vehicle budget.** An energy source alone is not a drive. Orion is the first arrival and cannot depend on prepared destination infrastructure. Prioritize a self-contained, explicitly fictional drive and make the missing radiation and energy routing explicit. A two-ended sail network is retained only as a counterfactual. Do not select or remodel an engine yet.

## Common test

4.37 light-years, 0.10 g proper acceleration and braking, 0.50c cruise, 5 m nose-shield radius. Use the same illustrative 112.45 t arrival mass to compare first-order limits, then account for the hardware each architecture actually adds. Compare straight braking (control) with the 35° nose-forward R5 arrangement, including the cost of protecting the other end or relying on destination infrastructure. Do not equate thermal closure with acceptable crew dose.

## First physical screen

For an ideal self-contained rocket with fixed effective axial momentum per unit expelled energy, written as an equivalent exhaust speed \(u\), straight acceleration and braking give a combined mass ratio of exp[2(c/u)atanh(0.50)]. This includes all energy leaving the vehicle, counts neither hardware mass growth nor reserves, and is not a law for sails pushed from outside.

| Ideal control | Departure / arrival mass | Interpretation |
|---|---:|---|
| Perfect axial photon exhaust (u = c) | 3.00 | Onboard mass-conversion limit, not a practical engine |
| 0.50c effective exhaust, straight both ways | 9.00 | Existing working-mass control |
| 0.50c physical exhaust, 35° cant at braking only | 11.47 | Existing R5 reference |
| 0.10c effective exhaust, straight both ways | 59,049 | Shows why lower exhaust speed needs a different mission or architecture |

The [R5 hot radiator geometry](r5-layout.md) rejects about 38.2 MW in the reference departure condition, versus 101.6 TW of ideal jet kinetic power in the 35° case. After the 5 MW unallocated heat allowance, at most 0.327 parts per million of the jet-power reference can return as onboard heat. This is a gate for that configuration, not a requirement for every architecture. An ideal photon rocket trades lower mass ratio for high power: even at 112.45 t instantaneous mass, 0.10 g requires about 33.1 TW of perfectly directed light, before practical losses; this is not its departure power.

## Candidate map

| Family | What supplies momentum | First question to settle |
|---|---|---|
| Chemical, conventional electric, fission-thermal | Onboard exhaust | How far do demonstrated exhaust and power scales miss the R5 mission? |
| Fusion, direct exhaust or via separate working mass | Fusion products or accelerated propellant | What fraction becomes directed momentum rather than escaping radiation or onboard heat? |
| Antimatter, direct charged products | Charged annihilation products | Can the neutral and secondary radiation avoid the ship in both phases? The [compact isotropic control](r5-drive-radiation.md) fails. |
| Antimatter as power for separate propellant | Accelerated working mass | What converts source energy into jet power, and where does the unconverted energy go? Containment is separate. |
| Onboard photon drive | Directed radiation | What could reach the ideal momentum bound without depositing prohibitive heat? |
| Beamed sail or externally powered propulsion | Incident beam or externally powered exhaust | How does a crew-scale craft receive power and come to rest without pre-existing infrastructure at the destination? [NASA's Starshot study](https://ntrs.nasa.gov/api/citations/20220004684/downloads/Starshot_Paper.pdf#page=1) is a gram-scale comparison, not crew-scale validation. |
| Interstellar-medium-assisted propulsion or braking | Captured or deflected ambient matter | Does net momentum transfer help once drag, collection area and protection count? |
| Unknown-physics concepts | Unspecified | Record as fiction separately; do not score as closing a physics budget. |

For each candidate, identify the mechanism, phase-by-phase thrust and mass, source/jet/escaped/absorbed power separately, radiation species and crew exposure, stopping strategy and ship layout. Mark what is demonstrated, what follows from physics under stated assumptions, and what is fiction. End with a shortlist and the price of each assumption, or state that no option closes the baseline. Unproven efficiency or shielding should not be used to manufacture a passing result.

## Mission relief controls

Keep 0.50c as the nominal case. If no drive passes, test 0.45c first and 0.40c second, holding 0.10 g proper acceleration and braking and the 4.37 light-year distance. Hold the 0.50c physical exhaust and 35° braking cant **only** for the diagnostic mass ratio. No actual propulsion, heat balance or dose solution follows from these rows.

| Cruise | Onboard trip | Onboard coast | Departure / arrival mass | Apparent angles of stars initially at ±60° |
|---|---:|---:|---:|---:|
| 0.50c | 13.02 yr | 2.38 yr | 11.47 | ±36.87° |
| 0.45c | 13.46 yr | 4.07 yr | 8.61 | ±39.15° |
| 0.40c | 14.18 yr | 5.97 yr | 6.56 | ±41.41° |

At 0.45c the diagnostic departure mass falls by 25% **at the same arrival mass**, and the same stars still enter the fixed 90° forward camera. The trip is 0.44 years longer, with 1.69 extra years without thrust-provided gravity. Stores, life support, shielding, and actual arrival mass have not been rebudgeted. No baseline or scene change is made. For reproducibility, each powered leg spans (c²/a)(γ−1) and takes c atanh(β)/a onboard; divide the remaining distance by βcγ for onboard coast time. For the camera, use cos θ′ = (cos θ + β)/(1 + β cos θ); see [Bailer-Jones, Relativistic Optical Effects](https://www.cambridge.org/core/books/physics-of-interstellar-travel/relativistic-optical-effects/8FEE2575755EA0647911D62AE05D03DB).

## Sail departure and stopping are separate cases

- A departure beam does not by itself provide the opposite momentum needed to stop. Evaluate a destination beam (installed infrastructure), a separate onboard braking stage, destination starlight, and drag against the interstellar medium as distinct architecture assumptions.
- [Heller, Hippke and Kervella](https://doi.org/10.3847/1538-3881/aa813f) model photogravitational braking for an extremely low sail loading. Their optimized Alpha Centauri A incoming speed is about 0.057c, with about 75 years to Alpha Cen A/B and another 46 to Proxima in the modeled scenario. This is not a universal sail speed limit or an Orion-scale result.
- [Perakis and Hein](https://arxiv.org/abs/1603.03015) estimate approximately 29 years for an 8.25 t craft to brake from 0.05c to interplanetary speeds with magnetic and electric sails. This is a modeled reference, not a scaling law or proof of final capture. The braking sail is not Orion's charged-particle protection coil.

## Architecture comparison and assumptions

Unless stated otherwise, the ship departs and arrives at rest. The 112.45 t arrival figure is an R5 diagnostic mass, not a closed mass budget. Power below is measured in the instantaneous ship frame. An illustrative bound or an earlier model is not a hardware rating. An engine that keeps a small heat ledger can still expose the crew to unacceptable radiation.

| Architecture | Momentum and phase fit | Energy, heat and crew consequences | Minimum assumption or reason to reject |
|---|---|---|---|
| Chemical | Onboard hot propellant, km/s-class exhaust; symmetric R5 burns are out of scale. | Proven in flight; compact machinery does not solve the mass requirement. Suitable for local maneuvers only in this comparison. | No reasonable improvement in a chemical propellant closes R5. |
| Conventional electric | Accelerated ions; [Dawn](https://science.nasa.gov/mission/dawn/technology/ion-propulsion/) provides a flown low-thrust example. Roughly 30 km/s exhaust is four orders short of c. | Electrical supply, converters, and rejected heat grow with throughput; spaceflight heritage is not evidence for crew-scale 0.10 g. | A relativistic accelerator at this power would be a different class. Keep the existing working-mass idealization separate. |
| Fission thermal or fission electric | Thermal exhaust in the [NASA NTP reference](https://ntrs.nasa.gov/citations/20120012928) is constrained by operating temperature. An electric variant separates the reactor from the exhaust speed, not from its energy cost. | Reactor and conversion heat, neutron/gamma shielding, power equipment. Even the optimistic all-fuel conversion screen below misses R5. | Useful for different missions; neither raising temperature nor swapping the nozzle establishes an R5 drive. |
| Fusion, direct products or separate propellant | Charged products or a secondary jet. [Project Icarus](https://www.sciencedirect.com/science/article/pii/S009457651100021X) is a study, not a working engine. With a closed vehicle and ordinary fusion yields, increasing exhaust speed by accelerating less mass does not remove spent fuel or energy from the ledger. | Spectrum depends on fuel cycle; neutral losses, recirculating energy, secondary radiation and waste heat remain. | A normal fusion-only rocket is not a close fit; much lower speed, external staging/resources or a genuinely higher specific energy source changes the architecture. |
| Direct antimatter products | Fields could transfer momentum from charged products. Ideal directional example in the [radiation check](r5-drive-radiation.md) requires at least about 0.70 PW at the reference departure thrust for its assumed charge fraction and speed, **not** an internally consistent direct-drive trajectory. | Neutral radiation and secondary showers do not follow the jet. Compact isotropic trial rejects on deposited energy alone; crew dose remains uncomputed. | Needs both fictional mission-scale storage and credible momentum/radiation routing; moving the source outside is not enough. Keep as diagnostic comparison, not first choice. |
| Antimatter powering separate working mass | Working mass carries thrust, not the stored source. Existing reference: 101.6 TW departure and 41.4 TW at brake onset of **ideal jet kinetic power**, with R5 cant; source power is higher. | Thermal budget allows only 33.2 MW of the departure reference after other loads. Losses need a separately identified destination; an absorber near the ship is not a disposal mechanism. No crew dose established. | Two independent assumptions: stable mission-scale high-specific-energy storage, and a converter that directs useful output and sends almost all remaining energy away without relying on compact hull absorption. Strongest self-contained fiction candidate if explicitly labeled. |
| Ideal onboard photon rocket | Direct light momentum; straight case reaches the theoretical mass ratio 3.00 at 0.50c. At fixed arrival mass the departure and brake-onset ideal light powers are 99.2 and 57.3 TW. | With the same illustrative 33.2 MW departure allowance, the ship could retain no more than about 0.34 ppm of 99.2 TW. Real conversion and radiation pathways are unspecified; turning end-for-end changes which side needs protection. | Good upper-performance benchmark, not an engine proposal. Directed radiation and nearly loss-free mass conversion are separate requirements. |
| External light sail, source and destination beams | Orbiting infrastructure pushes from behind, and different infrastructure ahead brakes. Ideal reflection of 16.5 TW intercepted at 112.45 t gives 0.10 g. This is a local lower bound per burn with that mass, not transmitter power. | Storage and most source heat move off the ship; intercepted power, sail absorption, re-radiation, pointing loads and shelter geometry remain. [Starshot](https://arxiv.org/abs/1805.01306) models much smaller payloads, not an R5 vehicle. | Explicitly posit a preinstalled network, say how it got there, and carry a capture/failure fallback. Least exotic physics of the shortlist, largest mission-world assumption. |
| Source beam, onboard brake | The first beam could reduce carried departure propellant; payload still has to bring a braking system or accept a lower arrival speed. Even perfect axial onboard photon braking alone from 0.50c consumes a mass ratio of 1.73. | Moves departure heat off the ship but leaves the brake power and crew radiation problem, and adds sail mass. | Compare if the mission may carry a fictional brake but cannot assume destination infrastructure. Not a complete solution by itself. |
| Passive starlight or medium braking; ramjet | Starlight and ambient matter can exchange momentum with a sail; a ramjet must pay the drag of collecting its own feed. These are different from stopping with a beam. | Stopping studies below are at lower velocities. Collection/downstream losses, neutral matter and final capture remain unclosed. | Do not model ambient matter as free propellant or assume passive braking meets the acceleration schedule. Useful as a lower-speed branch. |
| Unknown-physics drives | No specified conserved momentum and power ledger. | No defensible mass, waste heat or dose predictions. | Fiction only; do not score as closing a budget. |

### Two more quantitative gates

- **Specific energy, not just nozzle speed.** For an ideal onboard fuel-only control, if usable mass defect q is fully converted into perfectly aligned momentum in the remaining expelled material, special relativity gives u/c ≤ √(2q−q²). An optimistic q = 0.007 (roughly hydrogen-to-helium mass defect, not an available high-rate engine) gives u ≤ 0.118c and therefore about **10,950:1** departure to arrival even with straight burns. For q = 0.00375 (D–T reaction scale before neutral losses), the ideal result is about **327,000:1**. Retained hardware and unproductive emissions worsen the fuel-only ledger. This is a bound for the stipulated onboard scheme, not a claim about externally fueled, staged or externally energized architectures.
- **Passive braking at fixed acceleration.** For an ideal cold, fully reflected hydrogen stream at a reference 1 atom/cm³ in the ambient frame, pressure in the ship frame is 2 n mₚ c² γ²β². At 112.45 t and 0.10 g, this requires an effective capture area about **1.10 billion m² at 0.50c** (circle radius about 19 km), rising to **146 billion m² at 0.05c** (radius about 216 km). This is an optimistic pressure comparison, not a sail size design or local density measurement. It explains why one cannot extrapolate constant 0.10 g to a stop on ambient drag: pressure goes to zero even with perfect reflection.

### Direct sail link: range, intercepted light and heat

The network scenario has two interstellar optical links, not two local pushers. At 0.10 g and 0.50c each powered leg spans **1.499 light-years**, so braking light must already reach the ship about 1.50 light-years from the destination. For a common inertial frame with source and destination stationary, braking starts in year 8.34 after departure and its first light must leave the destination in year 6.84.

At constant illustrative vehicle mass 112.45 t and perfect reflection, both end-of-boost and start-of-brake intercept **16.53 TW in the ship frame**. In the stationary frame, before diffraction or other spill, the corresponding beam power through a plane at the sail is **49.6 TW from behind** or **5.51 TW from ahead**. The factors come from the normal-incidence plane-wave flux transformation γ²(1∓β)². These figures are not transmitter specifications. At 0.45c the endpoint range falls to 1.160 light-years, but at the same mass and acceleration the ship-frame thrust power is unchanged.

As a diffraction scale check only, with ideal circular optics, 1 μm light, a 1 km diagnostic sail and the first Airy minimum at the sail edge, the effective aperture is about **35,000 km** across at 1.50 light-years. That convention intercepts roughly 84% for an ideal filled aperture; it is not a universal minimum, a sparse-array performance estimate, or a proposed build. A smaller sail tightens that requirement. The existing 10 m nose shield is not the sail. See [Bailer-Jones, Laser sails](https://www.cambridge.org/core/books/physics-of-interstellar-travel/laser-sails/2E1F5DA42395E347AC6B671DE696A4D4) and [Parkin's Starshot trade model](https://arxiv.org/abs/1805.01306) for source context.

On the ideal 1 km face, the mean received flux is about 21 MW/m². A hypothetical 600 K sheet with emissivity 0.8 to open space on each side radiates about 11.8 kW/m² in total, so an area-average equilibrium allows at most **about 560 ppm absorption** under those assumptions. Local peaks, actual emissivity and absorption in the two Doppler-shifted bands, mutual illumination and vehicle shadowing are not in that screen. Neither the aperture nor the heat estimate demonstrates a viable sail.

No small reserve substitutes for the destination beam: a full backup brake from 0.50c requires a mass ratio of 1.73 even for an ideal axial photon rocket; the 35° canted R5 working-mass control needs 3.82. Keep a preinstalled network, multiple shorter links, or accepting a different mission distinct from any demonstrated fallback. No baseline or scene change follows from this gate.

## First-arrival requirement

Orion is the first arrival. No destination transmitter, relay, depot, brake stage, or prior mission may be required. The baseline must stop under its own power; a departure-side assist can still be scored separately if the ship carries the entire stopping capability. Passive environmental braking is a sensitivity, not a credited baseline function. The requirement does not select a working engine or a radiation-safe attitude.

The active model is high-specific-energy propulsion with separate working mass. Use the existing ideal control (0.50c physical exhaust, 112.45 t arrival mass, 0.10 g proper acceleration) to compare a 180° flip with straight thrust versus nose-forward braking with a 35° cant. Neither row assigns a real source efficiency. Retain 0.50c cruise as nominal and 0.45c solely as a sensitivity.

| Cruise | Braking attitude | Departure mass | Mass at brake onset | Jet kinetic power at departure | Jet kinetic power at brake onset |
|---|---|---:|---:|---:|---:|
| 0.50c | Flip, straight | 1,012 t | 337 t | 79.7 TW | 26.6 TW |
| 0.50c | Nose forward, 35° | 1,290 t | 430 t | 101.6 TW | 41.3 TW |
| 0.45c | Flip, straight | 782 t | 296 t | 61.6 TW | 23.4 TW |
| 0.45c | Nose forward, 35° | 968 t | 367 t | 76.3 TW | 35.3 TW |

With f = 1 for straight and cos(35°) for canted braking, the brake mass ratio is exp[atanh(β)/(0.50 f)]. The departure ratio multiplies that by exp[atanh(β)/0.50]. In the ideal mono-velocity output limit, jet kinetic power equals thrust × c × (γ_exhaust−1)/(γ_exhaust β_exhaust f), using the phase's local f. Both the straight and canted numbers omit added shields, plumbing, power conversion and source losses. The flip is a lower-power control only; the rear end would face incident material and must earn its own protection and thermal fit.

At nominal cruise, keeping the nose forward costs roughly **278 t at departure and 14.8 TW at braking onset** in this fixed-arrival-mass comparison. At 0.45c, the canted reference drops departure jet power by 25% but brake-onset jet power by only about 15%. Holding the current canted R5 thermal allowances as a diagnostic (33.2 MW departure, 13.1 MW after one bank out at braking), this buys only about 0.44 and 0.37 ppm of respective jet kinetic power as onboard heat budget fractions at those two operating points. Those are total available fractions after other heat, not required source efficiencies, crew dose, or closure. Do not reuse the canted radiators' capacity for the flipped geometry without checking it.

**Next design gate:** keep nose-forward as the geometry control; compare it to a shielded flip at the same mission points. Track where the useful jet and unconverted output go for each attitude, whether they intersect the shield, radiators, or crews' line of sight, and separately account for onboard absorption and dose. If neither routing closes, report which assumption is still fictional instead of assigning an efficiency. This gate precedes engine selection or new geometry.

See the [R5 propellant budget and chart](r5-propellant-budget.md) for what the ideal trajectory requires in actual reaction mass and source mass.

At the same arrival mass, the departure difference is not a shield mass allowance. In the ideal 0.50c exhaust case the straight trajectory multiplies every retained tonne by nine at departure, so its net retained-mass crossover is **30.9 t**. The flip is lighter only if the total net retained penalty (rear shield, mounts and other changes, less any removed forward-brake hardware) is below that number. At the hypothetical 50% conversion, the crossover is 35.6 t for 0.50c exhaust or 29.3 t for 0.65c exhaust. Equal departure mass implies neither equal protection nor equal heat rejection. See [the exhaust comparison](r5-propellant-budget.md#exhaust-speed-sensitivity).

## Source-energy frontier independent of hull geometry

Can a less speculative source meet the same mission even if the tanks and radiators fit? As a comparison, cap onboard wet-to-final mass at **12:1**, in the ballpark of the current hypothetical self-contained study. This is not a new requirement. Retain the 35° nose-forward stop, 4.37 light-years and 0.10 g proper acceleration. For the onboard expulsion model with no dropped stages, perfect alignment and no non-jet loss, the most optimistic effective exhaust at usable mass defect q is u/c = √(2q−q²). At cruise rapidity η, the required ratio is exp(ηF/(u/c)), with F = 1+sec(35°) for both burns onboard or sec(35°) if an ideal home-side assist supplies all departure impulse.

| Departure and stop | Minimum usable mass defect for 0.50c within 12:1 | Ideal mass ratio for 0.50c at q=0.007 | Cruise ceiling within 12:1 at q=0.007 | Ideal onboard duration at that ceiling |
|---|---:|---:|---:|---:|
| Both legs onboard | 12.9% | 30,577:1 | 0.131c | 34.25 yr |
| Ideal home-side push; onboard stop | 3.71% | 292:1 | 0.236c | 20.34 yr |

The already-used 0.7% fusion comparison is an optimistic energy ceiling, not a practical drive. The home-side case assumes the same acceleration profile while granting free departure impulse; it excludes beam infrastructure, enlarged vehicle systems and sail mass. Even with that gift, ordinary fusion does not close the nominal mission with the illustrative mass ratio. Neither slower ceiling accounts for the extra life support and reserves, real conversion and thrust, dose, or heat. No baseline is changed. The conclusion is that further geometry work cannot, by itself, close this source-energy gap.

**Film sensitivity only:** in the [existing 90° forward shot](cruise-and-aberration.md), level source stars at ±60° would remain offscreen at both slower ceilings. A fixed 110° field at 0.131c or a fixed 100° field at 0.236c would let those stars enter naturally while leaving them offscreen at rest. Apply the aberration to the full-sky or overscan input; this is a framing alternative, not a reason to silently change the current shot or speed.

## Active and parked branches

- **Active:** self-contained working-mass drive with speculative energy storage and separate, unproven energy and radiation routing. Direct-products and photon cases remain references.
- **Sensitivity:** 0.45c with the same acceleration; not a new baseline.
- **Parked:** destination beam and other preinstalled infrastructure; useful only as counterfactuals for a different mission.
