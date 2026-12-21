# Cosmic rays and crew protection

**Keep the D4 water shelter. Prioritize protection where the crew spends the most time.** Use D4 for sleep when practical, retain both plugs and investigate placing already-budgeted water and polyethylene supplies around occupied work areas. Verify mass distribution, access and minimum coverage as supplies run down. A storm shelter only protects its occupants while they are inside. For example, spending eight hours a day behind a wall that halves a steady exposure would reduce daily exposure by one sixth if the other 16 hours were unchanged.

The forward ion deflector addresses a different problem. Galactic nuclei arrive from many directions with a range of energies. The following two calculations test different parts of a proposed defense. Neither supplies a mission dose.

## Three groups of superconducting coils

The [habitat windings](habitat-magnets.md) surround the barrel and both ends. The table shows weighted primary entry rates relative to leaving the same windings unpowered. An entry means a particle reached the habitat cylinder. Uncertainties are one paired sampling standard error in percentage points.

| Incident kinetic energy in interstellar frame | 5 MA-turn per loop | 15 MA-turn per loop |
|---|---:|---:|
| Proton, 1 GeV | 93.8 ± 2.0% | 74.3 ± 2.3% |
| Helium-4, 1 GeV/nucleon | 102.7 ± 1.9% | 86.4 ± 2.2% |
| Iron-56, 1 GeV/nucleon | 101.8 ± 1.8% | 88.7 ± 2.2% |
| Proton, 10 GeV | 99.6 ± 1.2% | 100.7 ± 1.8% |

At triple current the 1 GeV proton trial prevented 642 crossings and introduced 271 new ones before weighting. Focusing matters. At 10 GeV neither setting demonstrated protection. The stronger system would need to contain about 37.9 GJ and an ideal peak magnetic pressure near 215 MPa. Both scale with current squared. A room-temperature superconductor would still require supports and a safe means of disposing of that energy. No mass or flight feasibility is assumed for the stronger installation.

The [sampler](../tools/cosmic_rays.py) draws 16,384 directions per species isotropically in the interstellar frame. It boosts each four-momentum along +X into the 0.50c ship frame and samples a uniform impact disk of radius 32 m perpendicular to that new direction. In units with c = 1, axial momentum becomes γ(pₓ + βE). The flux weight is |p′|/|p| from invariance of d³p/E and the incident speed factor. Each setting uses the same rays. The standard error uses paired residuals w(H_on − ratio × H_off), where H is the entry indicator. The [raw counts](evidence/mission/cosmic-rays.json) are unweighted.

Repeating the traces with the maximum step reduced from 12 to 6 cm changed the eight entry ratios by at most 0.22 percentage points ([fine-step results](evidence/mission/cosmic-rays-fine.json)). This tests numerical sensitivity only.

