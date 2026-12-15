# Orion: radiator mass closure

[Design gates](design-gates.md) compare continuous 0.10 g flight with a 0.50 g departure burn, coast at 0.3400c and 0.50 g braking. Both take 12.78 years onboard. Here the question is whether adding radiators can close their own mass budget: a radiator that stays with the ship also raises the required thrust and increases the heat the drive must reject.

## Test case

- Use the existing ideal collimated 0.50c exhaust comparison. The departure mass is 13.99 times arrival mass in the continuous case and 4.12 times in the long-coast case. Departure is the worst drive-heat point for each profile under these assumptions: the ship is heaviest, acceleration during powered legs is fixed, and the dissipation ratio is constant.
- Assume the drive deposits **one millionth of jet kinetic power** into the hot loop (1 ppm). This is a sensitivity, not a measured efficiency, drive design or assertion about antimatter. That gives **1.102 / 1.624 MW of peak drive heat per tonne of arrival mass**, respectively.
- Assume **100 t of arrival mass before radiators**, solely to set a scale, and **10 kg per m² of emitting area**, counting both emitting faces in the same area convention as Layout A. Treat that areal mass as the entire radiator subsystem scaling with emitting area. Stationary non-area-dependent equipment belongs in the 100 t. No staging, no jettison and no thermal buffer. Both 100 t and 10 kg/m² are placeholders; neither was measured from the model.
- Give the radiator an unobstructed view to cold space and emissivity 0.90 at every temperature. Ignore heat deposited by incident particles, the cabin and cryogenics, and any temperature/material or pump constraints. These are optimistic radiative ceilings, not system performance. See [NASA thermal control](https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/). The hot loop is not a shared dump for the cabin and cold magnets.

## Results

| Surface temperature | Maximum areal mass for any positive payload, continuous / coast | Continuous: emitting area / radiator mass | Coast: emitting area / radiator mass |
|---|---:|---:|---:|
| 600 K | 6.00 / 4.07 kg/m² | No closure at 10 kg/m² | No closure at 10 kg/m² |
| 900 K | 30.38 / 20.62 kg/m² | 4,908 m² / 49.1 t | 9,415 m² / 94.2 t |
| 1200 K | 96.01 / 65.17 kg/m² | 1,163 m² / 11.6 t | 1,812 m² / 18.1 t |

The areal mass must be **strictly below** the listed zero-margin limit. At 600 K in this test, each newly added square meter makes more drive heat through its own mass than that meter can radiate. Simply making the same radiator larger cannot fix it. Even in the optimistic 1200 K case, the two profiles require **8.2× and 12.8×** the 141.57 m² of emitting area drawn on Layout A. These are area ratios, not prescribed wing spans. Hotter radiators do not establish that the drive can deliver heat to them at that temperature, that the radiators remain in the protection shadow, or that they survive the mission. Less incoming dust during coast is still a protection benefit, separately from this powered heat penalty.

## Reproduce the calculation

Use the departure-to-arrival mass ratios and peak jet factors from the [design comparison](design-gates.md#compare-duty-cycles-before-selecting-the-habitat). Let `M0` be the mass excluding radiators in tonnes; `s` is radiator subsystem mass per emitting area in kg/m²; `A` is emitting area in m². Let `k` be peak drive heat in W per tonne of arrival mass (jet kinetic power per instantaneous tonne × departure/arrival mass ratio × 1 ppm), and `q = ε σ T⁴` the ideal radiator flux in W/m².

```text
Arrival mass with radiators = M0 + s A / 1000
Peak heat balance: A q = k (M0 + s A / 1000)
A = k M0 / (q − k s / 1000), only if q > k s / 1000
s_max = 1000 q / k
```

With a fixed existing area the same balance can be inverted to cap the **onboard dissipation fraction**, rather than assuming it. Allocate other thermal loads before applying that limit. Refine the non-radiator mass using separate shield, hab/service and propulsion allowances next; 100 t must not migrate into the drawings as a measured ship mass. Keep the existing exterior as a film baseline until a lower-dissipation assumption or a larger, protected hot radiator arrangement is explicitly chosen.
