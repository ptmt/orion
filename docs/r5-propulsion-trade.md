# Orion R5 propulsion trade

**Research goal:** find out whether any propulsion architecture can accelerate and stop Orion on the same mission, then identify the smallest explicit fictional assumption that would make a coherent design possible. No drive is selected.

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
