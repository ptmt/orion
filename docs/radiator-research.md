# Orion radiator trade, December 2026

Keep the eight aft fins and the warm cylinder for the next design iteration. Prioritize a full heat path through one fin, isolation of a leaking section and control of the warm cylinder's active area. The [115 m mission](mission-study.md#energy-cooling-and-frame) has ample nominal radiating area. Its ability to deliver heat to that area during damaged braking remains unproven.

## How hot must the surface actually get?

Run `python3 tools/radiator_trade.py` from the repository root. The [script](../tools/radiator_trade.py) uses the [selected candidate](evidence/mission/candidate.json) and injects the three-fin condition at the first braking sample. The flight includes wear and incident heating. At year 7.699 the remaining fins can reject 56.924 MW against 42.597 MW required, including about 102 kW from the bow. That leaves an average duty of **14.2 MW per surviving fin** before allowing for unequal views. Departure averages 9.32 MW per fin.

The [sky calculation](../tools/check_split_layout.py) already weights a 1300–1250 K surface profile, both faces, seams, emissivity 0.90 and obstructions. It discounts the damaged bank by 5%. Scale every surface temperature by the same ratio, keeping the geometry fixed. The resulting capacity scales as `(peak / 1300 K)^4`. The last column applies a further 10% loss of useful output as a sensitivity, beyond modeled wear and bank discount.

| Peak surface | Departure margin, eight fins | Braking margin, three fins | Braking with further loss |
|---|---:|---:|---:|
| 1300 K | +91.79 MW | +14.33 MW | +8.63 MW |
| 1250 K | +67.64 MW | +6.06 MW | +1.20 MW |
| 1200 K | +46.21 MW | −1.27 MW | −5.40 MW |
| 1150 K | +27.31 MW | −7.74 MW | −11.22 MW |

Break-even peak surface temperature rises from **1209 K to 1241 K** under that extra loss. If coolant were available at 1300 K, the latter case would leave just 59 K between coolant and peak surface, with zero reserve. A measured 1200 K peak under the same loss would require about 14.5% more effective output from the surviving fins. Adding geometric area could also block existing faces. Recompute the sky view and the mass-dependent flight before changing the outline.

## What SpaceX and recent work tell us

| Evidence | Implication for Orion |
|---|---|
| NASA describes [Dragon's trunk](https://www.nasa.gov/wp-content/uploads/2017/06/ssp_51071-baseline_0.pdf#page=153) as a platform for its radiator and solar arrays. | Use the cylindrical exterior for warm rejection. Recheck each sector's view with magnets, service rails and cameras installed together. |
| [SpaceX Starmind AI1](https://new.spacex.com/spacexai/starmind) lists 175 kW average and 250 kW peak compute payload. These are advertised electrical loads. | Useful scale comparison for the 178 kW warm capacity. The page supplies no demonstrated heat flux or lifetime for a 14 MW hot fin. |
| [Huang et al., June 2026](https://www.sciencedirect.com/science/article/abs/pii/S1359431126011919) tested a NaK-cooled heat-pipe radiator under changing infrared loads. Increasing flow from 10% to full flow eliminated auxiliary heating in the reported test. | Test flow, bypass and restart under varying external flux. The heater result depends on their apparatus. |
| [NASA's February 2026 nuclear electric propulsion plan, p. 106](https://ntrs.nasa.gov/api/citations/20260001499/downloads/NEPTMP_SNP-PLAN-0043Ver1_1Baselined.pdf#page=111) projects 1200 K sodium and 1400 K lithium reactor interfaces and identifies integration and bonding challenges. | Screen lithium heat transport against a direct pumped panel. Even a 1200 K source would fall below the damaged braking surface requirement. Reactor interface temperatures alone cannot qualify a radiator. |
| A [recent numerical radiator optimization](https://www.sciencedirect.com/science/article/pii/S0142727X25003996) considers debris exposure alongside fin dimensions, operating temperature and flow. | Compare the area disabled by a puncture and by a header breach. Orion needs its own impact environment at 0.5c. |

## Three tests before resizing

The [thermal cross-talk model](thermal-crosstalk.md) now estimates the first item, including the forward feeds during braking.

1. **Measure heat reaching the warm loop.** At departure the 285 K cylinder has 129.19 kW spare over the 48.31 kW repair load. Net added heat equal to **0.173%** of departure hot duty would consume all of it. This is a budget ratio, not a predicted view factor. Trace blocked infrared rays to their destinations, include reradiation and conductive mounts, and account separately for heat reaching the cold stage. Avoid double counting internal transfers.
2. **Demonstrate warm temperature control.** With uniform view and no extra heating, only 27% of modeled available area is needed at departure to hold 285 K. Full-area equilibrium is about 206 K. Compare valved sectors with bypass and mixing through coast, shutdown and pump failure. Verify coolant freeze margin, heater demand and restart on emergency power.
3. **Compare two equal-duty assemblies.** Test a pumped panel with isolatable passages against short independent heat pipes coupled to a pumped header. Measure exchanger and joint drops, surface temperature maps, pumping power, mass including coolant and supports, and leakage after cycling. Apply both acceleration directions and a cold restart. Integrate the measured maps against local sky weights. Check the surviving header can deliver 42.6 MW after isolation and rerun flight with measured mass and power. The 2.8 t hot-loop allowance remains provisional.

These thresholds assume the fictional drive deposits 0.12 ppm of jet power onboard. At 0.25 ppm, brake onset alone would require about 83 MW including base and incident heat. That exceeds the worn three-fin rating even at the original temperature. Establishing where the drive energy goes has higher leverage than fine-tuning panel dimensions.
