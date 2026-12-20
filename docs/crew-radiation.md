# Orion crew radiation audit

**Crew dose is unverified.** The selected Ø19.5 m ship carries the 20 cm D4 water shelter. Its mass and modeled water paths are consistent. The flight solver can reach the destination while the dose to each crew member remains unknown. The [machine-readable audit](evidence/mission/crew-radiation.json) reports a null dose rather than assigning zero to missing sources.

The [layer transport study](shield-layers.md) adds Geant4 energy deposition and secondary neutron counts for individual walls, including the 20 cm water baseline. The estimates below still require a whole-ship exposure model. See the [cosmic-ray trials](cosmic-rays.md) and [technologies to be invented](roadmap.md#technologies-to-be-invented).

## Dose budget

Use [NASA-STD-3001 Volume 1, revision C](https://standards.nasa.gov/standard/NASA/NASA-STD-3001_VOL_1), [section 4.8](https://www.nasa.gov/reference/4-0-human-performance/), as comparison criteria for a fictional ship. These criteria do not certify a relativistic mission.

- **Career exposure, V1 4030.** Each person must stay below 600 mSv NASA effective dose from spaceflight. At 4,755.61 onboard days, someone starting at zero has an all-source mean budget below 0.126167 mSv/day, rounded. Prior spaceflight dose reduces that budget. It cannot be shared among the four crew.
- **Solar events, V1 4031.** The 20 cm water guideline in Table 4.8-4 addresses long-duration solar particle protection. Confirming the separate effective dose limit of less than 250 mSv requires transporting the reference October 1989 proton spectrum through the ship.
- **Onboard sources, V1 4032.** Applying the nuclear-technology criterion of less than 20 mSv per mission year by analogy gives 260.4 mSv over this flight. This is part of the total budget. The fictional converter has no measured emission spectrum.
- **Galactic cosmic rays, V1 4033.** The free-space design criterion is below 1.3 mSv/day using NASA's reference environment and crew location weighting. Satisfying this daily criterion alone cannot establish career compliance. Even a hypothetical constant 0.5 mSv/day would accumulate 2,378 mSv over this mission.
- **Organ exposure.** The short-term and career organ checks in Table 4.8-1 require organ-specific dosimetry. The existing [unit-field sensitivities](mission-study.md#r1-controls-and-remaining-evidence) assume arbitrary fields and attenuation. They cannot supply NASA effective dose or organ measurements.

## What the water can establish

The [geometry calculation](../tools/crew_radiation.py) checks 10,000 directions per point through the jacket alone. It uses [UCL's liquid-water projected ranges from NIST PSTAR](https://www.hep.ucl.ac.uk/pbt/wiki/Proton_ranges) and the [NIST range definitions](https://pml.nist.gov/PhysRefData/Star/Text/programs.html). At 0.50c a stationary interstellar proton has about 145.15 MeV of kinetic energy in the ship frame before any interaction. This does not describe the spectrum after hitting the nose, or the full cosmic-ray field.

| Proton energy | Projected range in water | Closed cot paths shorter than range | Both plugs open, cot paths shorter than range |
|---|---:|---:|---:|
| 150 MeV | 15.77 cm | 0% | 3.11–3.43% |
| 200 MeV | 25.96 cm | 47.61–50.75% | 48.19–51.08% |

These are direction counts across four cot samples. They give neither a transmission probability nor a dose reduction. Scattering, range variation, nuclear reactions, incoming angles, materials outside D4 and secondary production are absent. The closed jacket gives no noseward water path at the D1–D3 center samples. The [optional cylindrical sleeve](water-study.md) is open at both ends.

## Evidence needed for verification

The [habitat coil trial](habitat-magnets.md) reduces some charged-particle entries and increases some winding hits. No dose credit is assigned.

1. Supply prior spaceflight doses, time at each crew station and time to shelter with either entrance unavailable.
2. Model the route-dependent charged and neutral spectra in the ship frame. Include the reference solar event and galactic environment, changing fluid inventory, magnetic field failures and penetrations. The [graphite comparison](r1-material-transport.md) alone gives no tissue response.
3. Specify separate angular and energy distributions for departure, braking and standby sources. The [drive energy ledger](mission-study.md#energy-cooling-and-frame) assigns nonjet energy to escape by assumption. Hardware heat cannot establish the fraction reaching the crew.
4. Transport primary particles and secondaries through the actual structure into tissue phantoms. Apply NASA quality and tissue weighting, check individual cumulative and organ limits, and quantify uncertainty against benchmark measurements.

Regenerate with `python3 tools/mission.py --write` and run `python3 -m unittest discover -s tools`.
