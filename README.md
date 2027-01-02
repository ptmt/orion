# Orion

Orion is a spacecraft design study and a short film concept. The 115 m ship carries four people on six decks behind a 19.5 m bow shield. The mission model assumes a fictional drive that accelerates the ship at 0.10 g to a cruise speed of 0.50c.

[![Orion with experimental magnetic windings around the habitat](docs/evidence/current/Orion.webp)](docs/evidence/current/Orion.png)

[Full render](docs/evidence/current/Orion.png) · [Radiator comparison](docs/hot-return.md#matched-blender-views) · [Blender scene](models/current/Orion.blend) · [Scale drawing](docs/evidence/current/Orion-A2.pdf) · [Habitat tour](references/Orion-Habitat-Tour.mp4)

The [experimental windings](docs/mission-study.md#experimental-render) block 8 of 32 habitat camera sightlines. Crew radiation protection remains unverified.

- **Engineering** — [Flight plan](docs/evidence/mission/flight-plan.png) · [Mission study](docs/mission-study.md) · [Roadmap](docs/roadmap.md) · [All studies](docs/)
- **Open integration check** — [Brake coolant pump power and pressure loss](docs/hot-return.md#pump-headroom-with-the-electrical-inventory) · [Spare-loop return temperature](docs/hot-return.md#the-return-temperature-can-limit-the-final-ramp) · [Brake handover and fixed-target checks](docs/hot-return.md#brake-handover-checks-heat-power-and-arrival) · [Six-minute coolant transient](docs/hot-return.md#six-minute-coolant-and-panel-energy-screen) · [Reserve startup and pump cap](docs/hot-return.md#reserve-startup-under-an-electrical-cap) · [Finite buffer and recovery](docs/hot-return.md#a-thermal-buffer-must-recover-not-merely-survive-startup) · [Recovery margin](docs/hot-return.md#separate-a-recovery-margin-from-a-reservoir)
- **Film** — [Two Taps · Cut 30](references/Orion-voyage-v30.mp4) · [Four Aboard · Cut 29](references/Orion-voyage-v29-180.mp4) · [Current plot](plot.md) · [Watch the opening](references/Orion-opening.mp4) · [Mara aboard Orion](film/performance/README.md) · [Screenplay](plot/screenplay.md) · [Story and route](plot/README.md) · [Making-of journal](docs/making-of.md) · [Flybys and production notes](film/README.md)

Run `python3 tools/mission.py` from the repository root to reproduce the selected mission.

## Optical protection and autonomous scout drones

During departure and final approach, meteoroids can approach from angles that leave the hull exposed beyond the bow shield. Orion would use two complementary systems during these low-speed phases.

- **Autonomous scout drones** would fly ahead and to either side of Orion, track objects crossing its path and relay predicted close approaches to the ship.
- **Optical stations** at the bow and stern would combine those reports with onboard observations. Given enough warning, pulsed lasers could deflect a larger meteoroid by vaporizing a small patch of its surface.

In [the film](references/Orion-docking.mp4), both scouts return to cradles behind the bow shield. The same pair can fly again at low speed near the destination once the forward brake jets are off.

**Why reuse the pair?** Carrying two pairs all the way would cost about 4.07 kg at departure per extra kilogram delivered, including propellant. This is the [flight model](tools/ship_model.py) mass ratio at 0.50c with [the selected converter](mission_design.json) and 20° brake cant, holding the rest of the ship fixed. If the first pair instead docks at a lunar station, only one pair crosses between stars in either case. The deciding costs then include the return maneuvers, station support and any difference in hardware mass.

For scale, the nine-second [return in the film](film/outbound/shots.js) requires about 21 m/s of velocity change per scout if played in real time. From formation to latch closure, integrate the magnitude of the vector sum of the scout’s ship-relative acceleration and Orion’s 0.10 g acceleration toward the bow. It excludes the preceding patrol, attitude control and reserves. A full energy comparison needs scout propulsion data and a trajectory to the alternative station.

Both systems are proposals. Detection range, laser power and the drones’ ability to maintain formation remain unverified. At 0.50c the mission model assumes no active interception of interstellar dust.
