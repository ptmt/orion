# Orion

Orion is a sublight spacecraft study and a concept for a short film. The baseline uses **0.10 g** during powered legs and **0.50c** as a cruise reference. The models test design hypotheses; neither propulsion nor shielding is proven.

**Short film:** [screenplay and production notes](plot/README.md).

## Start here: current ship

[![Orion with experimental habitat windings, a 19.5 m bow screen, split tanks and eight radiator fins](docs/evidence/current/Orion.webp)](docs/evidence/current/Orion.png)

[Full render · 5120 × 2160](docs/evidence/current/Orion.png) · [Editable Blender scene](models/current/Orion.blend) · [A2 drawing at 1:250](docs/evidence/current/Orion-A2.pdf) · [Baseline profile](docs/evidence/current/profile.png) · [Structure](docs/evidence/current/structure.png) · [Deck section](docs/evidence/current/decks.png)

**Experimental configuration.** The main view combines [36 magnetic loops](docs/evidence/current/windings.png) with [82 service camera positions](docs/evidence/current/service.png). Orange windings run along the habitat and cyan windings sit at either end. Small spheres mark the space reserved for camera heads. Hide both Trial collections in Blender to inspect the baseline. The [magnet study](docs/habitat-magnets.md) and [service study](docs/mission-study.md#camera-and-rail-retrofit) evaluate these systems separately.

**Camera coverage with windings.** The closest camera envelope clears a winding by 0.356 m, but the windings block 8 of 32 previously clear habitat sightlines. Some targets retain only one view on a branch, below the two-view requirement. The render preserves the studied camera positions.

The ship measures 115 m nominally, with the axial structure ending at 114.75 m. The six furnished decks include both closed D4 water plugs. The drive, source bays and structural core show allocated volumes. Finishes and seams are illustrative. The forward deflector remains a mass allowance. The four science cameras, mounts, bypass rail, robots and optional water sleeve are omitted.

Rebuild the [main view](tools/render_current.py) with Blender 5.2 using `blender -b --python-exit-code 1 -P tools/render_current.py -- --hero-only`. Omit `-- --hero-only` to render all six views. Run `python3 tools/current_sheet.py` with ReportLab installed to typeset the two orthographic views.

### Selected mission design

[Results, dashboard and reproduction commands](docs/mission-study.md) · [Roadmap and open checks](docs/roadmap.md) · [Blender cutaway](docs/evidence/mission/cutaway-19.5.png)

**[Fictional direct converter](mission_design.json) · Ø19.5 × 115 m · 0.50c cruise.** The selected model assumes 0.85c exhaust, 90% jet efficiency and 0.12 ppm onboard deposition. It stops after a simulated shared-slot loss. [Crew dose](docs/crew-radiation.md) and installed hardware remain unverified. The [20 cm D4 water shelter](docs/water-study.md) stays aboard throughout the flight. The [habitat magnet trial](docs/habitat-magnets.md) compares charged particles arriving from the bow, sides and stern. See the [cosmic-ray trials](docs/cosmic-rays.md) and [technologies to be invented](docs/roadmap.md#technologies-to-be-invented).

Run `python3 tools/mission.py` for the selected design or `python3 tools/mission.py --compare` for all six hull and drive combinations. Run `python3 tools/mission.py --serve 8931` and open [the comparison dashboard](http://127.0.0.1:8931/).

### Reference ship model

[Engineering TODOs](docs/roadmap.md#ship-model) · [Edit the inputs](ship_model.json) · [Read the equations](docs/ship-model.md) · [Inspect the solver](tools/ship_model.py)

The model calculates how engine and storage mass affect thrust, working fluid, antimatter inventory and heat rejection. **Magnets are reserved for radiation protection.** Orion stores antimatter in fictional nonmagnetic cartridges with a separate mass, power and cooling budget.

Run from the repository root with Python 3. The solver uses saved Blender measurements.

```sh
python3 tools/ship_model.py          # Straight-braking reference control
python3 tools/ship_model.py --sweep  # Compare all ten measured layouts
```

With one trapped cell, the Ø19 × 115 m trial has **10.2 t** of additional fixed mass available before its tanks run out of room. The Ø19.5 × 115 m trial has **23.9 t** before it reaches the ideal frame limit. Both figures are optimistic because the default model leaves 17 inputs unknown (`null`).

**Reverse-brake check:** a full aft disk that also shadows the forward disk at 1° consumes more than either allowance. The [mass-only screen](docs/r5-reverse-screen-budget.md) leaves Ø19 and Ø19.5 short by 20.1 t and 7.1 t respectively, before adding drive or source hardware.

**[Braking without a flip](docs/fore-drive.md)** compares smaller fore engines behind the nose shield. The 20° trial starts braking at 0.05 g and throttles back at 0.10 g. Adding [fore supports and two distribution rings](docs/fore-pickups.md) leaves 15.85 t on Ø19.5 at 0.50c with one trapped cell. Ø19 falls 0.58 t short under the same trial charges.

### Six-deck interior

**[Watch the room tour](references/Orion-Habitat-Tour.mp4)** · [Chapter times and animated Blender camera](film/README.md#habitat-ascent). Climb from the D6 camera bench to the D1 focus room. The [virtual windows and camera study](docs/cameras.md) outlines exterior coverage and robotic maintenance.

[Three rooms in detail](docs/deck-briefs.md) · [NASA photos and design briefs](docs/deck-briefs.md#d2--a-room-to-come-back-to) · [Five rendered views](docs/deck-briefs.md#blender-review) · [Editable D2–D4 scene](models/deck-briefs/Orion-D2-D4.blend)

[H2 deck plans, rooms and shielding study](docs/habitat-h2.md) · [Editable 20 cm shelter variant](models/habitat-h2/Orion-H2-20cm.blend) · [Galley](docs/evidence/habitat-h2/mess.png) · [Private cabin](docs/evidence/habitat-h2/cabin.png)

Four crew live on transverse decks in the Ø12 × 22 m habitat. The 0.45c comparison tests a retained water shelter and working fluid around the barrel. Radiation dose and operation with gravity reversed remain open.

### Structure and exterior

[Static service access and tow study](docs/robot-tow.md): trial near-axis locks, a protected exterior route and off-ring recovery parking. These are geometry studies, not additions to the current hero Blender scene.

**Structural study.** The [frame and backlog review](docs/r5-frame-audit.md) compares 60 frame and hull combinations. Charging a trial braced frame and reverse disk leaves the Ø17 × 115 m layout 232 m³ short for one trapped cell. A separate Ø19 × 115 m trial recovers 44.6 m³ under ideal assumptions. Neither clears a shared-slot failure or establishes structural integrity.

**Inputs for the next layout:** [mission and habitat design basis](docs/mission-habitat-basis.md). Hold four crew, 0.10 g, 0.50c and the Ø12 m × 22 m habitat envelope; solve the shield, hull and frame around them. The earlier film exterior below uses the enlarged habitat; the older 100 m study remains a compact-habitat control.

**Film exterior and reference mesh: Ø17 m shield × 115 m hull, with 24 axial working-fluid cells.** [Open the render, fit and fault checks](docs/r5-split-layout.md). Before the new frame and aft disk charges, the guarded single-half loss passes the provisional volume screen; a whole-slot loss still fails. The aft disk is a geometric control, not a validated brake.

![Earlier 115 m split-bay model: nose screen, four-person habitat, working-fluid tanks, radiators and an optional aft disk](docs/evidence/split-layout/Orion-split-115.webp)

| If you want to… | Open this |
|---|---|
| Open the Ø17 m film exterior | [115 m split-bay .blend](models/split-layout/Orion-split-115.blend) |
| Re-run both hull comparisons | [Blender probe](tools/check_split_layout.py) · [results and command](docs/r5-split-layout.md) |
| See the previous compact-habitat comparison | [90/100 m separated-bay study](docs/r5-separated-bays.md) |
| Open the older detailed editable source | [Integration R1 .blend](models/integration-r1/Orion-Integration-R1.blend) |
| Open the detailed room study | [D2–D4 interior](models/deck-briefs/Orion-D2-D4.blend) · [Blender review](docs/deck-briefs.md#blender-review) |
| Open the six-deck control | [H2 six-deck .blend](models/habitat-h2/Orion-H2-20cm.blend) · [H2 plans](docs/evidence/habitat-h2/plans.png) |
| Read or edit the screenplay | [`plot/`](plot/README.md) |

Keep the **current design basis**, **latest measured prototype** and **editable source** separate whenever they diverge.

## Optical protection and autonomous scout drones

During departure and final approach, meteoroids can approach from angles that leave the hull exposed beyond the bow shield. Orion would use two complementary systems during these low-speed phases.

- **Autonomous scout drones** would fly ahead and to either side of Orion, track objects crossing its path and relay predicted close approaches to the ship.
- **Optical stations** at the bow and stern would combine those reports with onboard observations. Given enough warning, pulsed lasers could deflect a larger meteoroid by vaporizing a small patch of its surface.

Both systems are proposals. Detection range, laser power and the drones’ ability to maintain formation remain unverified. At 0.50c the mission model assumes no active interception of interstellar dust.

## Previous R5 reference: Ø10 m × 56 m

![Blender view of the R5 working candidate: a 10 m circular nose screen, four stepped store pods, independent cold and cabin panels, and eight hot blades](docs/evidence/r5-layout/Orion-R5.webp)

[Dimensions, heat budgets and reproducible fit tests](docs/r5-layout.md). R5 retains the 56 m axial reference. Moving the fore brake envelopes outboard and using 730 m² of hot blades leaves +2.72 MW in the one-bank brake test; the combined bank-and-adjacent-blade fault still needs reduced thrust. The 123 m³ storage envelope supports a four-person fit trial, not validated capacity. The editable R1 source remains unchanged.

## Film previs

[Flyby 02 · current opening reference](film/README.md#flyby-02) is the ten-second review clip with the 70.3 m film hull and Ø16 m shield. The [screenplay cut](plot/README.md#orbit-exterior-to-first-cabin-shot) still uses its frame 232.

[Flyby 03 · tracking pass](film/README.md#flyby-03) and [Flyby 04 · locked-camera pass](film/README.md#flyby-04) are candidates using the [115 m split hull and Ø17 m shield](docs/r5-split-layout.md). Their render commands are in the film guide; they do not replace the current opening reference.

[Habitat H1 · two-deck Blender cutaway and galley still](docs/habitat-h1-previs.md). During departure, decks stack along the axis and aft is down. The standalone H1 set checks the camera and furniture against the [deck basis](docs/habitat-h1-basis.md); it is not integrated into either exterior.

[Long-duration habitat · Blender stills](docs/film.md). Separate hangar views show the 12 m × 22 m crew module and the 16 m shield before assembly in orbit. The shield and aft structure shown here predate the split-bay layout.

## Research tree

- **Mission and visuals**
  - **Baseline:** [0.10 g / 0.50c flight and starfield aberration](docs/cruise-and-aberration.md). The reference 4.37 light-year mission takes 13.02 years onboard.
  - **Comparisons:** [flight equations and alternate profiles](docs/flight-acceleration.md) · [whole-ship priorities](docs/design-gates.md).
- **Propulsion and heat**
  - **R5 drive trade:** [first arrival and onboard braking](docs/r5-propulsion-trade.md#first-arrival-requirement). Compare nose-forward and shielded flip; no proven drive.
  - **Propellant bounds:** [working volume, antimatter mass and conversion sensitivity](docs/r5-propellant-budget.md). Liquid hydrogen does not fit the R5 envelope.
  - **Reserve tank layout:** [R5 inter-fin trial](docs/r5-reserve-pods.md) clears hull surfaces but fails the radiator and fault screens.
  - **Hull sizing:** [shield, length, tank and thermal sweep](docs/r5-hull-sweep.md); Ø16 × 100 m is a geometry candidate, not a flight configuration.
  - **Separated-bay prototype:** [90/100 m Blender screen and render](docs/r5-separated-bays.md); tank and direct-sky checks pass conditionally, old brake path does not.
  - **Design objective:** [first-arrival gates and remaining speculative steps](docs/r5-design-gates.md).
  - **Current R5 drive:** [fictional cartridge boundary, thrust, jet power and heat limits](docs/r5-drive-gates.md). Storage and drive conversion are separate open problems. The [radiation and deposition check](docs/r5-drive-radiation.md) rejects the compact isotropic source control.
  - **Tested as bounds:** [baseline load inputs](docs/capped-baseline-loads.md) · [radiator mass feedback](docs/radiator-mass-closure.md) · [fin temperature and heat-delivery paths](docs/radiator-heat-path.md).
  - **Open:** a drive that meets the heat allowance at the required thrust; fitted hot and cold loops, plume and fault handling. [Brake geometry and load path](docs/fore-brake-frame.md) are a separate preliminary check.
- **Protection**
  - **Compared:** [coil packaging and refrigeration](docs/r1-magnets-and-loads.md).
  - **Simulated input:** [flight dust ledger and Blender shots](docs/dust-flight.md). The [material-transport branch](docs/r1-material-transport.md) still needs a validated 140 MeV forward benchmark and a separate 145.15 MeV cruise evaluation. No crew dose or survival claim.
- **Habitat, loads and stores**
  - **Reserved:** [mass and stowage ledger](docs/mass-and-stowage.md) · [orientation under different braking modes](docs/design-gates.md#cabin-orientation-follows-the-braking-choice).
  - **Open:** protected cargo volume, actual pressure-shell and structural mass, life support and prolonged coast operation.

### Archived in git

Superseded studies were removed from the working tree on 2026-12-20; recover any of them with `git show 7a247f2:<path>`. They covered Layout A and R0 (`systems-layout`, `integrated-layout-r0`, `shield-r0`, `full-hull-integration`, `exterior-design`), Integration R1 (`integration-r1`, `r1-*` heat, cargo, cold-view and radiator-bank checks), the R1.1–R1.5 magnetic traces, cryo fins, the compact D dry-fit, hot-wing shadow, the cabin bridge, aft transfer, the nose brake fit, H0, dust patches, the dust shot study and the departure animatic.

Update [Start here](#start-here-current-ship) and the research status here when a new layout lands. Use English for documentation, captions and render labels. Keep visual hypotheses separate from verified geometry and numerical results.
