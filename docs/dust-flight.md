# Orion: dust flight run 01

![Same Orion fore camera at departure, brake onset and conditional arrival, with a flight exposure timeline](evidence/dust-flight/Orion-Dust-Flight.webp)

[Editable Blender timeline](../models/dust-flight/Orion-Dust-Flight.blend) · [Quarterly snapshots (CSV)](evidence/dust-flight/flight.csv) · [Inputs, particle spectrum, and outcomes (JSON)](evidence/dust-flight/flight.json)

## Baseline and result

A symmetric [0.50 g flight profile](flight-acceleration.md) over 4.37 light-years starts and ends at rest, without a coast. Peak speed is 0.883c; braking begins at 2.69 onboard years. The nominal profile ends at 5.38 onboard years (7.28 years in the departure frame). The simulation samples every **three onboard months** plus departure, the quarter-distance points, brake onset and the nominal end. This is a trajectory, not a forecast that Orion completes it.

Use uniform 0.20 hydrogen nuclei/cm³ and a **1% dust-to-gas mass ratio** as deliberately illustrative inputs, with 1.4 proton masses of gas per H nucleus including a rough helium correction. The ideal Ø8.2 m nose disk (52.81 m²) only supplies a reference swept area. Combine neutral and ionized hydrogen in the total incoming H column; there is no charged fraction or coil deflection in this run.

| Quantity | At brake onset | At nominal end |
|---|---:|---:|
| Onboard time | 2.69 yr | 5.38 yr |
| Path covered | 2.185 ly | 4.370 ly |
| Incoming H column | 4.13 × 10¹⁷ cm⁻² | 8.27 × 10¹⁷ cm⁻² |
| Swept dust, reference disk | 5.1 mg | 10.2 mg |
| Incoming gas kinetic energy | 4.91 × 10¹¹ J/m² | 9.81 × 10¹¹ J/m² |
| Incoming dust kinetic energy | 4.91 × 10⁹ J/m² | 9.81 × 10⁹ J/m² |

These energies are measured in the ship frame at encounter and summed over the route; they are **not deposited heat, ablation, impact counts, or crew dose**. At peak speed the incoming kinetic energy is about **1.06 GeV per hydrogen nucleus**; the instantaneous incident bulk fluxes are about **26.7 kW/m² for gas** and **267 W/m² for dust** before any material interaction. About 43% of the H column is above 600 MeV in the assumed uniform medium. The source JSON bins incoming H separately from the bulk gas energy, and does not model an alpha spectrum or galactic or stellar radiation.

**75% of the incident energy falls in the middle half of the distance** (1.97–3.41 years onboard). Brake onset is the peak, not a quiet interval. With nose-forward braking, the reference flow still comes from the nose. A conventional instantaneous 180° flip puts the nominal **second half of the incident-energy integral on the aft-facing side per unit projected area**. The flip row is an attitude sensitivity, not a fitted aft area or survivable maneuver; it excludes the broadside transient and does not specify how nose-forward braking works.

## Compare profiles at the same dust column

![Stacked incident dust energy by acceleration, coast and braking, on one scale](evidence/dust-profiles/Orion-Dust-Profile-Comparison.svg)

Four profiles cross the same medium and sweep the same ~10.2 mg through the same reference disk. The ship clock can be shorter while each encounter is more energetic. Values below are incident kinetic energy, not deposited heat; phases in the chart are rounded independently.

| Acceleration / braking | Onboard years | Peak H energy | Peak dust flux | Total incident dust energy |
|---|---:|---:|---:|---:|
| 0.50 / 0.50 g | 5.377 | 1,058 MeV | 267 W/m² | 9.81 GJ/m² |
| Planned 0.50 / 0.25 g | 6.743 | 705 MeV | 136 W/m² | 6.54 GJ/m² |
| Capped 0.60 / 0.60 g | 4.846 | 1,214 MeV | 337 W/m² | 11.75 GJ/m² |
| Capped 1.00 / 1.00 g | 3.754 | 1,214 MeV | 337 W/m² | 16.06 GJ/m² |

