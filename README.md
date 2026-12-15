# Orion

Orion is a sublight spacecraft study and a concept for a short film. The baseline uses **0.10 g** during powered legs and **0.50c** as a cruise reference. The models test design hypotheses; neither propulsion nor shielding is proven.

## Latest prototype: Integrated Layout R0

**Current sizing check:** the pictured **345 m²** blockout intersects the film hull. The **275 m²** trial passed the +20 mm plate envelope check and gives **24.0 MW** of modeled direct radiation at 1200 K. The magnetic hardware is not fitted.

![Blender review of Orion's Ø8.2 m nose screen, cabin, drive placeholders, and four heat-rejection panels](models/integrated-r0/Orion-Balance-R0.png)

Four long radiator panels sit in the ideal shadow of the Ø8.2 m nose screen. The prototype keeps the nose forward during braking and reserves separate forward braking hardware. It compares a larger nose screen and a flip with an aft screen rather than treating either as selected. [Design and calculations](docs/integrated-layout-r0.md) · [Editable Blender scene](models/integrated-r0/Orion-Balance-R0.blend) · [Previous film exterior](docs/exterior-design.md).

**Latest check:** [full-hull fit](docs/full-hull-integration.md) narrows the radiator area and identifies the protruding coil ends. The blockout above is kept as the starting sketch, not the checked fit.

## Film previs

[Departure, a 20-second animatic](docs/departure-animatic.md): low Earth orbit, direct forward and port views, and an external optical feed approaching 0.50c. The film preview uses an older exterior and does not replace the engineering prototype above.

## Research tree

- **Mission and visuals**
  - **Baseline:** [0.10 g / 0.50c flight and starfield aberration](docs/cruise-and-aberration.md). The reference 4.37 light-year mission takes 13.02 years onboard. The fixed-window Blender shot is specified, not yet rendered.
  - **Comparisons:** [flight equations and alternate profiles](docs/flight-acceleration.md) · [whole-ship priorities](docs/design-gates.md).
- **Propulsion and heat**
  - **Tested as bounds:** [baseline load inputs](docs/capped-baseline-loads.md) · [radiator mass feedback](docs/radiator-mass-closure.md) · [panel shadow and sky view](docs/hot-wing-shadow.md).
  - **Open:** a drive that meets the heat allowance at the required thrust, forward brake plume and fault handling, hot-loop hardware. [Brake geometry and load path](docs/fore-brake-frame.md) are a separate preliminary check.
- **Protection**
  - **Compared:** [nose screen requirements](docs/shield-r0.md) · [magnet variants](docs/r1-field-variants.md) · [coil packaging and refrigeration](docs/r1-magnets-and-loads.md) · [D coil dry-fit: bare windings only](docs/compact-d-dry-fit.md) · [cryo fin area](docs/cryo-fin-area.md).
  - **Simulated input:** [flight dust ledger and Blender shots](docs/dust-flight.md) · [density patches](docs/dust-patch-exposure.md). The [material-transport branch](docs/r1-material-transport.md) still needs a validated 140 MeV forward benchmark and a separate 145.15 MeV cruise evaluation. No crew dose or survival claim.
- **Habitat, loads and stores**
  - **Reserved:** [cabin envelope and load bridge](docs/cabin-bridge-cutaway.md) · [mass and stowage ledger](docs/mass-and-stowage.md) · [orientation under different braking modes](docs/design-gates.md#cabin-orientation-follows-the-braking-choice).
  - **Open:** protected cargo volume, actual pressure-shell and structural mass, life support and prolonged coast operation.
- **Archive and backlog:** [Layout A systems](docs/systems-layout.md) · [production backlog](docs/exterior-design.md#production-backlog) · [R1 roadmap](docs/roadmap.md) · [orbital render reference](references/Orion-Orbit-LEO.png).

Update the latest prototype and research status here when a new layout lands. Use English for documentation, captions and render labels. Keep visual hypotheses separate from verified geometry and numerical results.

## Reproduce

See [Integrated Layout R0](docs/integrated-layout-r0.md#reproduce) for the current study. For the original R0 on-axis field check with Blender 4.3:

```sh
blender -b models/shield-r0/Orion-Shield-R0.blend -P tools/probe.py -- /tmp/orion-field-probe.json
```

The [on-axis integral](tools/field-probe.json) is not aperture coverage. To regenerate the original R0 camera plates and comparison board (Pillow with DejaVu Sans):

```sh
blender -b -t 10 --python-exit-code 1 -P tools/build_r0.py
python tools/assemble_r0.py renders
```
