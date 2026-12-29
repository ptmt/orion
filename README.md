# Orion

Orion is a spacecraft design study and a short film concept. The 115 m ship carries four people on six decks behind a 19.5 m bow shield. The mission model assumes a fictional drive that accelerates the ship at 0.10 g to a cruise speed of 0.50c.

[![Orion with experimental magnetic windings around the habitat](docs/evidence/current/Orion.webp)](docs/evidence/current/Orion.png)

[Full render](docs/evidence/current/Orion.png) · [Radiator comparison](docs/hot-return.md#matched-blender-views) · [Blender scene](models/current/Orion.blend) · [Scale drawing](docs/evidence/current/Orion-A2.pdf) · [Habitat tour](references/Orion-Habitat-Tour.mp4)

The [experimental windings](docs/mission-study.md#experimental-render) block 8 of 32 habitat camera sightlines. Crew radiation protection remains unverified.

- **Engineering** — [Flight plan](docs/evidence/mission/flight-plan.png) · [Mission study](docs/mission-study.md) · [Roadmap](docs/roadmap.md) · [All studies](docs/)
- **Open integration check** — [Brake coolant pump power and pressure loss](docs/hot-return.md#pump-headroom-with-the-electrical-inventory) · [Spare-loop return temperature](docs/hot-return.md#the-return-temperature-can-limit-the-final-ramp) · [Brake handover and fixed-target checks](docs/hot-return.md#brake-handover-checks-heat-power-and-arrival) · [Six-minute coolant transient](docs/hot-return.md#six-minute-coolant-and-panel-energy-screen)
- **Film** — [Watch the opening](references/Orion-opening.mp4) · [Mara aboard Orion](film/performance/README.md) · [Screenplay](plot/screenplay.md) · [Story and route](plot/README.md) · [Flybys and production notes](film/README.md)

Run `python3 tools/mission.py` from the repository root to reproduce the selected mission.

## Optical protection and autonomous scout drones

During departure and final approach, meteoroids can approach from angles that leave the hull exposed beyond the bow shield. Orion would use two complementary systems during these low-speed phases.

- **Autonomous scout drones** would fly ahead and to either side of Orion, track objects crossing its path and relay predicted close approaches to the ship.
- **Optical stations** at the bow and stern would combine those reports with onboard observations. Given enough warning, pulsed lasers could deflect a larger meteoroid by vaporizing a small patch of its surface.

Both systems are proposals. Detection range, laser power and the drones’ ability to maintain formation remain unverified. At 0.50c the mission model assumes no active interception of interstellar dust.
