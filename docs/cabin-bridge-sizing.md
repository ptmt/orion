# Cabin bridge: what does lower acceleration buy in steel?

The [current Layout A model](systems-layout.md) has a 7.7 m gap between the ends of its named fore and aft longerons (x = 18.5 to 26.2 m). Its service spine and cabin envelope are not verified structural paths. The [flight profiles](flight-acceleration.md) give the acceleration cases below.

## Illustrative compression case

Assume a 100 t instantaneous mass accelerated through the cut (not Orion's known mass), carried equally by four straight 7.7 m steel tubes. Use Ø190 mm outside, consistent with the drawn longeron diameter, **not** a fit decision. Assume pinned ends, no intermediate lateral support, ideal concentric loading, E = 200 GPa and density = 7,850 kg/m³. Set the elastic Euler critical load to twice the service compression for this comparison only. This factor is not a safety standard or a certification margin.

| Proper acceleration | Total service axial load | Service load per tube | Computed wall | Steel mass, four tubes |
|---:|---:|---:|---:|---:|
| 0.50 g | 490 kN | 123 kN | 2.86 mm | 407 kg |
| 0.60 g | 588 kN | 147 kN | 3.47 mm | 491 kg |
| 1.00 g | 981 kN | 245 kN | 6.02 mm | 841 kg |

At fixed outside diameter, 0.50 g roughly halves the modeled wall and saves **434 kg of tube stock** against 1.00 g. That is not a mass saving for the ship as a whole; the joints, end frames, bracing, local reinforcement and cabin interfaces are not included. The modeled service stress is about 71–73 MPa, but no alloy strength or local buckling allowable has been selected.

## Calculation

For M tonnes of mass through a cut, service load is F = 1,000 M a in newtons. For N equally loaded columns use P = F/N. Euler buckling for pinned ends gives P_cr = π²EI/L² ([MIT mechanics lecture](https://ocw.mit.edu/courses/2-002-mechanics-and-materials-ii-spring-2004/bc25a56b5a91ad29ca5c7419616686f7_lec2.pdf#page=12)). This example sets P_cr = 2P. With outer diameter D:

- I_req = 2PL²/(π²E).
- Inner diameter d = (D⁴ − 64 I_req/π)^(1/4); wall t = (D−d)/2.
- Total tube mass = NρLπ(D²−d²)/4.

The required I scales with carried mass, acceleration and **the square of unsupported length**. An ideal intermediate lateral restraint that truly halves the effective length gives one-quarter of the Euler I requirement, not one-quarter of the finished bridge mass. It has to carry load into a sufficiently stiff structure. For a different mass or member arrangement, rerun the model rather than scaling the wall thickness linearly.

## What to model next

A straight copy of the inboard longerons uses cabin volume. Simply putting a nominal Ø190 mm tube completely outside the aft cabin rib does not fit the ideal unpadded 2° shadow in a conservative section check even before standoffs. Compare a reserved inboard spine with integrated cabin ring pickups; do not model an exterior four-tube bypass as an already viable solution. The next estimate needs component masses by station, real section/attachment geometry and a model of load sharing, which can be uneven. Check global frame buckling, local wall buckling, eccentricity, tension and joints under braking, and lateral/fatigue loads independently. These figures are sizing examples, not part specifications.
