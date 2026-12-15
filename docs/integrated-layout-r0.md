# Orion: integrated layout R0

![Independent Blender blockout, in forward quarter and aft views](../models/integrated-r0/Orion-Balance-R0.png)

This independent blockout leaves the film scene untouched. The [full-hull fit follow-up](full-hull-integration.md) supersedes this proxy geometry for installed clearance and radiator area. Keep the [0.10 g / 0.50c baseline](cruise-and-aberration.md). Ask whether a hot radiator arrangement can fit behind the screen **and** leave a plausible heat allocation for an unspecified drive. Nothing here sizes the engine, proves a shield, or qualifies a radiator.

## Geometry and direct radiation

Four double-sided, radial blades run from x = 26.2 to 51.2 m, behind the protected bay. The blade starts at radius 1.55 m and tapers from outer radius 3.50 to 3.05 m. The x axis points aft. The ideal circular disk is at x = 0. Project the entire bare panel against all azimuths at 1° incidence using `r + x tan(1°)`. The worst bare-panel margin is **143 mm**, leaving 43 mm beyond the nominal 100 mm test guard. Neither headers, mounts, legacy coil flanges nor the brake housings were checked as a complete assembly. The render includes placeholders that are not in the numerical visibility model.

For each panel geometry, use a cosine-weighted ray sample against the other ideal blades, simple coaxial volumes and an opaque disk, with 76,800 rays on a representative face and symmetry for the other faces. The coarser control differs by less than 0.2 percentage points in the cases below. Count only rays that reach space directly; ignore mutual radiation/reflection and occluder temperatures. This can neither prove a net thermal balance nor replace the evaluated Blender clearance checks. See [NASA's heat-balance reference](https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/).

## Compare screens and brake attitude

Use the [same ideal 9:1 departure/arrival mass ratio](capped-baseline-loads.md). For scale only, assume 100 t retained before radiators and before any added disk, 10 kg per emitting m² of radiator, emissivity 0.90, and an unallocated 5 MW hot-loop allowance. Added disk mass uses a diagnostic 20 g/cm² projected column, **not** a protective requirement, with no supports or cooling. The peak drive term is evaluated at departure, not averaged over coast. A physically separate loop is still needed for the cold magnets and the cabin.

| Geometry | Emitting area | Direct sky | Extra disk mass | Direct rejection at 1200 K | Allowed peak drive heat as fraction of jet power at 1200 K |
|---|---:|---:|---:|---:|---:|
| Ø8.2 m nose, two blades | 172.5 m² | 86.7% | — | 15.8 MW | 0.150 ppm |
| **Ø8.2 m nose, four blades** | **345.0 m²** | **78.2%** | **—** | **28.5 MW** | **0.321 ppm** |
| Ø9.39 m nose, four wider blades | 464.0 m² | 77.8% | +3.29 t | 38.2 MW | 0.434 ppm |
| Ø8.2 m nose + Ø8.31 m rear disk, four blades | 345.0 m² | 77.8% | +10.85 t | 28.4 MW | 0.289 ppm |

At 900 K the preferred four-blade arrangement gives only **9.03 MW** direct, or **0.055 ppm** after the allowance. At 1200 K, a **0.25 ppm** test loss leaves **5.21 MW** after the allowance with four blades, while two blades are **7.20 MW short**. At the previous 1 ppm sensitivity all four rows fail. The ppm numbers are limits or test inputs, not attainable propulsion efficiency claims. The 100 t basis is not a mass estimate.

The hypothetical rear screen at x = 58 m covers the fins under opposite axial incidence at 1° plus the same 100 mm guard; its radius follows the worst point on the fin toward the nose. A solid disk there lies in the aft drive envelope's exit direction, so the flip option is **not packaged**: no simultaneous plume path has been demonstrated. Nose-forward braking avoids that disk and retains the axial leading shield; it still needs a separate forward force path, safe exhaust direction, attitude control and shielded brake apertures. Do not equate any ideal shadow with protection against neutral grains, ions and secondaries.

## Working choice

Develop the **Ø8.2 m nose with four radiator blades** first. At the illustrative 103.45 t arrival mass it requires about **913 kN** axial thrust at departure and **304 kN** at brake onset, before cant or faults. Keep the forward brake drawn as a placeholder, and the larger nose as a contingency if real packaging or heat cannot fit. The larger nose increases total intercepted mass and incoming energy on the screen by 31% at the same trajectory, and costs more mass, even though it allows wider radiators.

The next tasks are a full Blender envelope and plume clearance check with the actual shield, coils and headers; an explicit drive heat-specification and mass range (not an antimatter storage design); and the experimental [140 / 145.15 MeV transport comparison](capped-baseline-loads.md#protection-preserve-the-exact-cruise-energy). None was performed here.

## Reproduce

```sh
mkdir -p /tmp/orion-integrated
python3 tools/check_integrated_layout.py > /tmp/orion-integrated/results.json
blender -b -t 4 --python-exit-code 1 --python tools/render_integrated_layout.py -- /tmp/orion-integrated
python3 tools/assemble_integrated_layout.py /tmp/orion-integrated
```

The last step needs Pillow and DejaVu Sans. The review plate uses native 2× Blender views and freshly typeset labels in a 2560×1584 PNG. No command saves to the film scene.
