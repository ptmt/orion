# D4 shelter materials

**Keep the 20 cm water jacket as the baseline.** It sharply reduces energy deposition from protons arriving at 0.50c. For a stronger solar-event shelter within the same envelope, the next liquid to investigate is glycerol. The choice depends on the local radiation spectrum. [Crew exposure over the full mission](crew-radiation.md) remains unresolved.

## What reaches the crew side

For 145.15 MeV protons at normal incidence, zero of 5,000 primary tracks entered the front of the tissue block behind water. We counted 130 secondary neutron tracks there. The block absorbed 1.52 ± 0.30 µGy per million incident protons/cm², down from 1,440 µGy in vacuum. Zero observed crossings still allows rare transmission. At 200 MeV, 79.3% of primary tracks reached the block behind water. At 1 GeV no stack demonstrated a reduction against the bare control. The 0.50c example assumes a stationary interstellar proton before interactions with the ship.

Layers read from space to crew in cm. Al is aluminum, PE is polyethylene and W is tungsten. The six monoenergetic columns give **µGy per 10⁶ particles/cm²** with energies in MeV. The final column gives **mGy for the solar proton subset** with one standard error. Compare down each column.

| Stack | Shelter t | Departure t | p 145.15 | p 200 | p 1000 | γ 1 | γ 10 | n 10 | Solar mGy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bare target | — | — | 1440 | 898 | 513 | 4.12 | 20.2 | 48.9 | 2039.2 ± 2.3 |
| 20 water | 16.03 | 3541.7 | 1.52 | 709 | 541 | 1.45 | 15.8 | 11.3 | 91.1 ± 1.4 |
| 20 polyethylene | 14.35 | 3534.8 | 1.06 | 706 | 536 | 1.5 | 16.4 | 9.47 | 94.1 ± 1.4 |
| 20 glycerol | 20.22 | 3558.9 | 1.59 | 249 | 533 | 1.17 | 15.4 | 9.38 | 66.8 ± 1.2 |
| 1 Al + 19 water | 17.43 | 3547.5 | 1.35 | 610 | 540 | 1.37 | 15.6 | 11.3 | 84.1 ± 1.3 |
| 19 water + 1 Al | 17.15 | 3546.3 | 1.54 | 622 | 544 | 1.35 | 15.2 | 11.2 | 86.8 ± 1.4 |
| 1 Al + 14 water + 5 PE | 17.05 | 3545.9 | 2.11 | 609 | 538 | 1.37 | 15 | 11.4 | 87.4 ± 1.4 |
| 0.5 W + 14.5 water + 5 PE | 23.43 | 3572.2 | 1.32 | 279 | 515 | 0.926 | 10.5 | 11.2 | 65.1 ± 1.2 |
| 1 Al + 20 water + 2 PE | 19.37 | 3555.5 | 0.907 | 345 | 529 | 1.22 | 14.3 | 9.05 | 69.7 ± 1.2 |
| 23 water | 18.11 | 3550.3 | 0.792 | 459 | 547 | 1.24 | 15.1 | 8.89 | 76.7 ± 1.3 |

Adding 1 cm aluminum outside the full water jacket and 2 cm polyethylene inside reduced the solar result by 23% and the 200 MeV proton result by 51%. It added 3.34 t to the shelter and 13.8 t at departure. Glycerol reduced the solar result by 27% while retaining the original interior. The tungsten stack and glycerol were within two combined standard errors of each other for the solar case. These comparisons vary mass as well as composition.

The 1 cm aluminum skin on either side of 19 cm water gave similar results within sampling uncertainty. Layer order still affects installed mass because the outer skin covers more area. At 10 MeV the tungsten stack gave the lowest photon response, but little neutron improvement over water. Polyethylene cut the 10 MeV neutron response by about 16% while saving 1.68 t. Its structural supports and the cost of replacing accessible water are outside this comparison.

## Installation and flight

The fixed D4 exterior measures 2.8 × 6.4 × 2.7 m. Each layer occupies the difference between successive nested rectangular volumes with both plugs closed. Liquid containment adds 5% to liquid mass. Solids use stock mass alone. The 23 cm stacks leave 31.14 m³ inside and 2.24 m clear height, down from 33.12 m³ and 2.30 m. They require a new fit check. Any substitution needs engineering checks for supports, containment, fluid temperature, fire safety and access.

The [mission solver](../tools/mission.py) replaces the shelter mass and places the change at x = 30.9 m. Each shield reaches shutdown in the nominal simulation and with either a slot or three-fin fault halfway through departure. The lowest three-fin thermal margin is 3.47 MW for tungsten. These checks use the fictional converter and unchanged service loads. They do not model an earlier fault or new thermal equipment.

## Transport and normalization

[Geant4 11.4.p01](https://geant4.web.cern.ch/documentation/dev/bfad_html/ForApplicationDevelopers/Appendix/materialNames.html) uses QGSP_BIC_HP with default cuts and G4NDL 4.7.1. Each run has a 2 × 2 m flat wall, a 1 cm vacuum gap and a 30 × 30 × 15 cm G4_TISSUE_SOFT_ICRP block (13.905 kg). A uniform 30 × 30 cm parallel beam strikes normally. All particle energy deposits inside the block contribute. Front-face counts include each track once per event. A surviving primary can have scattered. Secondary neutron counts can include returning tracks.

The monoenergetic runs use 5,000 histories each. The solar case uses 150,000 sampled protons per configuration from the 34.26–2,500 MeV subset of [NASA-STD-3001 Table 4.8-3](https://www.nasa.gov/reference/4-0-human-performance/). We interpolate differential fluence as a power law between adjacent knots and sample by integrated fluence. The resulting 3.348 billion protons/cm² are applied as a single planar beam. Lower energies and exposure from other directions are omitted, including in the bare control. The result only compares walls under a common field.

Multiply mean deposited MeV per history by fluence, 900 cm² and 1.602176634 × 10⁻¹³ J/MeV, then divide by block mass for Gy. The [evidence](evidence/mission/shield-layers.json) includes one standard error of the mean from independent incident histories, including zero scores. Sampling errors omit physics and geometry uncertainties. A zero sample error for an unobserved event gives no bound on its rate.

These absorbed doses cannot establish the NASA solar-event or career limits in mSv. The calculation omits the nose, outer hull, magnetic field, gaps, surrounding scatter, galactic heavy ions, drive spectrum, occupancy, anatomical organs and radiation quality weighting. An all-direction exposure calculation needs those inputs. The [magnet trial](habitat-magnets.md) and [water coverage study](water-study.md) are separate screens. Their reductions cannot simply be multiplied into this table.

## Reproduction

Use Python 3.11 with geant4-pybind 0.1.3 and its datasets. Run from the repository root in a fresh virtual environment. Each invocation initializes a fresh serial Geant4 kernel.

```sh
python -m pip install geant4-pybind==0.1.3
python -c 'import geant4_pybind'
out=$(mktemp -d)
for stack in $(python -c 'from tools.shield_layers import STACKS; print(*STACKS)'); do
    python tools/transport_layers.py "$stack" 5000 "$out/$stack.json"
    python tools/transport_layers.py "$stack" 150000 "$out/$stack-solar.json" --solar
done
python tools/shield_layers.py "$out" > "$out/report.json"
diff docs/evidence/mission/shield-layers.json "$out/report.json"
```
