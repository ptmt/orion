# Orion · Fore shield module · R0

**Status:** requirements and a layout to test, not a detailed design or proof that the ship can fly at 0.9c. The previous orbital craft is not the baseline geometry. In this pass, the protection concept comes first; it should set the dimensions of the rest of the ship.

## 1. Design inputs

- Evaluate 0.2c, 0.5c and 0.9c relative to a nominally stationary interstellar medium. Treat acceleration, cruise, braking and failures separately. The 0.9c upper case is for analysis, not an approved speed. Specify the route, gas and dust distributions, neutral fraction, time at each condition, and acceptable dose, temperature and probability of loss.
- In the scene, +X points **aft**. Incoming particles travel from nose to stern. The nominal protected cross-section has a 3 m radius at x = 22 m. Flow can be tilted up to 2° from the axis, with 0.30 m of additional clearance. These are layout inputs, not qualified vehicle tolerances. Windows, tanks and radiators must not protrude outside the envelope in cruise unless their protection is justified separately.
- The shield radius in the x = 0 plane is 3 + 22 × tan(2°) + 0.30 = **4.07 m**; the model uses 4.10 m. This is a geometric back-projection, not a calculation of strength, thickness or effectiveness. The front has a shallow rounded profile, replaceable sectors and a broad aft rim. Compare it to a flat disk for mass, heating, secondaries and loads; do not assume the rounded profile helps at 0.9c. Stagger layer joints so no seam provides a straight-through path.

## 2. Threats and checks

| Threat | Baseline requirement | How to test |
|---|---|---|
| Light ions and electrons | Impart transverse momentum **before the first hazardous contact**. Clear the hull, nearby equipment and other coils for both charge signs. | A 3D field map and relativistic trajectory tracing across the whole aperture, including edges, off-axis flow and failures. Consider radiation from deflected electrons and secondary particles separately. |
| Neutral gas | Do not count neutrals as magnetically shielded. Estimate absorption, cascades, heat and dose under the residual flux. Treat pre-ionization as a separate hypothesis. | Particle transport covering neutrals, photons and neutrons; estimate the efficacy, energy and heat of an ionizer if one is needed. |
| Fine dust | Consider a sacrificial fore layer, stand-off gap, second layer and rear catcher. Instrument erosion and sector damage, and provide a heat path aft. | Use the dust mass spectrum and cumulative fluence along the route. Model local impact, plasma and cascades separately. Determine the largest permissible grain and remaining thickness at destination from analysis, not from the mock-up. |
| Large neutral debris | Do not promise that the shield stops a rock. Limit risk with route and speed. Assess detection probability, false alarms, misses, response time and ability to steer away. | Integrate density along the route against cross-section and the size distribution. Define a safer mode if risk exceeds the budget. At 0.9c there are just 3.7 s left once a target is confirmed 1 million km away at constant closing speed; this is not a radar range claim. |

For scale, γ = 1/√(1−β²) and Eₖ = (γ−1)mc². At 0.9c, a proton has about **1.21 GeV**, a **1 ng** particle **116 kJ**, and a **1 mg** grain **116 GJ**. These are spacecraft-frame kinetic energies, not measured shield heating or deposited fractions. Do not extrapolate 0.2c studies linearly to 0.9c. Orbital shields inspired the use of spaced layers, but Whipple ballistic limits at km/s speeds do not apply here.

## 3. R0 magnetic architecture

**A is primary; B, C and D are independent reserves.** Four full-aperture coil pairs are spaced along X. Each pair uses opposed physical positions and windings intended to produce a transverse field of one operating polarity. In Blender, each pair has two closed racetrack winding packs, not a decorative torus. The upper and lower planar windings lie in XY, so the field component of interest through the gap is along Z. A transverse field can deflect an axial charged flow; an axial field alone cannot deflect it head-on. The modeled windings sit behind the physical nose, outside the inner aperture, so coverage **ahead of the nose** must be tested. Move or reject a layout that cannot divert the flow before the nose or that redirects it into its own coils.

