# Orion: design gates for the least-fiction layout

**Objective:** choose the first-arrival layout that needs the fewest independent unproven premises, not the one that looks best or has the lowest mass in isolation. Keep 0.50c cruise, 0.10 g and a full onboard stop as the nominal mission. A 0.45c sensitivity keeps the optics visible but trades against longer unpowered coast, stores and lifetime. Do not silently change the baseline or add destination infrastructure.

## What counts as an assumption

| Layer | Current status | What would reduce the assumption |
|---|---|---|
| Ship geometry, tank capacity, radiator view | Ø16 × 100 m is an analytic contender, not fitted. The previous inter-fin bays failed heat rejection. | Measured guarded envelopes and independently reproduced direct-sky views with the fuel bays, the rest of the ship and the failed bank still present. |
| Working mass and braking | Dense liquid is a density proxy. Equal inventory was credited for the balanced failure only. | Repeat the feed/volume/retained-mass budget in both phases. Compare a full isolated cell, demonstrably bounded fill, and the uncertainty in mass growth. |
| Energy source and storage | Nonmagnetic bulk antimatter containment is an explicit fictional premise. Laboratory magnetic confinement offers a real principle, not mission-scale capacity, reliability or a backup. | Treat charged antiproton trapping and cold neutral antihydrogen trapping as separate evidence. Demand actual evidence for usable onboard inventory and lifetime before replacing the fiction label. Do not add a generic “magnet” and count the gap as solved. |
| Energy conversion and radiation | Source-to-jet coupling and escape of non-jet energy are two distinct unverified terms. | Compare phase-specific jet, escaped and deposited energy; keep crew dose and secondaries separate. A favorable radiator plot does not resolve source radiation. |
| Structure, life support, operating modes | Retained masses, routing, protection and reserves are still provisional. | Close the net load paths, fit protected volumes, verify thermal/path sensitivity and track what actually remains at brake onset and arrival. |

[CERN BASE](https://home.cern/news-page/base-experiment-cern-succeeds-transporting-antimatter/) demonstrates small-sample charged antimatter transport under laboratory conditions. [CERN ALPHA](https://alpha.web.cern.ch/2-trapping-antihydrogen/) describes magnetic trapping of cold electrically neutral antihydrogen through its weak magnetic moment. Neither is evidence for bulk storage over the mission. Keep any nonmagnetic reservoir a visibly labeled placeholder; do not model real containment hardware from these precedents. The current [hull sweep](r5-hull-sweep.md) also has no physical energy-source envelope: its preferred case budgets mass-equivalent consumables but does not fit them in the scene.

The [source-energy frontier](r5-propulsion-trade.md#source-energy-frontier-independent-of-hull-geometry) shows which nominal propulsion gaps cannot be solved by adding hull volume. Use it alongside, not instead of, the geometry comparison.

## Order of work

1. **Verify separated bays.** Start with Ø16 × 100 m (tank first) and Ø16 × 90 m; compare a radiator-first or narrower alternative if the first pair hits a hard constraint. Use evaluated geometry, not a pure bounding cylinder; measure usable volume, shadow clearance, two-view radiator exposure and the affected bank. Keep the 56 m R5 and its previous rejection as references.
2. **Compare source left on the ship.** Keep self-contained propulsion at nominal speed as the primary study. A departure-side assist may move part of the energy burden off the ship, but it does not remove onboard stopping. In the 0.65c-exhaust idealized canted ledger, deleting the entire thrust requirement on departure still leaves roughly 28% of the total working mass and paired energy consumption dedicated to braking, before any situational reserve. Treat lower cruise as a comparison rather than quietly substituting it. Preserve an explicit one-cell fault criterion.
3. **Record the smallest remaining gap and show it in the layout.** Do not spend a rendering pass decorating a rejected arrangement. Show verified component placement and clearly outline any blocks that remain fictional. If two designs trade the same physical bottleneck, retain the two candidates and quantify what change separates them.

A candidate is ready to call the least-fiction *reference layout* only after its shielded working volume, chosen operational failure case, hot/cold view and mass feedback have been checked together, and each open assumption is named with the scale of the gap. If the nominal mission cannot meet these gates without an additional premise, report the smallest concrete requirement change and what it buys instead. That is a valid outcome; claiming the current scale is solved is not.
