# Orion: what to settle before the next exterior freeze

Keep Layout A as a film baseline, not a closed ship design. Pause detailed nose-brake brackets until the mission, propulsion and heat budgets can be compared on the same mass assumptions. The [two-bay result](fore-brake-frame.md#compare-one-and-two-frame-bays) is still useful if that geometry survives: it reduces peak idealized transverse nodal reaction from 9.62 to 5.75 kN/t after local torsion closure. That does not validate strength or justify freezing the joint.

## 1. Propulsion and heat rejection are one decision

The [4.37 light-year mission](flight-acceleration.md) requires thrust proportional to **instantaneous whole-ship mass**. Use 0.50 g as a fast reference and add 0.10 g as a slower reference, both with symmetric proper acceleration, no coast and arrival at rest. Neither is selected.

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

## 2. In parallel, bound the protection envelope

Keep the nose screen, neutral-dust layer and secondary shielding volumes reserved. Compare nose-forward braking with a flip before choosing the protected faces and the radiator attitude. Use the existing [incident particle ledger and fixed-stack checks](r1-material-transport.md#forward-graphite-control-for-the-flight-ledger) to bound what is intercepted and what can reach the cabin. Keep neutral grains, charged particles, deposited heat and downstream secondaries distinct. Neither the magnet geometry nor the shadow explains all four. Keep hot shield and drive, habitat and service rejection, and cold magnet refrigeration as different temperature loops.

## 3. Fix a minimum cabin envelope now; finish its design after the mission choice

Protect an occupied volume and service spine, keep the uninterrupted load path reserved, and track crew size, sleep/work space, consumables, spares and shelter as separate mass entries. Carry the longer onboard time in the slow case explicitly; don't convert the visual shell into a life-support or exposure claim. Defer interiors and screens, detailed nozzle brackets, and cosmetic hardware until the major envelopes stop moving.

Reproduce the scale check with `python3 tools/compare_design_gates.py`. This calculation does not choose an engine, set mass, certify protection, or alter the Blender exterior.