At 0.9c, proton rigidity Bρ is about **6.46 T·m**. For an illustrative 20° bend, ∫B⊥dl is about **2.25 T·m** in a simple prescribed-path estimate. This gives scale only: it is **not** a coil rating, a required bend angle, or evidence of coverage. The criterion is where particles go as a function of starting position, energy and sign. Compare field geometry, mass, discharge loads, secondary dose and heat, not just peak tesla.

Require independent power, cooling, field monitoring, segmentation and local energy extraction during a quench for each channel. Route power and cryogenic lines separately. The screen and primary frame remain common failure points. Do not assume instant standby activation; verify ramp-up and its thermal budget. Appearance alone is not evidence that any one of the four channels can handle 0.9c. Test A, A+B+C+D, B/C/D individually, every pair and triple of remaining channels, and total field loss. Assign each configuration a **verified** speed range; on loss of protection, inhibit further acceleration and use only a previously verified deceleration profile, not an assumed instant stop. If switchover is too slow, compare hot standby with continuous load-sharing.

## 4. First field geometry check

The calculation takes Blender winding coordinates and sums the Biot–Savart field of thin current loops in vacuum, normalized to 1 A·turn **per winding** in each pair. The signed Bz is integrated along a straight +X probe from x = −80 m to the forward tip at x ≈ −4.62 m in 0.02 m steps. It is not a particle trajectory calculation. The sign follows the current direction; compare absolute magnitudes.

| Channel | Bz at the nose, nT/(A·turn) | Integral to the nose, nT·m/(A·turn) | Magnitude relative to A |
|---|---:|---:|---:|
| A | −1.50 | −13.02 | 100% |
| B | −1.09 | −8.52 | 65% |
| C | −0.65 | −5.66 | 43% |
| D | −0.40 | −3.94 | 30% |

**Result:** identical coils placed progressively farther aft **are not equivalent reserves**. At the same ampere-turns, D supplies about 30% of A's integral to the nose. A's axial probe also changes sign between the nose and x = 0, so a peak-field estimate cannot establish protection. Some coil packaging extends beyond the shield radius, leaving its own exposure and damage risk open. This layout is not selected. R1 should compare independent channels grouped more closely or overlapping near the nose, rather than compensating by simply raising current. That requires 3D runs across the aperture and checks on loads. This normalized calculation establishes neither operating current nor mass nor quench energy extraction.

## 5. Next iteration gates

1. **Geometry.** Cover the protected volume across the full design cone, including alignment and transitions. Braking must not turn an unprotected stern into the flow. The braking concept remains open.
2. **Field.** Map A/B/C/D individually and together, including loss of any one, two or three channels; cover entry aperture and hit locations. Check whether the common supports and hull change the outcome. This iteration has just an axial probe, not trajectories or 3D coverage.
3. **Dose and heat.** Agree on dose limits, local peaks, heat flux and radiator area. Isolate the hot shield loop from cryogenics. Keep cruise radiators inside the protected projection unless survivability is established separately; orbital deployment is not cruise deployment.
4. **Physical shield and route.** Set an acceptable probability of penetration. Determine the largest tolerable impact, shield mass and residual thickness after erosion. If the budgets fail, first reduce speed or narrow the protected cross-section instead of arbitrarily thickening the model.

The A–D collections and passive stages can be revealed independently in Blender. No field lines are drawn: there is no solved field map yet. Colors identify subsystems, not glow.

## Sources and limits

- [Hoang et al., interaction of a relativistic craft with gas and dust, at about 0.2c](https://arxiv.org/abs/1608.05284)
- [Lubin et al., radiation environment and interactions in shield materials](https://arxiv.org/abs/2201.02721)
- [NASA NIAC, research on magnetic cosmic-ray shielding; different geometry and problem](https://ntrs.nasa.gov/citations/20250005979)
- [NASA JSC, hypervelocity impacts and orbital ballistic limits](https://hvit.jsc.nasa.gov/hypervelocity-testing/impact-physics.html)
- [NASA-STD-8719.29, fault tolerance and common causes of failure](https://standards.nasa.gov/sites/default/files/standards/NASA/Baseline/0/NASA-STD-871929-Baseline_3.pdf)
