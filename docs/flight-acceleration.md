# Orion flight profiles: 0.50–1.00 g

Compare one-way, straight-line flights over 4.37 light-years. Start and finish at rest in the same inertial reference frame (used here as the departure frame). The ship accelerates and brakes at the same constant **proper acceleration**, the reading of an onboard accelerometer. It coasts only upon reaching the **0.90c speed cap**; if it cannot reach the cap with enough room to stop, it switches directly from acceleration to braking at the midpoint. The transitions are idealized and take no time.

| Proper acceleration | Peak speed | Distance at cruise | Departure-frame time | Onboard time | Axial inertial load per tonne |
|---:|---:|---:|---:|---:|---:|
| 0.50 g | 0.88268c | none | 7.278 yr | 5.377 yr | 4.903 kN/t |
| 0.57376 g (0.90c threshold) | 0.90000c | none | 6.972 yr | 4.971 yr | 5.627 kN/t |
| 0.60 g | 0.90000c | 0.191 ly | 6.879 yr | 4.846 yr | 5.884 kN/t |
| 1.00 g | 0.90000c | 1.863 ly | 6.070 yr | 3.754 yr | 9.807 kN/t |

At 0.50 g there are two equal 2.185 ly legs, each lasting 3.639 yr in the departure frame and 2.689 yr onboard. The 1.00 g case reaches the cap after 1.254 ly and spends 2.070 departure-frame years (0.902 onboard years) coasting before braking. Relative to 1.00 g, 0.50 g halves ideal axial inertial loads at equal instantaneous mass and adds **1.208 yr** in the departure frame and **1.623 yr** onboard. At 0.50 g, reaching 0.90c and stopping would instead require about 5.015 ly even with no coast.

## Calculation

For proper acceleration a, cap β = 0.90 and total distance D, set

- γ_cap = 1/√(1−β²), γ_peak = min(γ_cap, 1 + aD/(2c²)), and η = acosh(γ_peak).
- A single powered leg has distance d = (c²/a)(γ_peak−1), time t = (c/a)sinh η in the departure frame, and onboard time τ = (c/a)η.
- The coast distance is max(0, D−2d); its departure-frame time is distance divided by c tanh η. Divide this time by γ_peak for the coast clock onboard.
- Sum both powered legs and the coast. The threshold is a = 2c²(γ_cap−1)/D. Use exact c = 299,792,458 m/s and g₀ = 9.80665 m/s², with a Julian year of 365.25 days.

See [Oxford's constant-proper-acceleration equations, Table 4.1](https://users.physics.ox.ac.uk/~Steane/teaching/rel/rel_A.pdf#page=49).

## Reduced braking capacity

A separate braking engine can be smaller if the flight is planned around its **net axial deceleration**. A weaker backup on the nominal trajectory is a different case. For comparison, give the backup 0.25 g of balanced proper deceleration. This is a hypothetical capability, not the result of losing one outlet. Keep the 4.37 ly target, assume straight thrust and instantaneous transitions, and use no coast.

| Case | Start braking from departure | Peak speed | Speed at target | Departure-frame / onboard time to arrive at rest |
|---|---:|---:|---:|---:|
| Nominal: 0.50 g out, 0.50 g braking | 2.185 ly | 0.883c | 0 | 7.278 / 5.377 yr |
| Alternate: plan for 0.25 g braking from departure, with 0.50 g out | 1.457 ly | 0.821c | 0 | 8.360 / 6.743 yr |
| Late discovery: only 0.25 g available at the nominal midpoint | 2.185 ly | 0.883c | 0.769c | Not at target |

In the last case, stopping takes 4.370 ly **after** the switch; the stop is 2.185 ly beyond the target. An early switch adds 1.08 departure-frame years and 1.37 onboard years to the nominal trip, but does reach the target at rest.

For acceleration `a` followed by deceleration `b`, the total powered distance is `D = c²(γ_peak − 1)(1/a + 1/b)`. The first leg covers a fraction `b/(a+b)` of `D`; sum the two powered times using each leg's acceleration. Under constant braking, `γ` decreases by `b Δx / c²` over distance `Δx`. To flag a snapshot that can no longer stop on this line with the available balanced thrust, compare the remaining distance with `c²(γ − 1)/b`. This check does not require guessing what failed or assigning a survival outcome.

Use this as a [propulsion trade](exterior-design.md#production-backlog): record the remaining **balanced** braking capacity and when it is known. A second engine may still share power, coolant, controls or reaction-mass feed. A lone canted outlet is not equivalent to half the axial braking until its lateral force and torque are accounted for. The nominal no-coast profile has no stopping-distance reserve once on its full-thrust braking curve.

## Implication for Layout A

Use **0.50 g as a candidate nominal load case** if 0.90c is a ceiling rather than a required milestone; keep 1.00 g as a comparison, not a certified limit. If hitting 0.90c is required in this idealized profile, try 0.60 g rather than designing to the rounded threshold with no room to spare. At any structural cut, compute the inertial force from the instantaneous mass being accelerated across that cut and check both acceleration directions. A changed nominal acceleration does not connect the cabin's interrupted load path or validate its joints. It also does not necessarily halve the wet-ship peak load if the mass history changes.

This is mission kinematics, not a propulsion, propellant, heat, or shielding calculation. The switch to braking assumes a way to thrust in reverse without exposing an unprotected end; the actual braking sequence remains open. No safety factors, transients, side loads, or impacts are covered. See [the coil and load review](r1-magnets-and-loads.md) and [Layout A](systems-layout.md).
