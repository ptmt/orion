# R1: open checks

For geometry and trajectory studies, attach a labeled Blender render where practical. Show comparisons from the same camera. A render does not replace numerical evidence.

- [ ] **Mission profile.** Compare 0.5c and 0.9c through acceleration, cruise, and braking. Constrain neutral gas along the selected line of sight; study dust and rare large grains separately. Neither route nor speed is selected.
- [ ] **22 m versus 100 m screen spacing.** Compare at identical pointing and mechanical alignment tolerances, including load on the aft screen, not just the forward area. R0's 22 m is the distance to the protected plane, not the gap between layers. Projected area sensitivity: 52/145 m² at ±2°, 38/55 m² at ±0.5°, 35/38 m² at ±0.1°.
- [ ] **A plus three backups.** R1.5 did not improve both criteria. Pause current sweeps in the old geometry; first compare a field-OFF material control with representative first contacts for heating and secondaries. A sectional interceptor has not been selected. Do not lock down either layout: both showed magnetic focusing into the protected zone. Analyze switching dynamics, mutual induction, quenches, and common-mode failures; static A → B snapshots are insufficient.
- [ ] **Heat and turn-around.** Separate incident energy, local heat deposition, and secondary radiation. Check the screen shadow and radiator view during cruise and the start of braking.
- [ ] **Passive optics.** Test sensitivity to rare large targets and background from warm parts of the spacecraft. Do not rely on optics for continuous protection.

## Current packaging studies

- [Coil shape, cryogenic power, and the 1 g load case](r1-magnets-and-loads.md). R0 cryostats protrude beyond the screen; no verified load path. Magnetic design remains open. Unfinished traces are reported separately for the 0.5c proton subset; the next physical test compares transport with field ON/OFF using identical material geometry.
- [Cryocooler radiator dry fit](cryo-fin-study.md): rotating the panels cleared the D service blocks, but flanges block part of the view.

## Completed studies

- **R1.1:** [Static tracing on R0 geometry](r1-magnetic-trace.md): four pairs tested separately; thermal and failure cases remain open.
- **R1.2:** [Backup-spacing comparison on a tilted grid and first static A → B snapshots](r1-layout-comparison.md).
- **R1.3:** [Local grid and 24 ideal peripheral rings](r1-peripheral-interception.md). The rings change neither the field model nor the underlying traces; this is a first-contact and packaging check.
- **R1.4:** [Two polarity variants on local and wide grids](r1-field-variants.md). Reversal relocates crossings; opposing energization redistributes equipment hits.
- **R1.5:** [Four intermediate currents and a field-OFF control](r1-current-sweep.md). No profile reduced both counts on both grids.
- **R1.6:** [Paired first-contact export and first graphite benchmark run](r1-material-transport.md). Next, refine the experimental beam and angular response, assign spacecraft materials, and connect transport to the paired contacts.
