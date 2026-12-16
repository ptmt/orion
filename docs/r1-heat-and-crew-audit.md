# Orion R1: heat rejection and crew capacity

**Status: no whole-ship closure.** Keep the 0.10 g / 0.50c / 4.37 ly reference (13.02 years onboard). Treat the current four-blade Blender model and the eight-blade thermal trial separately. A total in MW cannot show that each heat source can get to space at a viable temperature.

| Heat source | Existing estimate | What actually closes? |
|---|---|---|
| Drive, hot loop | Eight-blade trial: 32.95 MW direct rejection at 1200–1150 K; departure requires 29.16 MW in the reference drive model (24.16 MW drive + a provisional, unallocated 5 MW). | Modeled emitting surface closes all-on by 3.79 MW; one worst blade out misses by 0.35 MW. At brake onset a surviving interleaved bank with 5% derating has 15.58 MW vs 14.83 MW required. No drive loss measurement, coolant delivery, installed exchanger or high-temperature material closure. |
| Coils, cryogenic loop | Sensitivity: 50 W at 20 K across active and cold reserve magnets; 4.0 kW electrical assumed for the coolers, about 4.05 kW at the warm end. The wider pair of 275 K panels gives 5.43 kW direct-to-sky in the earlier R1 view test. | Only that illustrative load and older geometry close in deep sky. The Earth-IR-only parking case has 4.27 kW net before Sun/albedo with the render-visible R1 hardware; the expanded hot blades, intercepted particle heating, coil services and storage refrigeration are not included. |
| Cabin, warm loop | Four occupants contribute about 0.58 kW average sensible plus latent heat using the NASA reference day. Other loads are unallocated. | No dedicated rejection loop demonstrated. Size for occupancy, dehumidification and exercise, atmosphere/water processing, avionics, lighting and heat leaking in from the drive and power systems. It must keep running in coast and during drive isolation. |

Sources: [hot radiator banks](r1-radiator-banks.md), [cryogenic load assumptions](r1-magnets-and-loads.md), [cold-panel R1 view test](r1-cold-view.md), [NASA metabolic reference day](https://ntrs.nasa.gov/api/citations/20210024855/downloads/BVAD_2.15.22-final.pdf#page=63). The metabolic number uses 12,426 kJ/day of direct sensible + latent load per reference person, not a cabin equipment or peak rating. Do not assign the cryostat warm-end or cabin loads to the 1200 K fins without a real transfer path, or count them both in dedicated loops and the placeholder.

The drive is the largest uncertainty. The start case assumes **0.25 ppm** of jet kinetic power arrives as ship heat, not 0.25 ppm of an actual measured engine loss. With the same mass ledger and 5 MW allowance, the eight-blade all-on ceiling is **about 0.289 ppm**; **1 ppm** would require about **102 MW** at departure. The 5 MW allowance is not a shield, power or service budget; tally deposition and cooling temperatures before allocating it. The original four-blade scene misses the drive case even at uniform 1200 K: 24.03 MW vs 28.21 MW under its original assumptions. These are sensitivity tests, not engine specifications.

For a separate cabin radiator, **a 5 kW example** needs **15.1 m²** of emitting surface at 300 K, emissivity 0.90 and a direct sky-view factor of 0.80, before absorbed heat or redundancy. That is a geometry scale, not a cabin load estimate. The actual face temperature must follow the cabin exchanger and transport temperature drops (or a heat-pump budget). Use `Q = A ε F σ T⁴` for this deep-sky screening case only. See [NASA thermal control](https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/).

## Crew: layout four, use two as the compact comparison

The protected Layout A bay is **175.57 m³ gross exterior envelope**, not net habitable volume. Shell, services, circulation, exercise, sanitation, workstations, private berths and shelter must be laid out before a capacity claim. NASA's [BVAD functional-space comparison](https://ntrs.nasa.gov/api/citations/20210024855/downloads/BVAD_2.15.22-final.pdf#page=42) gives roughly **116 m³ net for four** and **170 m³ net for six** for its particular reference layout, not minimums for 13-year Orion flight. Six would leave only about 5 m³ between that reference and Orion's gross envelope. Four is worth testing with protected stores outside the living bay; it is not yet a fit for the current model.

| Crew | Dry food reference | Historical ISS-style packaged food: volume |
|---:|---:|---:|
| 2 | 6.4 t | 45–60 m³ |
| 3 | 9.6 t | 67–90 m³ |
| 4 | 12.7 t | 90–120 m³ |
| 6 | 19.1 t | 135–180 m³ |
| 10 | 31.9 t | 224–300 m³ |

Scale [NASA BVAD Table 4-47](https://ntrs.nasa.gov/api/citations/20210024855/downloads/BVAD_2.15.22-final.pdf#page=123) by `crew × 13.02 × 365.25` person-days: 0.67 kg/person-day dry as one reference, 4.72–6.304 L/person-day as-shipped as an alternative. Four people plus all historical packaged food in the same bay would already exceed the envelope when compared with the reference functional volume, even before a real pressure shell. For ten, food alone exceeds the entire gross bay. Stocks, lifetime and waste are not solved by this arithmetic; the two references are **not additive**. No long-term radiation, gravity or life-support claim follows.

**Next design gate:** model a four-berth hab with explicit net volume and a separate protected cargo envelope, then compare the same cutaway for two. Assign dedicated warm cabin rejection and a measured or bounded cold-side heat ledger; keep hot-drive heat, shielding deposition and the mass and power bookkeeping explicit. Do not enlarge the hot blades for a cabin deficit by default.
