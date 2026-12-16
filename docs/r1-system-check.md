# Orion R1: integrated crew and cooling check

Keep the 4.37 ly / 0.50c / 0.10 g reference. This check compares a four-person fit candidate to a two-person control, and keeps each heat sink at its own temperature. No installed life support, coolant loop, shielding protection or drive is demonstrated.

![Axial and transverse sketches of the current habitat rings and four berth envelopes](evidence/r1-system-check/Orion-R1-Hab-Check.svg)

## 1. Four berths fit a slice; the living section is still open

Integrate the [actual Layout A rings](../tools/build_systems_layout.py) as frusta. Gross exterior: 175.57 m³. After a uniform radial allowance of 100 / 150 / 200 mm and about 11.91 m³ for the modeled tapered spine, the upper bounds before other installation losses are **151.20 / 145.15 / 139.23 m³**. The middle case leaves **29.32 m³** above the [NASA four-person functional-space comparison](https://ntrs.nasa.gov/api/citations/20210024855/downloads/BVAD_2.15.22-final.pdf#page=42) of 115.83 m³. This is budget for all remaining exclusions, not spare lived-in space. Its six-person comparison (170.14 m³) exceeds the existing volume after the spine even if no radial allowance is deducted.

Within the full-radius barrel, four cardinal berth envelopes fit from x = 20.45–22.55 m, at local radial offsets 0.95–2.35 m and tangential offsets ±0.625 m. The outer corner is at r = 2.432 m against r = 2.85 m in the middle case. A separate Ø0.70 m axial witness fits between them in one diagonal sector (center r = 1.90 m); it is not an accessibility or hatch standard. A two-person control can remove an opposing pair and free 7.35 m³ of berth-box envelope. The spine is already about 0.80 m in radius at the aft neck while the trial inner cabin radius is 0.75 m there: that station needs the [neck reroute](aft-transfer.md), not a claim of continuous passage. Fit sanitation, exercise, galley, systems, protected refuge, opposite-direction restraints and an unbroken access route before promoting this volume to net habitable space. NASA's figures are comparison points, not proof of 13-year habitability.

## 2. Reject a simple axial stretch; reserve a separate store

The [13.02-year inventory](r1-heat-and-crew-audit.md) is 45–60 m³ packaged food for two or 90–120 m³ for four, excluding access, waste and reserves. If a separate cylindrical hold uses inner radius 2.85 m, a 0.80 m service spine and a test 80% effective packing fraction, the required length is **2.39–3.19 m for two** or **4.79–6.38 m for four**. This follows `L = V / (0.8 π (2.85² − 0.80²))`.

A straight insert ahead of the hot wings pushes their tips aft and debits shadow by `L tan(1°)`, **42–56 mm for two** or **84–111 mm for four**. All cases spend more than the **8 mm** above the existing 100 mm clearance requirement. With no change to the wings, four would instead ask for Ø8.75–8.81 m at the shield, near or beyond the Ø8.80 m proxy already found to intersect the guarded brake envelope. Do not select a bigger circular disk from this check. On the fixed-length aft alternative, the inner flat of the Layout A square frame is at `1.54/√2 − 0.072` m; a centered circular hold with 50 mm guard, an 0.85 m central reserve and 18.5 m of length leaves only about **12 m³** gross annulus, before access. This rejects a simple centered cylinder through the existing frame, not staggered pods or a redesigned frame. Next geometry: try discrete protected stores within the current axial extent; if not feasible, redesign the frame and radiator roots together. Food shelf life and package selection remain open.

## 3. Heat gates that the layout must meet

| Loop | Tested limit | What is still missing |
|---|---|---|
| Hot drive and rejection | All-on departure has 3.79 MW of modeled headroom, or +16.77 t if there is no new direct heat. With the worst sector isolated, the limits are 2.63 MW or +11.65 t. A derated surviving bank at brake onset has only **0.744 MW or +8.10 t**, falling to **0.221 MW or +2.40 t** with a further 10 K drop across the profile. | The trade-off uses 0.226 MW per added retained arrival tonne at departure and 0.0919 MW/t at brake onset, with the original 0.25 ppm drive-loss assumption. Added new heat and added mass spend the same headroom; these are intercepts, not additive. Actual loss, conductance, pumps, installation and sector isolation remain open. |
| Magnets / 20 K cold stage | The Blender eight-blade direct-view rerun below still clears the provisional 50 W cold duty in deep sky. The simplified parking check reaches only **52.7 W** at the cold stage under the old electrical factor. | Coil losses, leads, intercepts, supports, temperature of shadowing hardware, other refrigeration loads, actual startup and daylight/orbit attitude. Do not treat 52.7 W as a cooler rating. |
| Cabin / warm rejection | At a **285 K emitting face**, ε = .90 and direct-view factor 0.80, a diagnostic 5 kW requires **18.6 m² per healthy full-duty bank** (37.1 m² installed for two such banks). A 0.575 kW crew-average component was previously estimated for four; 5 kW is not a cabin power rating. | Route heat from actual equipment, size humidity and exercise peaks. A passive 285 K radiator cannot by itself sink a condensing surface below the NASA reference 283.2 K cabin dew point through finite gradients. Add a colder or active humidity-rejection path, not an automatic connection to the magnet radiator. |

The hot sizing base already carries a **100 t non-hot-fin/rim placeholder**. Allocate food, cabin, both service loops, shields and frame inside it before treating any excess as new. If the entire two-to-four difference in packaged food (17.4–22.7 t) is incremental, the starting load rises **3.94–5.14 MW** and brake onset **1.60–2.09 MW**. Both exceed their respective all-on departure and one-bank braking margins. The dry-food difference (6.37 t) alone costs about 1.44 MW and 0.59 MW before packaging or equipment. Use the same food basis in both crew branches; do not subtract retained waste or double count the unallocated 5 MW. See the [phase test](r1-radiator-banks.md) and [NASA cabin environmental reference](https://ntrs.nasa.gov/api/citations/20210024855/downloads/BVAD_2.15.22-final.pdf#page=59).

### Blender check: cold surfaces with the larger hot array

Start with the exact editable R1 scene, replace its four hot blades with eight continuous proxy blades, edge tubes and headers at 35° + 45° × i, and add the Ø8.60 m screen proxy. The old display cold boxes are excluded and the same two fitting boxes are evaluated, with no triangle intersections at nominal or +100 mm envelope. For the wider 18.60 m² pair, outward radiation at 275 K remains **5.428 kW**. Two targeted quadratures with 1200 K uniform hot faces give **31–40 W total** direct exchange, inward plus outward, vs 13–16 W of direct inward exchange in the earlier four-blade test (different evaluated face temperature). It leaves **5.387 kW** after the fine direct-face debit. In the separate 400 km, Earth-IR-only parking control it leaves **4.271 kW**. At the same provisional 80 W electrical per W lifted from 20 K, these imply 66.5 W and 52.7 W of total cold duty respectively. Direct plate radiation is not the blocker in this model; common hardware can absorb and re-radiate, header temperatures are unset and solar/albedo are absent. Do not sum these different states or assume geometric protection if the attitude changes.

[Blender evidence](evidence/r1-system-check/cold-expanded.json) · [reproduction script](../tools/check_r1_cold_expanded.py).
```sh
blender -b models/integration-r1/Orion-Integration-R1.blend --python-exit-code 1 \
  --python tools/check_r1_cold_expanded.py -- /tmp/orion-cold-expanded.json
```

## Parking and coil commissioning are different states

The earlier 400 km parking control has **221 W** warm-end reserve after Earth IR at the assumed 4.05 kW load. At 1 AU with diagnostic solar absorptivity 0.15, **1.08 m² projected and unshadowed** spends it, and one face-on 9.30 m² outward panel would absorb **1.90 kW**. These are isolated direct-solar sensitivities, not a parking attitude specification. [NASA solar irradiance](https://earth.gsfc.nasa.gov/climate/projects/solar-irradiance/science).

Pointing the nose toward the Sun may geometrically hide the cold panels behind the opaque disk while roll puts nadir in their plane. For the aft outward corner (x = 18.20 m, y = ±0.75 m, z = ±3.2001 m), subtract the 100 mm test guard and 0.27° solar half-angle: the ideal Ø8.60 m disk shadows the entire face within **2.60°** of that axis. This neither removes Earth reflection nor establishes that the attitude is available or stable in the mission orbit.

To separate reflected Earth light from direct sunlight, integrate a Lambertian 400 km Earth disk, no hull occlusion or clouds, with both outward faces in the Sun–nadir plane. Use uniform longwave exitance 240 W/m², illustrative uniform shortwave reflectance 0.30 and panel solar absorptivity 0.15. [NASA Earth energy budget](https://science.nasa.gov/earth/earth-observatory/climate-and-earths-energy-budget/).

| Sun-to-nadir angle | Absorbed Earth shortwave | Residual after the 4.05 kW reference load |
|---:|---:|---:|
| 60°, Earth blocks the Sun | 0 W | +218 W |
| 90° | 9 W | +209 W |
| 120° | 163 W | +55 W |
| 150° | 283 W | −65 W |
| 180°, illuminated Earth | 326 W | −108 W |

This unobstructed control gives 1.160 kW of IR, consistent with the earlier 1.157 kW ray estimate for the same roll. Even with direct Sun blocked by the nose, **the day-side Earth reflection can spend the full reserve** in this sensitivity. Thus the [Earth-departure animatic](departure-animatic.md) stays pre-burn with magnet standby or cooldown explicitly unassigned; commissioning and verification come before the flight phase that needs active protection. Do not equate render color to surface absorptivity or claim full duty in parking. Inward faces, hull exchange, true attitude/time history, transient heat capacity and standby power are still open.

[Reproduce the Lambertian parking check](../tools/check_r1_parking_albedo.cjs) with `node tools/check_r1_parking_albedo.cjs`. Integrate over disk directions; for each ray use the first surface intersection and multiply reflected radiance by the local solar incidence, then project onto the outward panel normal. For the table use 5,427.64 W outward and the unoccluded IR/shortwave model; do not add the independent face-on Sun sensitivity to these shadowed control rows.

**Design choice for the next pass:** keep four berths on the drawing and two as the compact control. Do not freeze four until its separate cargo geometry and the retained mass both close together. Use physically distinct hot, magnet and cabin rejection, then test installed routing and the one-bank brake case again. No change to the main editable scene.
