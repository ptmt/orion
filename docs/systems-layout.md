# Orion: Layout A, the whole spacecraft

![Overview and plan: screen, coils, protected section, radiator wings, and aft propulsion bay](evidence/systems-layout/Orion-Systems-Layout.webp)

[Blender scene with two cameras](../models/systems-layout/Orion-Systems-Layout.blend). This is an envelope study for cruise, not an engine design or a demonstration of working shielding. Illustrative lighting shows the spacecraft's form, not the appearance of the sky at relativistic speed.

## What shaped the layout

- **An 8.2 m diameter physical screen at the nose.** The diameter carries over from R0. The screen must also handle neutral gas and dust, which the magnetic field does not directly deflect. The segments in the render suggest replaceable sections, not a calculated thickness or a repair process. Rare large grains and secondary particles require separate checks. See [Hoang et al. on gas and dust at relativistic speed](https://arxiv.org/abs/1608.05284).
- **Four cryostat envelopes behind the screen (A/B/C/D)** and space for a secondary barrier. These are placeholder volumes, not the R1 windings. Their field was not solved. In this concept, magnets do not directly divert neutrals, and the earlier ion crossings have not been eliminated.
- **A protected section** with radius 3 m at x = 22 m. This preserves the R0 reference plane; the surrounding shell is not a designed habitation module.
- **Two longitudinal radiator wings** span x = 28–50 m. The panels lie along the axis, minimizing area facing the flow while keeping broad radiating faces to either side. This configuration is for nose-first cruise. Deploying laterally would increase area but move the panels outside the screen's shadow.
- **Aft power and propulsion bays.** The render shows reserved space and a notional load path through the truss. Antimatter storage, energy conversion, thrust, propellant, and plume geometry are not selected. The nozzle is only an envelope. Turning tail-first for braking would leave the aft section and radiators outside the nose screen's protection. This layout therefore covers cruise and axial thrust in one direction, not the whole trip.

## Two first-order checks

**Geometric shadow.** Treating the screen as a 4.10 m radius disk at x ≈ 0, direct axial rays cannot see the radiators: their outer geometry fits within r ≤ 3.73 m. Radial margin is about 0.37 m. At the aft end (x ≈ 50 m), r + x·tan(α) ≤ 4.10 m gives a conservative half-angle of about **0.42°** for both wings. This is not a pointing tolerance or an environment model. Particles may arrive off-axis, traverse the material, or generate secondaries. A separate 0.5c transport test is needed with the same physical screen and the field OFF/ON.

**Heat.** Two wings of eleven 1.95 × 1.65 m sections, radiating on both faces, give 141.57 m² of nominal area excluding frames and gaps. With ε = 0.9 and an unobstructed view to cold space, P = εσAT⁴ gives **0.30 MW at 450 K** or **0.94 MW at 600 K**. These are idealized ceilings at the stated area and temperature, neglecting mutual irradiation, coolant limits, and external heating. The illustrative 600 K refers to the hot loop, not the habitat or cryostats. See [NASA on thermal balance and radiators](https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/).

If antimatter supplies energy, E = mc² applies to the combined annihilating mass of matter and antimatter. It does not specify thrust or losses. Size the radiators from the share of energy **actually deposited as heat aboard**, plus thermal loads from shielding and other services. Energy leaving as exhaust or escaping radiation does not directly heat the radiators. The render alone cannot validate the power, thrust, or heat-rejection compartments.

**Next checks:** set a target thrust and bracket onboard heat loads, then see whether the necessary radiator fits in the nose shadow. If not, compare a wider or forward-offset screen against greater lateral radiator exposure. Large impacts and braking remain separate problems.

## Reproduce the render

Blender 4.3 / Cycles and Pillow with DejaVu Sans. Dimensions are meters; both cameras use the same geometry.

```sh
blender -b -t 10 --python tools/build_systems_layout.py -- /tmp/orion-systems
python tools/assemble_systems_layout.py /tmp/orion-systems
```