- **1.00 g:** 9.60 GJ/m² lands during coast (59.8% of the total). A flip after coast puts 3.23 GJ/m² on the aft-facing reference area; a flip before coast puts 12.83 GJ/m² there. Nose-forward braking leaves the axial exposure at the nose. These instantaneous-flip cases omit the turn and differ in attitude only.
- **Planned weaker brake:** total energy falls by one-third, but the longer brake phase still receives 4.36 GJ/m², versus 4.91 at the nominal 0.50 g. This is the [planned early switch](flight-acceleration.md#reduced-braking-capacity), not the midpoint failure scenario.
- **Spectrum:** the capped profiles encounter H at 1,214.27 MeV during coast. The whole coast column occupies the same half-open 1,200–1,250 MeV bin. Including the powered segments, 5.50% (0.60 g) and 43.30% (1.00 g) of total H are at or above 1,200 MeV. The comparison keeps an explicit overflow bin and checks that every phase's spectrum recovers its column.

Run [the profile comparison](../tools/compare_dust_profiles.py) from the repository root:

```sh
python3 tools/compare_dust_profiles.py > /tmp/orion-dust-profiles.json
```

The JSON contains three-onboard-month snapshots, exact phase boundary snapshots, instantaneous reference flux, integrated phase energies and H spectra, and the two idealized aft assignments. The existing Run 01 Blender animation and its wear driver are unchanged. Use absolute flux or cumulative energy on a common scale for a future side-by-side animation; none of these quantities establishes material wear, crew dose, or arrival.

## What was calculated

For an interval ds of the path in the ambient rest frame, the column addition is n_H ds and the incoming dust mass per area is rho_d ds. The kinetic energy per unit encountered mass is (gamma−1)c². For the symmetric flight gamma−1 = a min(s,D−s)/c², so the exact distance integral is triangular; this gives the central-half result in a uniform medium. For instantaneous incident flux in ship time use ds/dτ = c sqrt(gamma²−1). Neither the location of clouds nor the large-grain tail is known at this fidelity. Setting density to 0.05 or 1.0 instead scales column, mass and incident energy to 0.25× or 5× without changing the assumed kinematics. These are scenario multipliers, not a measured confidence interval.

[Hoang et al.](https://arxiv.org/abs/1608.05284) distinguish dust erosion and gas interaction and provide a literature benchmark at 0.2c; the published erosion depth is not extrapolated to 0.883c here. The Blender scene animates a **procedural wear illustration** driven by relative cumulative dust energy, preserving the underlying hull and camera. Its spots, depth and color are art direction. No lost hardware or crater size is inferred. Frames 1/121/241 show the three stages; the animation is set up, with only the three stills rendered. The original hero scene is unchanged.

See the [equal-column patch sensitivity](dust-patch-exposure.md) for a matched fore/aft comparison and face-specific incident spectra.

## Hull arrival and ten-person crew

Physical hull arrival, dose, dose equivalent and crew survival remain null in the data. A real outcome model needs route column and grain-size distributions, empirical or modeled material loss and penetration, a transport calculation for transmitted primaries and secondaries through geometry into occupied compartments, and dose-rate and occupancy history. See [NASA's description of space-radiation dose and secondary production](https://ntrs.nasa.gov/api/citations/20230015089/downloads/GCR%20Simulator%20v14a.pdf#page=3). Treat pressure or thermal failure as shared events, not ten independent coin flips. Calibrate those hazards before claiming survival odds.

There is a separate **fiction-only** switch. The default Poisson example assumes one rare encounter on average per disk per trip and returns a seeded event list; the resulting 63.2% is the chance of any toy encounter, not of penetration or a casualty. To storyboard a shared incident leaving 3 of 10 people, give an *assumed* per-encounter chance q and a fixed story outcome: P(any trigger) = 1 − exp(−mean × q). For mean=1 and q=0.1 this gives 9.5% for the scripted loss, leaving the actual crew outcome null. No probability in this example is inferred from Orion's materials or biology.

## Reproduce

Run from the repo root with Python, Blender 4.3 and Pillow. Use the same saved film scene; the render tool writes a separate review scene. Set `ORION_FONT_DIR` if DejaVu Sans is installed elsewhere.

```sh
python tools/simulate_dust_flight.py /tmp/orion-dust-flight
blender -b models/exterior/Orion-Exterior.blend -t 8 --python-exit-code 1 \
  --python tools/render_dust_flight.py -- /tmp/orion-dust-flight
python tools/assemble_dust_flight.py /tmp/orion-dust-flight

# Fiction only, not a crew-risk estimate
python tools/simulate_dust_flight.py /tmp/orion-story --story-hit-prob .1 --story-survivors 3
```

**Next:** run the route-derived incident spectrum through one fixed nose material stack and collect downstream particle and energy bins, starting from the [existing transport reference](r1-material-transport.md). In parallel compare passage through quiet medium versus a dense segment at peak speed, and keep an explicit large-grain probability branch. Only then link the exterior state and compartment survival calculation rather than painting assumed losses on the ship.
