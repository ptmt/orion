# Mission and habitat design basis

This is the input contract for the next engineering layout, not a claim that the ship can fly. It supersedes the compact habitat as a sizing basis; previous studies remain comparison cases.

## Hold fixed for the next iteration

| Input | Design basis |
|---|---|
| Crew | **Four people**, all carried from departure to arrival |
| Flight | **0.10 g proper acceleration and braking; 0.50c nominal cruise** |
| Reference route | **4.37 light-years**, around **13.02 years onboard** in the reference profile |
| Arrival | Orion arrives first and stops under its own power; no equipment at the destination |
| Habitat envelope | **Ø12 m × 22 m nominal shell**, with a **Ø12.37 m × 22.58 m** film-model outer envelope to check against clearances |
| Interior planning case | **15 years for four** as a stores and maintainability scenario, not a new flight duration, margin certification, or capacity proof |

Use the [film model](film.md) for the habitat shape. Hold the envelope fixed while comparing outer-ship layouts; do not reclaim it for tanks or quietly shrink it to make a budget pass. Fit and weigh actual interiors before calling the outer shell a pressure vessel design. The ~2,488 m³ cylinder is a gross geometric upper bound, not walkable volume, pressurized usable volume, or stowage.

## Solve around the habitat

1. **Room and inventory fit → retained mass.** Track occupied, equipment, circulation/service and stowage volumes separately. Inventory food and spares separately from water in circulation, contingency water and waste. Count each mass once; track what's still aboard at braking and arrival. Four people for the reference flight is about 19,000 person-days; the 15-year case is about 21,900. Keep consumable assumptions explicit and repeatable.
2. **Retained mass → tanks, thrust and heat.** Sweep hull length, tank bay placement and cell splits, then recalculate departure and braking budgets for the added habitat and frame mass. Check the same isolated-cell case and what it leaves to finish braking. Track habitat heat separately from drive and cold loops; do not assume a pass in one loop pays for another.
3. **Geometry → shield and radiator sizes.** Solve shield diameter against the full occupied hull, including hatches, tank guards and articulation. Distinguish geometric shadow from verified dust and radiation protection. Then check exposed radiator area and clear cold-sky view, including one isolated bank. Compare nose-forward brake and protected flip without treating either as selected.
4. **Load path → frame material, sections and mass.** For each candidate record support spacing and how thrust, tanks, habitat and shield connect to the spine. Compare candidate materials and section geometry for stiffness, buckling, opposite-direction loads in braking cases and off-axis loads. A straight axial 0.10 g case is not enough to pick beam thickness. Feed the resulting structural mass back into step 2 rather than holding it fixed.

The old **Ø16 m × 100 m** [prototype](r5-separated-bays.md) is a control with the compact module, not a candidate that already fits this basis. [Keeping its fin bay fixed](r5-design-gates.md#larger-habitat-film-scale-and-engineering-comparison) leaves only ~1,337 m³ of estimated tank volume against ~1,818 m³ needed **before** habitat mass growth. Start the new comparison around **114–115 m** to recover axial bay length, and test redistribution alongside it. The [first sizing screen](r5-habitat-hull-screen.md) compares a wider 115 m variant with a narrower 130 m variant; the [split mesh](r5-split-layout.md) and [frame audit](r5-frame-audit.md) now quantify guarded fit, direct sky and structural sensitivities. Integrated verification remains open. If no geometry closes the mission, report the limiting constraint; keep alternate speeds and crew counts outside the baseline.

## Interior blockout brief

[Start with the H1 transverse deck basis](habitat-h1-basis.md). The H0 packaging sketch is archived and must not be used as a deck plan.

| Zone | What to reserve in Blender |
|---|---|
| Forward | Flight and engineering stations with an external forward camera feed; a sideward sightline only if it can be protected |
| Quiet | Four private berths and personal lockers, away from exercise and loud maintenance |
| Shared | Galley and a table for all four; exercise and a separate hygiene area nearby |
| Protected core | Medical and emergency shelter space for all four; keep it accessible from both ends of the occupied module |
| Service and stores | Accessible life-support racks, workshop, daily lockers, bulk food and spares, and segregated waste; reserve room to remove a rack, not just stand in front of it |

Start with transverse decks: under aft thrust, apparent down is toward the stern. Keep a continuous axial passage with handholds and restraints for coast; keep exits and racks usable independently of the final braking attitude. Don't cut detailed rooms until the pressure boundaries, circulation and service clearances are visible. First interior deliverables: one labeled cutaway with four human scale references, one eye-level frame from the galley toward its vertical passage, and one frame at the flight station where the nose shield blocks any direct forward view. Keep the wide-orbit exterior and the interior on the same habitat dimensions.

## Reversible interiors

Use this layout for detailed interior design on all six H2 decks. The [selected mission](../mission_design.json) spends [5.32 years accelerating, 2.38 years coasting and 5.32 years braking](mission-study.md#flight-and-failure-results). The bow stays forward. Apparent down changes from aft (+X) to noseward (−X) across the weightless coast. Deck numbers stay fixed.

Keep 2.80 m clear between structural faces before fittings. Both faces need walking surfaces, flush load-rated mounts, recessed lights, ventilation and protected utility connections. Keep controls, restraints and handholds reachable in all three phases. Guard trunk openings against falls in either direction. A ceiling fitting must also work as a floor fitting or move before braking.

| Deck | Keep available in every orientation | Move or turn during coast |
|---|---|---|
| D1 | Flight computers, communication links, emergency controls | Seats, work surfaces and operator displays, one station at a time |
| D2 | Privacy screens, retained storage and ventilation | Restrained bunk, task light, desk and personal controls |
| D3 | Sealed food stores and galley services | Table, seats and preparation surfaces |
| D4 | Water jacket, plugs, four restrained repair berths and autonomous retrieval from either trunk | No changeover required for emergency care |
| D5 | Waste collection, sanitation, water recovery and isolation valves | Exercise stations and adjustable user supports |
| D6 | Process racks, life support, distribution and isolation controls | Operator stations and workbench |

### Changeover and acceptance

Work one room at a time in coast. Secure loose articles, isolate the module’s utilities and engage a captive robot grip before releasing its mounts. Move one module at a time. Engage and verify the opposite latches before releasing the grip. Reconnect and test services. Load-test each installation for braking and record the mass shift and new attachment loads in the ship ledger.

For each room deliver departure and braking layouts, the swept volume of the load and handling robot, and a recoverable intermediate pose. Check the largest occupant, closed screens, blocked access, power loss and a failed latch. Demonstrate a way to park or retrieve a stalled module without blocking a trunk. Preserve crew escape, fire response, ventilation, sanitation, emergency controls and [unattended medical rescue](medical-support.md) even if all four people lose consciousness during changeover. Keep rescue resources independent of a furniture move.

The paired surfaces and changeover procedure are design requirements. Existing departure renders establish only one orientation. Weigh actuators, catches, duplicate connections and reinforcement before assigning a mass allowance.
