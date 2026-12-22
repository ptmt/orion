# Orion primary generator comparison

The [Blender fit study](generator-fit.md) takes two independent 100 kW antimatter plants forward. It revises the panel lengths and moves both units to opposing forward bays. The comparison below sizes one plant.

**Carry the dedicated antimatter converter into the next layout study.** If Orion can convert 60% of annihilation energy into electricity, its generator sheds about one seventh as much heat as the dual Brayton fission concept. Most of the modeled mass difference comes from the radiators. The electrical conversion process and the miniature hardware are fictional. Keep fission as the engineering reference until the converter's emissions, shielding and heat path have been specified.

![Common-scale comparison of two proposed generator modules and their eight radiator strips](evidence/mission/generator-trade.svg)

[Full-size drawing](evidence/mission/generator-trade.svg) · [Calculated cases](evidence/mission/generator-trade.json) · [Electrical inventory](electrical.md) · [Roadmap](roadmap.md#power-generation-and-thermal-management)

## Same electrical service

Size one primary plant for **100 kW net** at the supply point used by the electrical inventory. Plant auxiliaries and conditioning come out of source power. The inventory already includes downstream delivery losses. Each design has two conversion channels and a shared heat rejection system. A second independent generator and startup storage are separate designs.

| At rated output | Dedicated antimatter | Compact fission, two Brayton units running |
|---|---:|---:|
| Source power | 166.7 kW | 554 kW thermal |
| Net electrical efficiency | 60% assumed | 18.1% concept estimate |
| Plant waste heat | **66.7 kW** | **454 kW** |
| Fuel consumed over 15 full-power years | **0.439 g antimatter + 0.439 g ordinary matter** | **3.20 kg U-235 equivalent fissioned** |
| Module reservation, diameter × length | 2.0 × 3.0 m | 2.4 × 6.0 m |
| Module envelope | 9.4 m³ | 27.1 m³ |
| Eight separate radiator strips, each | 2 × 4.2 m | 2 × 30.0 m |
| Main emitting area, both faces | 134.4 m² | 960 m² |
| Plant and controls before main cooling | 2,684 kg | 3,261 kg |
| Main cooling system | 672 kg | 4,800 kg |
| **Hardware subtotal** | **3.36 t** | **8.06 t** |

The module dimensions are proposed space reservations. Radiators, service clearances and distributed equipment sit outside them. Neither arrangement has been fitted to the ship. Subtotals exclude any additional protection needed for Orion's crew, an independent backup source, and changes needed for 15-year service. The 4.71 t difference disappears if the antimatter design needs that much more additional hardware than fission.

## Fuel and operating life

The endurance comparison supplies 13.149 GWh over 15 years at constant rated output. It is an upper-duty energy case. The [consumer inventory](electrical.md#operating-cases) averages 40.15 kW on a routine coast day and reaches 66.55 kW when braking, repairs and rescue overlap. With the mission's separate wear assumption the 100 kW rating falls to 92.5 kW after 15 years, leaving 25.95 kW above that overlap.

- **Antimatter.** Divide source energy by twice the speed of light squared to get the antimatter consumed. The equal mass of ordinary matter supplies the other half. At the same efficiency, following the average coast load would consume about 11.7 mg of each per year. Dedicated cartridges keep the plant available with both drives isolated. Startup, unusable inventory and reserves still need budgeting.
- **Fission.** Divide thermal energy by [82 TJ per kg of U-235 fissioned](https://world-nuclear.org/information-library/nuclear-fuel-cycle/introduction/physics-of-nuclear-energy). The 3.20 kg figure measures energy use. A reactor needs a larger initial fuel inventory. The reference reactor mass already covers its source assembly, so adding 3.20 kg again would double count fuel. A 15-year loaded core mass remains unknown.

At full output during an average coast day, either plant needs to divert 59.85 kW of unused electricity. Then the plant and electrical dump together shed 126.5 kW for antimatter or 513.8 kW for fission. Prefer following demand where possible. The electricity used by the crew and equipment has its own heat budget. The provisional [5 MW base heat](mission-study.md#energy-cooling-and-frame) stays unallocated pending a complete heat ledger.

## Hardware behind the estimates

**Antimatter.** Reserve two 100 kW direct conversion channels, one operating and one isolated. Each has a dedicated feed and can supply the essential bus. The proposed mass targets are 450 kg per conversion channel, 300 kg for cartridge systems and feeds, 600 kg for local shielding and 200 kg for mounts. Those targets total 2,000 kg before electrical controls and cooling. The [drive's](../mission_design.json) 90% jet efficiency and 0.12 ppm deposition do not establish generator efficiency. Here all unconverted energy counts as onboard heat. Check the radiation field and where that energy thermalizes before crediting the shield or loop.

**Fission.** Use the [NASA Glenn Jupiter Icy Moons Orbiter study](https://ntrs.nasa.gov/api/citations/20150012286/downloads/20150012286.pdf), particularly its operating modes, Figure 4 and Table 4. One reactor supplies two closed Brayton turboalternators. Running both at half output requires 554 kW thermal. With one at full output and one idle the study gives 496 kW thermal, **396 kW waste and 2.86 kg fissioned** over the same period. Keeping the larger radiator accommodates both modes. Sizing solely for the latter would reduce the subtotal to 7.44 t and strip length to 26.1 m.

NASA's reference system totals 4,115 kg, including 1,280 kg of conversion hardware, 854 kg of main heat rejection and 684 kg of electrical management and distribution. The remaining 1,297 kg covers the reactor, shield and associated equipment. The two converters alone occupy roughly Ø1.8 × 2.6 m. Orion's 6 m reservation adds space for the source and local shielding. The reference shield protects an instrument payload 30 m away. Crew dose and shutdown cooling remain open.

**Common electronics.** Carry the 684 kg reference electrical package on both sides as an allowance for controls, cabling, switchgear, electronics cooling and a full-power shunt. Keep 5 kW of plant losses local for this comparison. The reference electronics radiator handles 3.2 kW, so the remaining local losses still need a path. Hardware boundaries between plant and ship wiring must be reconciled before merging with the ship model.

## Why the cooling systems differ

NASA's main radiator has 170 m² of two-sided emitting area under its own cycle and geometry assumptions. The comparison removes that entire 854 kg loop and prices **both** Orion loops at the reference study's approximate 5 kg per m² of emitting surface. The 8.06 t subtotal is an Orion sensitivity, not NASA's published system mass.

Test eight independently isolatable strips at 400 K, with two failed at year 15. Use 0.90 emissivity, 0.92 fin effectiveness, a 200 K effective sink and an assumed 60% clear view. Give blocked directions zero heat rejection. The existing propulsion fins run much hotter and the habitat cylinder much cooler. Neither receives credit for generator cooling.

For the installed area, usable flux equals σ × (400⁴ − 200⁴) × 0.90 × 0.92 × 0.60 × 0.925 × 6/8, or **469 W/m²**. Divide plant waste less the local 5 kW by usable flux. Count both faces of eight 2 m strips and round each length up to the next 0.1 m.

| Change one assumption | Antimatter strip | Dual Brayton strip |
|---|---:|---:|
| 350 K surface | 7.4 m | 53.6 m |
| 400 K reference | 4.2 m | 30.0 m |
| 450 K surface | 2.6 m | 18.3 m |
| 45% clear view at 400 K | 5.5 m | 39.9 m |
| All strips available at 400 K | 3.1 m | 22.5 m |

These temperatures are effective surface sensitivities. The Brayton gas coolers and converter losses may require multiple temperatures. A hotter radiator needs a source capable of sustaining that temperature across the entire heat path. The [existing fin study](hot-return.md) measured about 45% clear sky for propulsion radiators. The proposed positions still need their own measurement.

At 30% electrical efficiency the fictional converter consumes 0.878 g of antimatter, rejects 233 kW and needs 15.3 m strips, bringing the subtotal to 5.13 t. At 80% those values fall to 0.329 g, 25 kW, 1.4 m and 2.91 t. Hold the source hardware mass fixed for this sensitivity only.

## Next layout decision

Reserve an uncrewed aft location outside the central coolant bore. Check the module, coolant paths, service access and all eight strips against the bow shadow, tanks, existing fin views, windings and cameras. Test loss of either channel, two isolated panels and a cold restart on storage. A shared source, radiator header or distribution failure can still disable both channels.

Keep the selected flight unchanged. Before rerunning it, reconcile the existing 2.263 t supply allowance and the separate 6 t backup reserve with actual hardware. Charge the proposed primary plant once and preserve an independent emergency supply.

Run `python3 tools/generator_trade.py` from the repository root to regenerate the drawing and results. Run `python3 -m unittest tools.test_generator_trade` to check the balances, mass accounting and radiator sizes.
