# Magnetic protection around the habitat

**Recommendation for the next design trial:** retain the forward ion deflector allowance and the 20 cm D4 water shelter. Test three additional winding groups around the habitat. A barrel alone can steer incoming particles into the crew envelope. The combined layout reduces many primary crossings, but it does not establish a safe crew dose.

![Blender view of the forward and aft winding groups in cyan, with the barrel windings in orange and foreground tanks hidden](evidence/mission/magnetic-wrap.png)

[Blender fit](evidence/mission/magnetic-fit.json) · [Particle results](evidence/mission/magnetic-trace.json) · [Mass, field and power estimates](evidence/mission/magnetic-budget.json)

## Two different arrival patterns

Cold interstellar gas at rest along the flight path approaches the nose at ship speed. Its ionized component is the target of the [earlier forward coil study](r1-magnets-and-loads.md). The four channels there are a primary and three candidate backups. The selected ship carries a 16 t allowance for that system. Its integration and deflection performance remain unverified.

Galactic cosmic rays span a broad range of directions and momenta. The distribution changes in the moving spacecraft frame. The drive can also illuminate the ship from aft during departure or forward during braking. The new calculation uses direction groups to test weak spots. It does not impose an isotropic physical environment or apply a cosmic-ray spectrum. The 0.50c proton and helium tests at the sides and stern are deliberately matched controls.

## Geometry and field

Each group contains 12 rectangular closed loops, rotated in 30° increments about X starting at 15°. Each loop lies in a plane through the axis. The trial assumes fictional room-temperature superconductors at 5 MA-turn per loop and a 70 mm winding envelope radius. An ideal toroid would have an azimuthal field proportional to 1/r. The actual trajectory calculation sums finite straight segments so that gaps and stray fields affect the result.

| Group | Stations x, m | Radii, m | Blender result |
|---|---|---|---|
| Forward end | 14.3–17.7 | 1.55–8.60 | No detected surface contacts |
| Barrel | 18.0–37.6 | 7.30–8.60 | No detected surface contacts |
| Aft end | 41.45–44.95 | 2.10–4.50 | No detected surface contacts |
| Rejected wider aft end | 41.45–44.95 | 2.10–8.60 | Intersects all 12 forward tank guards |

The probe compares tube surfaces against the integrated mission mesh. The axial openings, end gaps and spaces between loops remain. Mounts, leads, off-nominal deflections, the optional sleeve and the camera retrofit still need a joint fit. The field of the earlier nose system is omitted to isolate the new windings.

## Paired trajectories

Counts are first entries into the conservative habitat cylinder at x = 18.21–40.79 m, radius 6.185 m. Each row has 1,024 matched initial rays. All controls keep the same physical loops in place. The barrel column energizes only the barrel. The last column reverses all three groups. These counts use 120 mm maximum steps.

| Positive protons at 0.50c | Off | Barrel | Three groups | Reversed |
|---|---:|---:|---:|---:|
| Straight from bow | 85 | 262 | 17 | 43 |
| Forward cone | 184 | 241 | 150 | 33 |
| Side band | 231 | 96 | 120 | 111 |
| Aft cone | 190 | 86 | 75 | 253 |
| Straight from stern | 93 | 96 | 46 | 227 |

- The barrel alone more than triples straight bow entries. Adding end groups reduces them to 17, including 12 new entries from rays that previously missed or hit hardware. With all three groups energized, direct stern winding hits rise from 6 to 66. Material interactions could create secondary radiation. [NASA's active shielding study](https://ntrs.nasa.gov/citations/20250005979) also identifies secondary production in exposed coils as a major design risk.
- For 0.50c helium nuclei, side entries fall from 231 to 214. At positive rigidity 10 GV, the side count changes from 231 to 236. Small differences in a single sample do not establish an effect. Performance at one energy cannot be extrapolated to all cosmic rays.
- At a 60 mm maximum step, six of the 5,120 three-group proton outcomes change. The five habitat counts in table order become 17, 151, 119, 76 and 46. This checks step sensitivity, without bounding sampling error or model bias.

The direction cosine along +X is uniform within each of [0.5, 1], [−0.5, 0.5] and [−1, −0.5], with independent azimuth. Axial beams are separate controls. For each direction use a stratified impact disk of radius 20 m normal to that direction and launch from a 32 m sphere centered at (29.5, 0, 0). Do not combine the five groups as a flux estimate.

The [C++ tracer](../tools/trace_habitat.cpp) rotates the momentum direction with a midpoint Boris step. The path step is limited by the nearest winding and a local 0.08 rad bend estimate. Stop on a winding, habitat entry or outward sphere crossing. Paths still inside after 120 m are unresolved. The model omits material transport through the nose, tanks, hull and water. Hits on windings end a trace. Neither absorption nor subsequent scattering is calculated. Neutrals get zero magnetic deflection. Photons and neutrons require separate transport and passive protection.

## Installation costs and unresolved risks

The three groups add 894 m of windings at an assumed installed 25 kg/m plus 5 t for electronics and energy disposal. Charge 2 kW of continuous control power and heat. Keep the existing forward magnet cold-stage allowance. Direct warm-panel sky view falls from about 99.9% to 91.1%. Launch mass rises to 3,655.4 t. The slot-loss flight still reaches rest and static three-fin braking retains 15.50 MW. The barrel-only budget prices only installed barrel hardware, whereas the trajectory comparison leaves unpowered end loops in place.

An ideal continuous toroid gives stored energy π L (Br)² ln(r₂/r₁)/μ₀ per group with Br = 12 T m. The sum is about 4.21 GJ, equivalent to 70 MW averaged over a 60 s discharge. This is a scale estimate. Neither the 5 t allowance nor the steady electrical margin demonstrates a safe dump, ramp or quench. Local winding fields and stresses can exceed continuous-toroid estimates. Sampled steady stray fields at the four cot points are about 0.74 mT. No exposure or equipment compatibility determination follows from point samples.

Before selection, check coil forces, loss of a sector, induced fields during switching, crew and implant compatibility, coupled fields with the nose system, and secondary transport. The [crew dose audit](crew-radiation.md) remains open.

## Reproduce

From the repository root with Blender 5.2, Python 3 and a C++17 compiler:

```sh
blender -b -t 4 --python-exit-code 1 -P tools/probe_magnetic_shield.py
python3 tools/magnetic_shield.py
python3 -m unittest discover -s tools
```
