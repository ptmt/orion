# Orion: load inputs for the 0.10 g / 0.50c baseline

This note updates the [cruise reference](cruise-and-aberration.md) for a 4.37 light-year mission. The earlier no-coast and matched-clock cases remain separate comparisons. The baseline uses 0.10 g on both powered legs, about 2.378 onboard years at 0.50c with thrust off, and 13.020 onboard years in total.

## Protection: preserve the exact cruise energy

At 0.50c the incoming hydrogen-as-proton proxy peaks at **145.15 MeV**. In the [same uniform medium](dust-flight.md) the Ø8.2 m disk receives a peak kinetic input of **59.5 kW** from incoming gas; that is not deposited heat. The 1.769 GJ/m² dust kinetic exposure separates as follows:

| Phase | Incident dust energy share |
|---|---:|
| Acceleration | 26.1% |
| Coast at 0.50c | 47.8% |
| Braking | 26.1% |

Keep a separate 145.15 MeV line in the incident H spectrum: it is 31.4% of the swept column and 47.8% of incident kinetic energy in the uniform model. The remainder is uniform in energy by count during the two constant-proper-acceleration legs. On the equal-area, axial reference, flipping at brake onset puts 26.1% of the input on the aft-facing reference; flipping at the beginning of coast puts 73.9% aft. The turn itself is not included. Nose-forward braking keeps the axial reference on the nose, without proving any actual shielding.

For the next material check use the published **140 MeV** RCNP graphite target with **11.0 cm** beamwise thickness and 0° outgoing neutron spectrum ([Iwamoto et al.](https://doi.org/10.1016/j.nima.2008.05.013), [SATIF-9 plotted measurement](https://www.oecd-nea.org/science/egsaatif/satif9.pdf#page=55)). Reproduce the benchmark point before evaluating a separate 145.15 MeV mission node. Verify lateral target dimensions, material density, detector acceptance and numerical normalization before claiming quantitative agreement. This benchmark is for forward neutrons, not all secondaries, primary transmission, dust damage or crew dose. Preserve the higher-energy benchmarks for the faster development cases.

## Hot loop and stowage

At the same assumed 0.50c ideal exhaust speed, the baseline start/end mass ratio is **9.00**. At the [1 ppm sensitivity used in radiator mass closure](radiator-mass-closure.md), peak drive heat is **0.709 MW per tonne of arrival mass**. Retaining 100 t of non-radiator mass, 10 kg per emitting m² and emissivity 0.90 in that optimistic test gives:

| Radiator temperature | Self-consistent emitting area including carried radiator mass |
|---|---:|
| 600 K | No closure at 10 kg/m²; the strict areal-mass ceiling is 9.33 kg/m² |
| 900 K | 2,686 m² |
| 1200 K | 718 m², about 5.1 times the drawn wing |

The 100 t and 1 ppm remain test inputs, not measured mass or demonstrated drive performance. No cabin heat, magnet heat, incoming heat, view obstruction or reserve is budgeted here.

At ten illustrative occupants and the same [food-reference rates](mass-and-stowage.md), the new crew clock means **31.9 t of dry food**, or separately **87.0–113.7 t and 224–300 m³** under the historical ISS as-shipped packaging assumption. These alternatives are not additive. The 176 m³ gross proxy still cannot fit that packaged reference even before allocating usable cabin or service space. No hardware, geometry, material or food architecture is frozen by this update.
