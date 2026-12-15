# Orion Integration R1: one ship, two views

![Fore quarter: segmented shield, the compact D channel, pressure bay, four hot blades and aft drive envelope](../models/integration-r1/Orion-R1-Fore.webp)

[Editable Blender scene](../models/integration-r1/Orion-Integration-R1.blend) · [Aft quarter](../models/integration-r1/Orion-R1-Aft.webp) · [Thermal ledger](evidence/integration-r1/thermal.json)

This is the new **exterior look-development scene**, not an engineering release. It uses the film hull at frame 1 rather than the old 345 m² blockout. The ship travels nose first for both powered legs in this layout. The working 4.37 light-year mission is **0.10 g / 0.50c**, with 13.02 onboard years and a 2.38-year onboard coast. Two Cycles cameras show the same geometry. The lighting is a narrow Sun key plus artistic bounce; it is not a prediction of the orbital scene, radiator temperature, or appearance at 0.50c.

## What is actually in the scene

- **Nose:** existing Ø8.2 m screen, with a physically drawn sector skin and a secondary barrier reservation. The layers and coating in the picture do not stand for a certified material stack or thickness.
- **Magnet bay:** the wider/lower D winding and flange proxies use the dimensions of the [D-only dry-fit](compact-d-dry-fit.md). A/B/C's outboard legacy geometry and the old D service hardware are hidden, not solved. Their open stations are intentional. The D winding remains without fitted service boxes, isolators and cooling. Do not infer magnetic coverage from the silhouette.
- **Brake station:** four small housings at 30°, 120°, 210°, 300° use the [35° outward cant](fore-brake-frame.md) and stay inside the nominal housing envelope. The figure does not show a drive, nozzle flow, support joints or a functioning redundancy system. The clearances in the linked study apply to its geometry and sample rays, not a loaded flight article.
- **Cabin and cargo:** the old outer pressure-bay envelope is retained. The cabin, access, pressure shell and cargo are not fitted inside it. The paired external camera apertures are not yet modeled.
- **Aft end:** four segmented hot blades, edge tubes and return headers follow the [275 m² full-hull candidate](full-hull-integration.md) at 35° azimuth and 1.90 m inner radius. The 18 mm visual seams omit ~1.1% of the nominal emitting footprint before any view-factor change. The mount probes are still reservations. The main engine bell and energy canisters remain visual envelopes; no antimatter device or real conversion mechanism is assumed.

## First linked test: heat during acceleration and braking

For comparison only: 100 t retained non-radiator mass at arrival, 10 kg per nominal emitting m², 1200 K, emissivity 0.90, 82.57% prior direct sky view, 5 MW set aside for other heat, and 0.25 ppm of ideal jet kinetic power deposited aboard. Keep the ideal 0.50c exhaust assumption and mass ratio of 9. The braking row uses a balanced equal-thrust set with a purely geometric multiplier of 1/cos(35°); there is no real nozzle model or configuration efficiency. All rows use the nominal undivided plate capacity of 24.03 MW, not a new calculation on the render mesh.

| State | In-flight mass (test only) | Ideal jet power | Required rejection | Nominal spare capacity |
|---|---:|---:|---:|---:|
| Start acceleration | 924.75 t | 72.85 TW | 23.21 MW | +0.82 MW |
| End acceleration | 308.25 t | 24.28 TW | 11.07 MW | +12.96 MW |
| Start braking | 308.25 t | 29.64 TW | 12.41 MW | +11.62 MW |
| End braking | 102.75 t | 9.88 TW | 7.47 MW | +16.56 MW |

**Departure sizes the hot loop in this test, even with canted braking.** The 0.82 MW is just 3.4% of capacity; a 5% reduction fails by 0.38 MW. At 0.50 ppm deposition the same ideal surface would need ~1375 K. Those numbers do not select a material, temperature or drive. They rule out calling this geometry thermally closed. Coast needs its own energy, waste heat and cold-stage budgets; shutting off the drive does not shut off the habitat or magnets.

## Before the exterior is frozen

| Priority / system | What we can already place | What must be demonstrated or explicitly fictionalized |
|---|---|---|
| P0 · Thrust, braking and energy | Aft drive and four fore outlet reservations | Close an arrival/departure mass ledger. Map mass flow, thrust and waste heat onto each phase; keep antimatter power and containment a clearly marked fiction assumption. Trace force to the spine and track shifting center of mass. Test the balanced spare-pair mode separately; do not treat a surviving single outlet as clean axial thrust. |
| P0 · Hot and cold loops | Four hot blades, headers and D package | Route hot supply and return, add pump/manifold envelopes and supports, then recheck the +20 mm hot envelope and shadow. Map cold-stage loads and a distinct warm rejection path; 1200 K blades are not directly cooling a cryostat. Replace blanket 5 MW with named loads, include blade seams, inaccessible area and one unavailable sector. Compare against the 255 m² wider-clearance control. |
| P0 · Magnetic protection | Compact D above/below the axis | Fit D service risers, isolators and interfaces first. Test both D shapes with equal-seed 145.15 MeV H+ with fields on/off, counting hardware hits, downstream crossings and unresolved tracks. Repackage A/B/C only after this comparison; draw independent versus shared services. |
| P0 · Passive protection | Primary disk, secondary barrier reservation | Separate neutrals, ions, grains and secondary particles. Validate material transport against the 140 MeV forward benchmark first. Keep tail-first plus aft protection as a separate fallback case; do not treat geometric shadow as dose or crew survival. |
| P0 · Structure and usable volume | Structural rings and pressure-bay silhouette | Model non-overlapping pressure volume, protected cargo, airlock and access. Follow thrust and braking loads around the pressure vessel; include mount loads and strength, not only intersections. Show coast handholds and reverse apparent down under braking. Update inventory and mass moments at departure, brake onset and conditional arrival. |
| P1 · Services and operations | The current broken-out bays give access landmarks | Reserve avionics, communications, external optics, bumper/shutter and replaceable heads, maneuvering, fault isolation, emergency power, life support and maintenance access. Check what still works in coast with the drive off, and what happens if one hot loop or the primary camera is unavailable. |
| P1 · Final visual pass | Same geometry in two 2560×1120 camera views | Make the fitted assemblies readable in the exterior and in a cabin/drive cutaway. Then render the hero, aft quarter and orbital departure. Keep labels in a separate flat overlay; no tiny text baked into the 3D surfaces. A dust-aged arrival is conditional on a damage model. |

First build order: **D service routes and hot-loop hardware**, then protected cargo and structure, then revise the drive and brake reservations against the updated mass and heat limits. Preserve a clear route for the next layout instead of filling the bay with ornamental hardware.

## Reproduce

The source asset is [Layout A exterior](../models/exterior/Orion-Exterior.blend) (Git blob `6d60fd6b9f148f8822be82577b5d02b8521583d7`). Blender 4.3.2 produces the editable scene and two transparent PNG passes. The repo WebPs present the passes on a flat dark background.

```sh
blender -b models/exterior/Orion-Exterior.blend -t 8 --python-exit-code 1 \
  --python tools/build_integration_r1.py -- /tmp/orion-r1
python3 tools/assemble_integration_r1.py /tmp/orion-r1
python3 tools/check_integration_r1.py
```
