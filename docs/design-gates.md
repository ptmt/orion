# Orion: what to settle before the next exterior freeze

Keep Layout A as a film baseline, not a closed ship design. Pause detailed nose-brake brackets until the mission, propulsion and heat budgets can be compared on the same mass assumptions. The [two-bay result](fore-brake-frame.md#compare-one-and-two-frame-bays) is still useful if that geometry survives: it reduces peak idealized transverse nodal reaction from 9.62 to 5.75 kN/t after local torsion closure. That does not validate strength or justify freezing the joint.

**Baseline decision:** use **0.10 g proper acceleration** during both burns. Use **0.50c as the cruise reference** for the [trajectory and optical test](cruise-and-aberration.md). The earlier no-coast and matched-clock rows remain comparisons, not alternate baselines.

The [latest integrated prototype](integrated-layout-r0.md) compares four longitudinal radiator layouts on the capped baseline, including the cost of retaining or reversing the protected face.

## 1. Propulsion and heat rejection are one decision

The [4.37 light-year mission](flight-acceleration.md) requires thrust proportional to **instantaneous whole-ship mass**. Use 0.50 g as a fast reference and add 0.10 g as a slower reference, both with symmetric proper acceleration, no coast and arrival at rest. These no-coast rows are separate from the adopted capped cruise reference.

| Reference | Axial thrust per tonne | Peak speed | Departure / onboard years | Total incoming dust energy | Peak incoming gas power on Ø8.2 m disk |
|---|---:|---:|---:|---:|---:|
| 0.10 g | 0.981 kN/t | 0.578c | 13.73 / 12.78 | 1.96 GJ/m² | 0.106 MW |
| 0.50 g | 4.903 kN/t | 0.883c | 7.28 / 5.38 | 9.81 GJ/m² | 1.41 MW |

The swept mass is identical in the [uniform medium](dust-flight.md). Incoming gas power is not heat deposited aboard; that depends on what is deflected, transmitted and absorbed. The slower flight trades a roughly fivefold drop in integrated dust energy for about 7.4 more onboard years, which affects the habitat, spares and consumables.

A clean scale check: suppose thrust comes from one perfectly collimated stream of massive exhaust in the ship frame. With exhaust speed `u` and Lorentz factor `γe`, the ideal exhaust kinetic power is `F × γe u / (γe + 1)`. The ideal mass ratio below assumes this single constant-speed stream carries all discarded mass-energy, no staging, and no propellant resupply. It includes both burns. See [Fermilab's energy and momentum relations](https://uspas.fnal.gov/materials/18MSU/TM-1834-Revision-16.pdf#page=26). This is a scale probe, not an engine or antimatter-storage design.

| Flight | Ideal exhaust speed | Kinetic power in jet | Ideal mass ratio start/end | Emitting area at 600 K for test waste = 0.1% of jet power |
|---|---:|---:|---:|---:|
| 0.10 g | 0.10c | 14.7 GW/t | 5.36 × 10⁵ | 2,230 m²/t |
| 0.10 g | 0.50c | 78.8 GW/t | 14.0 | 11,900 m²/t |
| 0.50 g | 0.10c | 73.7 GW/t | 1.13 × 10¹² | 11,100 m²/t |
| 0.50 g | 0.50c | 394 GW/t | 258 | 59,600 m²/t |

Power and area in this table are **per instantaneous tonne**; mass ratios are whole-flight, ideal start/end values. The test waste ratio is an illustrative sensitivity, not a measured dissipation fraction or conversion efficiency. Jet energy leaves with the exhaust and is not itself a radiator load. The [entire drawn hot wing](systems-layout.md) has only 141.57 m² of nominal emitting area and an optimistic 0.94 MW ceiling at 600 K and emissivity 0.9, with clear views and no incoming heat or other loads ([NASA heat balance](https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/)). Even at the lowest test row that is less than the test waste from **one tonne**. The mismatch is specific to this heat-coupled example, not a general impossibility result. The inverse requirement is `available drive heat budget / jet power`; volume and mass are still unknown. Ignore cant loss here to give the most favorable axial case.

**Decision needed before detailed hardware:** for each flight, set a dry/wet mass range, thrust versus time, acceptable onboard dissipation, hot-loop temperature and available emitting area. If the fast case remains open only with an advanced, mostly exhaust-carried energy assumption, label that assumption explicitly rather than hiding it in the radiator shapes. Do not equate taking a smaller engine or lengthening the burn with a solved trajectory.

The [radiator mass closure check](radiator-mass-closure.md) adds radiator mass back into the thrust and heat budget. It tests whether growing the drawn wing can close the problem before allocating more exterior space.

### Compare duty cycles before selecting the habitat

Both references above provide thrust gravity throughout the flight except during reversal. Add a controlled coast comparison on the same 4.37 light-year route, with symmetric powered legs, a uniform dust column and arrival at rest:

| Profile | Peak speed | Departure / onboard years | Onboard coast | Incoming dust energy | Ideal start/end mass ratio at 0.50c exhaust |
|---|---:|---:|---:|---:|---:|
| 0.10 g continuous | 0.5781c | 13.73 / 12.78 | 0 yr | 1.96 GJ/m² | 13.99 |
| 0.50 g burns, matched onboard time | 0.3400c | 13.53 / 12.78 | 11.41 yr | 1.07 GJ/m² | 4.12 |
| 0.50 g burns, matched peak speed | 0.5781c | 8.79 / 7.49 | 4.93 yr | 3.53 GJ/m² | 13.99 |

At matched onboard time, the long coast cuts incoming dust energy by 45% and reduces the ideal start/end mass ratio. It requires two burns of about 8.2 onboard months each, with 11.41 years between them without thrust gravity. At matched peak speed, coasting instead increases incident dust energy by 80%: more of the route is spent at top speed. These are incoming kinetic energies, not predictions of grain damage, dose or crew survival.

During either 0.50 g burn the jet kinetic power per **instantaneous tonne** is five times the 0.10 g value for the same exhaust assumption. At equal **arrival mass**, the matched-clock case instead starts with 1.47 times the total jet power because its ideal departure mass is lower. At the same proportional loss that also raises initial heat rejection by 47%; the long coast does not size away peak rejection during months of burn. These ideal mass ratios exclude reserves and a closed hardware mass budget.

In the matched-clock case, 97.1% of incident dust energy arrives during coast. In an idealized flip comparison with the same projected reference area at both ends and no turn duration, keeping the nose forward until braking puts 1.45% of total energy on the aft-facing reference area; flipping just after acceleration puts 98.55% there. This does not resolve aft shield performance. It favors testing nose-forward coast first and reserving aft protection for the braking leg unless a nose-forward brake is feasible.

**Habitat gate:** keep the coast case in the comparison without selecting it. It only remains viable as an inhabited design if there is an explicit plan for long-duration operation without thrust gravity or a separate artificial-gravity system, with its mass, power and protected envelope included. Persistent thrust gravity would rule out this profile as drawn.

To reproduce the coast rows, use the constants from `tools/compare_design_gates.py`. For proper acceleration `a` and peak rapidity `η`, each powered leg spans `d = c²(cosh(η) − 1)/a`, with coast distance `L = D − 2d`. The two clocks read `2cη/a + L/(c sinh(η))` onboard and `2c sinh(η)/a + L/(c tanh(η))` at departure. Solve the onboard clock for `η` at 12.779786 years or reuse the continuous case's peak rapidity. The uniform-medium incident dust energy is `ρdust c²(cosh(η) − 1)(d + L)`, apportioned in the ratio `d/2 : L : d/2`. These coast cases are separate from the no-coast command below.

## 2. In parallel, bound the protection envelope

Keep the nose screen, neutral-dust layer and secondary shielding volumes reserved. Compare nose-forward braking with a flip before choosing the protected faces and the radiator attitude. Use the existing [incident particle ledger and fixed-stack checks](r1-material-transport.md#forward-graphite-control-for-the-flight-ledger) to bound what is intercepted and what can reach the cabin. Keep neutral grains, charged particles, deposited heat and downstream secondaries distinct. Neither the magnet geometry nor the shadow explains all four. Keep hot shield and drive, habitat and service rejection, and cold magnet refrigeration as different temperature loops.

## 3. Fix a minimum cabin envelope now; finish its design after the mission choice

Protect an occupied volume and service spine, keep the uninterrupted load path reserved, and track crew size, sleep/work space, consumables, spares and shelter as separate mass entries. Carry the longer onboard time in the slow case explicitly; don't convert the visual shell into a life-support or exposure claim. Defer interiors and screens, detailed nozzle brackets, and cosmetic hardware until the major envelopes stop moving.

The [first mass and stowage ledger](mass-and-stowage.md) compares food references with the gross protected bay and keeps departure, braking and arrival inventories distinct.

### Cabin orientation follows the braking choice

![Orion cabin diagram: coast has no thrust down; the down direction points aft during acceleration and flip braking, but noseward during nose-forward braking.](cabin-phase-orientation.svg)

The diagram keeps the hull and camera fixed. In nose-forward braking the nose screen still leads, but apparent down reverses from aft to noseward. A 180° flip keeps down aft once the same drive resumes; the stern now leads. The turnaround itself is not modeled. In orbit or on coast there is no sustained thrust-provided down.

Reserve attachment surfaces at both axial ends of the occupied volume and a weightless handhold route to the shelter. For the next Blender cutaway, keep a single tethered pouch visible in the same position in every shot: floating, pulled aft, then pulled noseward if the ship brakes nose-forward. The schematic is a shot plan, not an installed interior or a decision on the propulsion arrangement.

A full rotating deck does not fit the [current envelope](systems-layout.md) at the illustrative 4 rpm point. Even the full 3.0 m nominal cabin radius yields only 0.054 g at the rim according to `a = (2π × rpm / 60)²r`. Reaching 0.10 g at 4 rpm takes 5.59 m radius, outside the 4.10 m disk's ideal axial shadow. At the cabin station (22 m) and 1° incidence, the disk would need to be at least Ø11.95 m to cover that bare radius, before hardware and clearance. These are geometry sensitivities; neither 4 rpm nor 0.10 g is a crew-health criterion. Keep a separate gravity provision open as an option with its own mass and protected-volume cost.

Reproduce the scale check with `python3 tools/compare_design_gates.py`. This calculation does not choose an engine, set mass, certify protection, or alter the Blender exterior.
