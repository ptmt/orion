# H2 · Four people on six transverse decks

**Detailed interior design follows the [reversible interior requirements](mission-habitat-basis.md#reversible-interiors).** Show both walking surfaces and the changeover during coast. Keep essential services available throughout.

[D2–D4 room briefs and Blender details](deck-briefs.md) · [Editable 20 cm shelter study](../models/habitat-h2/Orion-H2-20cm.blend) · [10 cm comparison](../models/habitat-h2/Orion-H2.blend) · [All floor plans](evidence/habitat-h2/plans.png) · [Shielding and mass](#what-can-surround-the-crew)

**Carry the 20 cm medical shelter and a separate, drainable working-fluid sleeve into a 0.45c comparison.** Keeping the shelter water aboard gives the crew a place to go after the last propellant is spent. The sleeve adds coverage around living spaces for most of the trip. The original 0.50c mission stays in the ledger and fails this combination. Neither version has a demonstrated crew dose.

![Six decks stacked nose to stern around a central spine, with two ladder trunks](evidence/habitat-h2/section.png)

The [room tour](../film/README.md#habitat-ascent) tests a later [focus room and virtual windows](cameras.md) in this envelope. The plans and stills below retain the original flight consoles for comparison.

## Which way is down?

The Ø12 × 22 m H1 exterior stays fixed. H2 uses 18 m of its barrel for six 3 m levels. A 200 mm slab allowance leaves 2.80 m before fittings. The tapered end transitions, ports and external hatches remain outside the room model. The cutaway hides foreground panels, gates and some fixtures. The [full floor plans](evidence/habitat-h2/plans.png) cut the editable scene 2 m above each departure floor.

| Phase at 0.45c | Onboard time | Crew orientation and work |
|---|---:|---|
| Departure at 0.10 g | 4.70 y | Feet toward aft, +X. D1 is above D6. Use the seating and floors as pictured. |
| Coast | 2.94 y | No apparent down. Close containers, restrain bedding and use both sides of the ladder trunks. Reconfigure before braking. |
| [Nose-forward braking](fore-drive.md) at 0.05 → 0.10 g | 6.16 y | Feet toward nose, −X. D6 becomes the upper deck. The former overhead becomes the walking side. |

The render shows **departure furniture**. Paired rails and restraint strips give mounting locations. The tables, treadmills, bunks, lighting and sanitary fittings still need reverse installations, and gates need protection for a fall in either direction. A fixed seat on the old floor would hang overhead for six years. Before a braking trial, demonstrate equipment changeover and continued medical access with one trunk closed.

![Six floor plans looking aft, with the two openings beside the spine](evidence/habitat-h2/plans.png)

| Deck | Departure floor x | Arrangement and intended use |
|---|---:|---|
| D1 | 23.3 m | Three workstations for flight, vehicle systems and communications. The fourth crew member can work elsewhere. Use local procedures and recorded exchanges during long delays. |
| D2 | 26.3 m | Four screened cabins, each with a restrained bunk, desk and private storage. Put the sleeping deck away from the workout and process machinery. |
| D3 | 29.3 m | Four-seat shared table, galley and lounge. Separate food handling from the service deck and retain a common room outside the duty stations. |
| D4 | 32.3 m | Care bench outside a four-berth shelter. Twin entries let the crew approach from either trunk. The shelter is a radiation geometry trial with no independent atmosphere. |
| D5 | 35.3 m | Two tethered running stations and wet-cell envelopes. Reserve additional space for resistance equipment, cleaning and vibration isolation. |
| D6 | 38.3 m | Two process rack groups, workbench, drawers and spares near the aft service routes. Water recovery, air treatment, waste isolation and power distribution need actual replaceable units. |

| [Flight deck](evidence/habitat-h2/flight.png) | [Private cabin](evidence/habitat-h2/cabin.png) |
|---|---|
| ![Flight consoles and restrained seats](evidence/habitat-h2/flight.png) | ![Desk, berth and footlockers](evidence/habitat-h2/cabin.png) |
| [Galley](evidence/habitat-h2/mess.png) | [Medical shelter](evidence/habitat-h2/20cm/shelter.png) |
| ![Dining area and galley](evidence/habitat-h2/mess.png) | ![Four cots in the deeper shelter](evidence/habitat-h2/20cm/shelter.png) |

### What NASA analogs informed

- [CHAPEA Mission 2](https://www.nasa.gov/missions/analog-field-testing/chapea/chapea-mission-2-crew-reflects-after-378-days-on-simulated-mars/) completed 378 days in October 2026. Its [activity plan](https://www.nasa.gov/humans-in-space/chapea/chapea-mission-2/) includes equipment failures, maintenance, exercise, cultivation and delayed communication. H2 separates repair work from meals and allows private downtime. No crop yield is credited.
- [NASA's HERA facility](https://www.nasa.gov/reference/jsc-surface-habitats/) uses three levels and individual sleep spaces for four. It informed the vertical zoning and separate cabins. Neither terrestrial analog tests chronic partial gravity, radiation or a 15-year voyage.
- [ISS exercise practice](https://www.nasa.gov/missions/station/iss-research/astronaut-exercise/) suggests a scheduling stress test of eight person-hours per day. Two independent positions need four hours each at equal utilization, or eight with one unavailable, before changeover. Two treadmills alone do not provide the range of countermeasures used on station.
- [ISS water recovery](https://www.nasa.gov/missions/station/iss-research/nasa-achieves-water-recovery-milestone-on-international-space-station/) demonstrated 98% in a particular system. At one US gallon per person-day, 21,915 person-days circulate 82.96 t. A steady 98% recovery would need 1.66 t of make-up water versus 4.98 t at 94%. The model charges this separately from shelter water and assumes the lost fraction remains aboard as waste. Initial loop fill, leakage, treatment supplies and replacement equipment are open.

### Two ways into medical

The [slab checks](evidence/habitat-h2/layout.json) locate the walking surfaces and both through-openings on D1–D5. D6 closes the bottom. The two 1.24 × 1.50 m trunks run beside the 0.78 m-radius spine. The [10 cm](evidence/habitat-h2/access.json) and [20 cm](evidence/habitat-h2/20cm/access.json) access trials sweep a 1.77 × 0.80 × 1.00 m box in ship XYZ along either trunk and then sideways into D4. Closed guards and plugs block it. Removing the gate bars and complete plug assembly clears the centered path. A 0.95 m-wide box fails at both 0.90 m doorways.

This uses conservative mesh bounds. It tests straight translation to the inner aisle, without gate motion, patient transfer to a cot, helper clearance or a hoist. A 20 cm water plug alone weighs 360 kg. Design captive powered slides with a manual recovery method before treating these entries as operational.

## What can surround the crew?

The [integrated water study](water-study.md) checks pump clearance, open plugs and retained sleeve mass on the selected converter hull.

[Directional samples](evidence/habitat-h2/columns.csv) · [Blender band fit](evidence/habitat-h2/band.json) · [Coupled mass and heat](evidence/habitat-h2/budget.csv)

**Keep three hazards separate.** A shelter can add material during a solar particle event near a star. Chronic galactic cosmic rays and the secondaries generated in material need a mission-integrated calculation. The [forward gas and dust problem](capped-baseline-loads.md) at relativistic cruise is directional, with an additional source of secondary particles. None of the following percentages is a dose reduction.

NASA's [radiation design brief, Rev G](https://www.nasa.gov/wp-content/uploads/2023/12/ochmo-tb-020-radiation-protection.pdf) recommends 20 cm water equivalent around the crew for solar particle events on missions lasting over six months beyond low Earth orbit. Its 10 cm added shelter example is a different case. H2 compares both depths using water alone. [Artemis I measurements](https://www.nasa.gov/humans-in-space/artemis-i-radiation-measurements-validate-orion-safety-for-astronauts/) motivate sampling different locations. [Artemis II crew systems](https://www.nasa.gov/reference/crew-systems/) use onboard warning and relocatable supplies. Orion should place dosimeters in D2, D4 and the flight deck, with personal monitoring and local alarms. No ground warning is assumed.

| At the D4 center | Directions intercepted | What happens late in flight |
|---|---:|---|
| All 24 existing aft tank envelopes | 7.62% | Upper geometric bound even before drawdown. It includes walls and empty space. |
| Optional 10 cm working-fluid sleeve | 78.19% | 77.96% cross at least 10 cm of fluid when full. Ends are open. Credit falls away as fuel is spent. |
| Ideal 20 cm water jacket with plugs closed | 100% | Remains aboard. At four cot points, opening both plugs drops directions with at least 20 cm to 96.43–96.81%. Near a doorway only 71.3% retain that depth. |

The [ray calculation](../tools/habitat_columns.py) samples 10,000 approximately equal-solid-angle directions per point. Increasing to 40,000 changed the reported percentages by less than 0.14 percentage points. It intersects analytic capsules, an annulus and nested rectangular boxes. It ignores construction seams, fasteners, ducts, partial fill, particle spectra, relativistic angular changes and interactions. The percentages overlap and cannot be added. The 1 t/m³ working-fluid proxy specifies density only. Its composition and shielding performance are unknown. Only ordinary working fluid is proposed around H2.

### Mass changes the choice

The sleeve extends from x = 20.5 to 37.6 m between radii 6.80 and 6.90 m. It clears the [twin-header meshes](fore-pickups.md) on both larger hulls. Holding its 73.60 t as permanent additional liquid exceeds the Ø19.5 single-cell budget by 61.43 t with its container. Instead, test transferring 73.60 t **from the existing usable inventory**, leaving the original tank capacity in place. At 0.45c with the deeper shelter and 98% recovery, reserve the sleeve until the final 0.72 onboard years, then draw it down. That schedule assumes successful transfer at the end of braking. Pumps, thin-wall stability, compartments, plumbing, slosh and a failure trapping that fuel are unverified.

The shelter occupies 6.40 × 2.70 × 2.80 m. The 10 cm liner leaves 40.30 m³ before furnishings and contains 8.084 t. The 20 cm liner leaves 33.12 m³ and contains 15.264 t. A 5% container mass proxy applies to each liquid volume. Both plugs are included. Charge all water as new retained inventory in this comparison. Reconcile any existing allocation before adding real parts.

| Ø19.5 × 115 m, 98% recovery | 10 cm water + sleeve | 20 cm water only | 20 cm water + sleeve |
|---|---:|---:|---:|
| 0.50c, one cell trapped | +2.02 t | −1.84 t | −5.52 t |
| 0.46c, whole slot trapped | +4.82 t | +0.97 t | −2.71 t |
| 0.45c, whole slot trapped | +48.75 t | +44.89 t | +41.21 t |

These are remaining fixed tonnes under the [fore brake assumptions](fore-drive.md), including 10 mm pickup tubes and 15 kg/m service routes. They retain the inherited habitat allowance. Furniture, shell, complete stores, joint stiffness and actual life support have yet to be reconciled. The 0.45c case takes 13.79 onboard years versus 13.32 at 0.50c. A longer voyage also increases exposure time. The speed comparison alone cannot establish the better radiation outcome.

**Next decision:** run particle transport on the occupied geometry at full, partial and empty sleeve states. Include both door states, penetrations, daily occupancy, stellar events, cruise gas, drive leakage and secondaries. Compare organ doses and uncertainty with a stated mission exposure criterion before claiming adequate protection. Independently validate pressure boundaries, smoke isolation and emergency ventilation.

## Reproduce

From the repository root with Blender 5.2 and Python 3, run the base generator first. The deep variant writes a separate scene and shelter view. The plans generator shifts and cuts temporary geometry in memory.

```sh
B=${B:-blender}
out=docs/evidence/habitat-h2
"$B" -b -t 9 --python-exit-code 1 -P tools/render_habitat_h2.py -- "$PWD"
"$B" -b -t 9 --python-exit-code 1 -P tools/render_habitat_h2.py -- "$PWD" --20cm
"$B" -b models/habitat-h2/Orion-H2.blend --python-exit-code 1 -P tools/render_h2_plans.py -- "$out"
"$B" -b models/habitat-h2/Orion-H2.blend --python-exit-code 1 -P tools/check_h2_access.py -- "$out"
"$B" -b models/habitat-h2/Orion-H2-20cm.blend --python-exit-code 1 -P tools/check_h2_access.py -- "$out/20cm"
"$B" -b --python-exit-code 1 -P tools/probe_habitat_band.py -- "$out"
python3 tools/habitat_columns.py > "$out/columns.csv"
python3 tools/habitat_budget.py > "$out/budget.csv"
python3 -m unittest discover -s tools
```
