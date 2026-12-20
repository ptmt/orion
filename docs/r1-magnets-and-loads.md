# Orion: coil geometry, steady power, and the axial 1 g load case

![R0 coil views, radiator shadow comparison, and axial load path](evidence/magnets-and-loads/Orion-Coils-and-Load-Review.webp)

[Blender scene](../models/magnets-and-loads/Orion-Coils-and-Load-Review.blend). The top render panels show the **actual R0 mesh geometry**, not the circular envelopes from Layout A. The bottom row compares radiator shadowing only in whole-spacecraft layouts; the R0 coils are not installed in those layouts.

## What is in the nose

The [habitat coil trial](habitat-magnets.md) considers charged particles arriving outside the forward beam.

Each channel has two closed, planar racetrack coils, one above and one below the axis. They lie in XY planes; the useful transverse field in the passage was checked along Z. An incoming particle moving along X is not deflected by a strictly axial B field, so the ring from the first layout is not a field model. A is the primary channel; B/C/D are candidate backups. Terminals, flanges, cryogenic and power feeds, and mounts are schematic. Visible lines do not count turns.

**Blender mesh measurement:** each R0 pair's flanges span 9.43 m in Y and reach **r = 6.36 m** from the longitudinal axis. Both screen radii (4.10 and 4.605 m) are much smaller. Direct axial shadow alone would require a disk about 12.73 m in diameter before allowances. That is not a recommendation to enlarge the screen; the coil package and field map need a separate comparison. Simply squeezing the envelope changes the field, impacts, and loads. [Measurements of the source meshes](evidence/magnets-and-loads/review-mesh.json).

## Steady-state electrical demand

No rating is established. The R1 values of 30 and 100 MA-turns are trajectory parameters, not electrical power or selected currents. Sizing requires winding material and operating temperature, current, critical margin, joint and lead losses, heat leaks through the mounts, radiative heating of the cold mass, and backup readiness policy. An ideal superconducting winding at steady DC has no conductor I²R loss. That **does not mean zero system power**.

**Illustrative only**, not an equipment requirement: A contributes 20 W at 20 K; each cold spare B/C/D contributes 10 W. The total 50 W of cooling at 80 W electrical per watt of cooling gives **4 kW of electrical demand** and about 4.05 kW at the cooler's warm end. The assumed 20/10 W inputs are sensitivity cases, not Orion measurements. A [published NASA/Creare 20 K test stand](https://www.sciencedirect.com/science/article/pii/S0011227525001444) reported 80 W/W as a minimum under its conditions. Scaling to 50 W, other stages, and part-load behavior are untested. Radiation intercepts, pumps, controls, and power electronics are separate loads. Do not assign this 4 kW to the 600 K panels by default: the warm stage of that test was about 285 K; using another temperature level requires a separate loop or a heat pump.

Field ramps and emergency discharge have a **separate** budget. For one linear winding, stored energy is E = LI²/2; coupled coils need an inductance matrix. This energy is not cruise power. A cold backup need not be powered, but startup delay, common power and cooling failures, mutual induction during transfer, and quench shutdown all need separate verification.

## 1 g: load path and what the model cannot tell us

Use **1 g of axial proper acceleration** as a limit case for the layout, not a demonstrated capability or an adopted flight mode. In the instantaneous rest frame, F = M·a: **9.81 kN per tonne** of current mass, or 0.981 MN for an illustrative 100 t. Axial force at a cut depends on the mass toward the nose from that cut, away from the engine frame; each component does not carry the full spacecraft mass.

Proposed primary path: engine frame → continuous truss → protected-section structural frames → nose supports. Cryostats, tanks, and radiators would load the truss through their own mounts. The cabin shell and cold pipes do not replace the truss. R0 mounting is notional. Next, specify masses and centers, full and empty tanks, both signs of axial load, global and local buckling, joints, dynamic loads, and combined mechanical, magnetic, and thermal loads. The 1 g figure excludes safety factors. See [NASA-STD-5001 for limit loads and testing](https://standards.nasa.gov/standard/nasa/nasa-std-5001); no compliance is claimed. Reversing the sign of a load case does not solve braking thrust or protection.

## What a wider screen changes

At 1° straight-ray tilt, projecting the **radiator assembly** vertices back to an ideal disk at x = 0 requires radius up to 4.593 m in the worst azimuth. A 4.10 m radius fails; 4.605 m passes. Projected disk area rises by 26%. Ideal heat radiation is unchanged: **0.94 MW at 600 K** for 141.57 m² at ε = 0.9 with unobstructed view. Under the same assumptions 1 MW or 5 MW requires about 151 m² or 756 m². This is a geometric sensitivity, not a selected angle, intercepted-particle fraction, or radiation shielding estimate. Only the nose changes in the lower render. The separate R0 flanges remain outside even the 9.21 m screen.

## Magnetic design remains open

A subset of the [paired R1.6 traces](r1-material-transport.md) includes 1,000 pairs for H⁺ at 0.5c (about 145.15 MeV) per layout, across channels A/B/C/D and both strengths. All field-OFF traces resolved. With the field ON, **183 spaced and 198 compact traces remain unresolved**. No direct protected-section crossings were recorded in this particular subset. An unresolved trajectory does not count as successful deflection. This is a subset of the earlier grid, not a new run, an estimate of natural flux, or a redundancy test. [Transition table](evidence/magnets-and-loads/magnet-proton-subset.json).

Two checks remain. **Geometry:** install racetrack modules and supports with explicit cryostat envelopes, replay identical traces, resolve outstanding trajectories, then compare individual channels. **Transport:** use the same material screen with the field OFF/ON; tally where energy is deposited and what crosses the protected section, separating primaries and secondaries. For secondary neutrons, the independent [Iwamoto 140 MeV forward graphite benchmark](https://doi.org/10.1016/j.nima.2008.05.013) is useful: first reproduce its beam, target, and acceptance at 140 MeV, then test the separate 145.15 MeV case. This benchmark does not validate dose, heat rejection, or dust. A single improved impact count is not enough.

## Reproduce

```sh
blender -b -t 10 --python-exit-code 1 --python tools/render_magnet_review.py -- \
  models/shield-r0/Orion-Shield-R0.blend \
  models/systems-layout/Orion-Systems-Layout.blend /tmp/orion-review
python tools/assemble_magnet_review.py /tmp/orion-review
# Inputs are the complete exports from the R1.6 reproduction instructions:
python tools/summarize_magnet_review.py runs-r16/spaced.jsonl runs-r16/compact.jsonl
```
