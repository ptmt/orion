# Orion exterior: a render candidate, not an engineering freeze

![Three views of the Orion exterior](evidence/exterior/Orion-Exterior.webp)

[Editable Blender scene](../models/exterior/Orion-Exterior.blend) · [Fore quarter](evidence/exterior/fore.webp) · [Side profile](evidence/exterior/side.webp) · [Aft quarter](evidence/exterior/aft.webp)

Use this one silhouette for the next set of shots. It is the approximately 56 m Layout A ship with the four visible racetrack coil channels from R0 and the shorter, wider cryocooler panels. A blunt segmented shield reads from the front; the exposed coils, pale cabin and long low radiator wings read in profile; the aft end is a dark propulsion envelope, not a designed nozzle. No exhaust or invented magnetic glow. Keep the existing component datums rather than resizing the ship separately for each shot.

**What is locked for the shots:** the Ø8.2 m nominal nose disk, four coil groups, central cabin, short top/bottom cryocooler panels, long aft radiator wings and aft machinery envelope. These are editorial dimensions. They are not certified for flight. The combined geometry retains the Layout A nose at x = 0, not the standalone R0 nose or catcher. The unconnected legacy R0 hot-return guides and schematic witness hoop are hidden for the shots, not removed from the underlying studies. The extension strips use the same material as the rest of each cool radiator.

**What stays deliberately unresolved:** the cabin's load path, the radiators' survivability, real magnetic performance, braking, propulsion, and the energy store. The aft area contains an unallocated systems bay. Antimatter is an optional story premise, not a settled fuel architecture; no trapping or reservoir hardware is implied by any exterior detail.

## Production backlog

**Current priority:** close the [mission, thrust and heat trade](design-gates.md) before freezing the localized hardware below. Keep the existing exterior as a film baseline.