The finite-segment tracer terminates a track on winding contact. A winding hit can generate secondary radiation, as discussed in [NASA's active shielding study](https://ntrs.nasa.gov/citations/20250005979). Neutral particles receive no deflection. The trial omits the nose field and scattering in the ship. It uses discrete energies without any assumed abundance. The interstellar source is idealized and the magnetic field outside the launch sphere is omitted.

## Heavy ions through the shelter

Mean energy deposited in the tissue block per incoming ion, in MeV ± one sampling standard error. Compare each species down its column. The final column counts secondary neutrons in the iron runs.

| Layers in cm, space to crew | Helium-4 | Iron-56 | Neutrons per iron ion |
|---|---:|---:|---:|
| Bare target | 173.7 ± 2.3 | 18785 ± 158 | 0.00 ± 0.00 |
| 20 water | 168.0 ± 2.7 | 11704 ± 202 | 11.31 ± 0.24 |
| 20 polyethylene | 174.1 ± 2.7 | 11778 ± 197 | 11.68 ± 0.23 |
| 20 glycerol | 171.2 ± 2.7 | 7604 ± 110 | 14.20 ± 0.26 |
| 1 Al + 20 water + 2 polyethylene | 167.8 ± 2.7 | 8404 ± 124 | 12.54 ± 0.24 |
| 0.5 tungsten + 14.5 water + 5 polyethylene | 167.7 ± 2.7 | 7839 ± 100 | 11.50 ± 0.25 |

For iron, water reduced absorbed energy by 38% against the bare control. The aluminum, water and polyethylene stack reduced it by 55%, and glycerol by 60%. The helium results showed little separation. The glycerol and tungsten iron scores were close relative to their uncertainties, while more secondary neutrons reached the target behind glycerol. The bare control has no upstream wall to generate incoming neutrons. Counts alone give no neutron dose.

Keep the layered stack as a candidate where 3 cm of additional depth is available. Compare glycerol where space is tighter. Both increase installed mass over water, and these trials do not isolate composition at equal mass. See the [mass and flight trade](shield-layers.md#installation-and-flight).

The [Geant4 runs](evidence/mission/cosmic-ions.json) use the [D4 slab and tissue geometry](shield-layers.md#transport-and-normalization), QGSP_BIC_HP and 1,500 normally incident fully stripped ions per case. Kinetic energy here is **1 GeV per nucleon in the ship frame**. Scores include deposited energy from descendants. A neutron count records distinct secondary tracks entering the front face per incident ion. Model uncertainty, especially heavy-ion fragmentation, requires independent benchmarks. Changes in absorbed energy do not establish changes in biological injury.

For the next calculation, transport the actual energies, directions and fragments emerging from the fields, windings, tanks, plugs and hull into anatomical phantoms. Weight the resulting organ exposures by crew schedule and flight phase. Multiplying the two tables would mix different incident fields and ignore secondaries.

## Biological protection

Orion assumes a **fictional universal cell therapy** that cures all cancers and repairs radiation injury. Its separate objectives are to clear malignancies and restore injured tissues, including marrow, blood vessels, eyes and neural tissue. This is a story premise alongside [room-temperature superconductivity](roadmap.md#technologies-to-be-invented).

Present-day [T-cell therapies](https://www.cancer.gov/about-cancer/treatment/types/immunotherapy/t-cell-transfer-therapy) treat particular cancers and can have serious side effects. [NASA identifies additional radiation risks](https://www.nasa.gov/reference/risk-of-radiation-induced-cancers/) involving cognition, the cardiovascular system and eyes. Curing cancer alone would leave these concerns open.

| Medical scenario | Mission decision |
|---|---|
| Available throughout | Maintain individual dosimetry and record organ function, acute injury and delayed disease separately. Account for treatment burden and recovery time. |
| Temporary outage | Preserve independent monitoring and shelter access. Check whether crew can operate the ship throughout the interruption, including during braking. |
| Permanent loss | Rely on physical protection alone. Record any dependence on therapy as an unresolved mission risk. |

Successful repair also gives the crew temporary tolerance to more intense radiation. The [D4 medical study](medical-support.md) assumes a 24-hour benefit and at least 72 hours between completed cycles. If everyone loses consciousness, indoor robots retrieve all four people and initiate repair at their berths. The trial budgets mass and power and compares outages. The size of the tolerance increase and clinical outcomes remain unspecified.

A treatment cannot undo the energy already deposited or protect avionics. All three scenarios retain the same [physical exposure budget](crew-radiation.md). The present model cannot verify a safe 13-year voyage.

## Reproduce

From the repository root, use a C++17 compiler and the [Geant4 Python environment](shield-layers.md#reproduction).

```sh
out=$(mktemp -d)
c++ -std=c++17 -O3 tools/trace_habitat.cpp -o "$out/trace"
python3 tools/cosmic_rays.py "$out/trace" > "$out/cosmic-rays.json"
python3 tools/cosmic_rays.py "$out/trace" 0.06 > "$out/fine.json"
for stack in bare water poly glycerol extra tungsten; do
    python3 tools/transport_layers.py "$stack" 1500 "$out/$stack.json" --ions
done
python3 - "$out" <<'PY'
import json, sys
from pathlib import Path
out = Path(sys.argv[1])
data = {name: json.loads((out / (name + ".json")).read_text())
        for name in "bare water poly glycerol extra tungsten".split()}
(out / "cosmic-ions.json").write_text(json.dumps(data, indent=2) + "\n")
PY
```