| Priority | System | Already touched | Open next step / what counts as done |
|---|---|---|---|
| P0, before engineering freeze | Frame, mounts and mass | The cabin interrupts the drawn longerons over 7.7 m. The [tube comparison](cabin-bridge-sizing.md) used 100 t as an illustration, not a mass estimate. | Compare an inboard spine with cabin ring pickups. Draw both end adapters, the R0-to-Layout-A pickup and aft thrust-frame joint. Build a station-by-station component mass and transverse center table. Check paired acceleration/braking load cases at 0.5 g, with 1 g as comparison; include eccentricity and restraint in two axes. |
| P0 | Passive shield and neutral debris | R0 sized an ideal disk and drew passive layers. This gives geometric shadow, not dust protection. | Define route and loss budget; separate gas and dust erosion from rare large grains. Compare candidate passive layers for deposited heat, transmitted secondaries and material loss through arrival. Establish a braking/attitude envelope before deciding which faces need protection. |
| P0 | Active ion shield and reserves | A/B/C/D racetracks exist in Blender. In prior tests fewer hardware hits did not mean fewer protected-section crossings. | Compare field-off and field-on against the same physical aperture and geometry. Report crossings, hits, unresolved rays and secondaries, including loss of a channel; do not treat neutral grains as deflected. Establish whether three reserve channels are useful before committing to their mass or standby draw. |
| P0 | Cooling and radiator deployment | The wider cool panels give about 4.28 kW directly to space at 275 K against an illustrative 4.05 kW rejection load; the long hot wings are separate. | Specify the hot shield/drive loop, warm reject loop and 20 K cold stage separately. Install candidate supports and headers in the geometry and rerun interference and paired view checks; then model net exchange and cold feedback. Test wing shadow during cruise and braking. Estimate steady, ramp and fault heat independently. |
| P0 | Propulsion and braking | [Flight profiles](flight-acceleration.md) describe kinematics only. At 0.5 g the 4.37 ly profile reaches 0.883c and immediately brakes. | Compare a shared propulsion system with separate nozzle banks against separate acceleration and braking engines. For [nose-forward braking](#nose-forward-braking-first-clearance-check), compare face outlets with tucked rim outlets and place forward/outward exhaust paths so the full plume clears the shield, radiators and mounts; budget axial thrust loss, shared-system failure modes, dry mass, reaction mass and waste heat. Compare against a flip with aft protection before selecting an architecture. |
| P0 | Aft protection and turning exposure | A midpoint flip makes the aft end lead throughout braking and briefly puts the sides into the flow. [Equal-column patch runs](dust-patch-exposure.md) show that the aft incident load depends strongly on where dense material is encountered. | Compare an aft shield for flip braking with a nose-forward braking concept. Map exposed aft, flank and radiator surfaces through the turn and braking leg; check that any added shield clears propulsion and heat rejection. Evaluate passive dust and neutral-gas protection and secondary radiation before committing to a configuration. |
| P1, after power and thrust envelope | Energy store / optional antimatter premise | No containment, life, inventory, or power conversion design. A bay is reserved, not allocated. | Keep an opaque, replaceable story envelope for now. Decide how much fictional license is acceptable; give the bay only external requirements (volume, mass, heat interface, isolation and failure behavior). If the story needs magnets here, distinguish the speculative energy-store system from the forward ion-deflection coils. Do not design exterior detail around unverified containment. |
| P1 | Cabin and operations | An exterior volume and a [dust inspection scene](dust-study.md), not a final pressure vessel or cockpit. | Choose which instruments and inspections carry the story; keep window placement consistent with forward protection. Reserve volume for crew, supplies and redundancy after the structural cutaway. |
| P2, shot work | Finishes and lighting | Three cameras shared by one editable scene, with no geometry swaps. | Pick the hero composition, then add paint wear, credible servicing seams, controlled highlights and a scale cue only where visible in frame. Keep the exact exported board, stills, and scene. |

The [cabin bridge cutaway](cabin-bridge-cutaway.md) compares a continuous inboard route with optional lateral ring pickups, without changing this film scene. Service routing, the aft adapter and thrust interfaces still need work; they can move real geometry.

## Nose-forward braking: first clearance check

The [Blender fit check](brake-fit.md) compares both placements on the unchanged exterior and records which mock-ups to carry forward.

| Placement | What it buys | What to check in the cutaway |
|---|---|---|
| Forward-facing outlets on the nose | Exhaust can leave directly forward, with no geometric cant required by the shield. | Show the shield opening and the outlet in both closed and firing states. An exposed firing outlet faces the incoming dust at the start of braking. |
| Opposed outlets tucked behind the shield rim | The openings can sit inside the nominal incoming-flow shadow. | Show the entire exhaust envelope passing outside the absorber **and** the replaceable rim sectors. Route thrust to the fore structure rather than assuming the shield panels carry it. |

**Proxy, not a thruster design.** Use the [Layout A forebody builder](../tools/build_systems_layout.py) as a dimension source, not a collision check against the evaluated film mesh. The baseline screen is Ø8.20 m, with (x) increasing aft. Put each proxy outlet at (x = 2.00) m, radius 3.70 m, with a projected radial half-width of 0.15 m. For the ideal disk at (x = 0), the aperture alone sits 215 mm inside the 1° geometric shadow. That does not include its housing or oblique material transport.

Use an illustrative 10° plume half-angle and require 100 mm **radial** clearance from the envelope at each plane. For outward cant `c` from the forward axis, the inner edge at plane `x` is `3.55 + (x_outlet − x) × tan(c − 10°)` in metres. Below, positive margin means the proxy leaves more than the chosen 100 mm clearance. The rim check bounds the un-beveled sector boxes by their outermost radius, independent of azimuth.

| Controlling section | Minimum cant at outlet x = 2.00 m | Margin at 35°, x = 2.00 m | Margin at 35°, x = 2.25 m |
|---|---:|---:|---:|
| Thin reference disk, x = 0 | 28.0° | +283 mm | +399 mm |
| Full-radius absorber shoulder, x = 0.50 m | 33.4° | +49 mm | +166 mm |
| Sector rim bound, x = 0.72 m, r ≤ 4.111 m | 37.3° | −64 mm | +53 mm |

**Blockout choice:** compare the face-outlet version with the tucked pair 2.25 m aft of the datum, at 35° cant. Moving the proxy back 250 mm recovers the rim margin in this bound while retaining 211 mm of aperture-only shadow at 1°. It also moves the package toward the first cryostat; the engine body, mounts, service lines and full three-dimensional exhaust still have to fit. At 35°, matched opposing outlets need 22% more summed thrust to deliver the same axial braking than uncanted outlets. That is a projection loss, not an estimate of fuel, heat or engine mass. A clear cone excludes neither backflow nor heating.

**Load path:** a nose-mounted brake pushes the downstream mass toward the stern. This can leave the cabin bridge in compression, like the aft drive in acceleration, but the axial load at a cut now follows the mass **aft** of that cut, not forward. In the symmetric case the two transverse forces cancel at ship level, not at each mount. Leave the fore pickup and the one-outlet force and moment open; two outlets do not by themselves establish redundant braking.

## Render from the saved scene

Open [Orion-Exterior.blend](../models/exterior/Orion-Exterior.blend). Set the frame first, then set **Output Properties → Format → Resolution** to the selected dimensions at **100%**. The frame markers switch cameras, but not output dimensions. The file opens at frame 1 in the quarter-view format.

| Shot | Frame | Published raster | 2× raster, same framing |
|---|---:|---:|---:|
| Fore quarter | 1 | 1920 × 1080 | 3840 × 2160 |
| Side profile | 101 | 1920 × 740 | 3840 × 1480 |
| Aft quarter | 201 | 1920 × 1080 | 3840 × 2160 |

The side camera is orthographic with a slight downward pitch (4.9°). Use it for film composition, not for engineering measurements. For a new angle, duplicate a camera in your working copy and check the full ship in the camera frame before rendering. Keep any structural cutaway separate from these film shots.

For a quick quality check, render two copies of the same small region of the fore shot at the intended output resolution. Pick a region that includes a shield panel, a coil edge and thin truss. Compare the published settings (64 Cycles samples, adaptive noise threshold 0.026, denoising off) against an initial trial of 256 samples and threshold 0.01 with denoising still off. Keep the camera, lighting and exposure fixed. Clear the region before rendering the full frame. The native proof below uses exactly these two settings.

Save a transparent RGBA PNG for display review. Keep scene-linear RGBA OpenEXR for a grade or background swap, and test the alpha interpretation against the destination background. The published WebPs use a dark blue background; the contact sheet alpha-trims, independently rescales and encodes each view as a small visual index. It is not a 4K detail benchmark.

For a 16:9 edit, center the unscaled 3840 × 1480 side plate in a 3840 × 2160 canvas (340 pixels of padding above and below). At 1920 × 1080 the equivalent padding is 170 pixels per side. This preserves the original composition; it does not make the side camera a 16:9 camera.

### Compare native hero crops

[Current: 64 samples, 0.026](evidence/hero-proof/current.png) · [Trial: 256 samples, 0.010](evidence/hero-proof/trial.png)

These are matching 768 × 432 RGBA PNGs from the actual 3840 × 2160 frame, viewed at 100%, with denoising off. The crop covers the shield edge, the front coil and the dark truss. The higher setting reduces visible grain on the dark supports while leaving the geometry unchanged; this is one still comparison, not a temporal test. The crop took about 8 s and 16 s, respectively, in one CPU run; this is not a full-frame runtime prediction.

To regenerate just these PNGs without saving over the scene:

```sh
blender -b models/exterior/Orion-Exterior.blend -t 8 --python-exit-code 1 \
  --python tools/render_hero_proof.py -- /tmp/orion-hero-proof
```

## Rebuild the published plates

The builder takes the wider-fin dry-fit as input and creates the film lighting, materials and cameras. To render a variation of the saved exterior, use the steps above instead of running the builder on it. Run the following from the repository root with Blender 4.3 and Pillow. Use the same verified DejaVu Sans regular/bold faces; set `ORION_FONT_DIR` if they are installed elsewhere.

```sh
blender -b -t 10 --python-exit-code 1 --python tools/render_exterior.py -- \
  models/cryo-fin-area/Orion-Cryo-Fin-Area.blend /tmp/orion-exterior
python tools/assemble_exterior.py /tmp/orion-exterior
```
