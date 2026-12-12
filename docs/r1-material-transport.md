# R1.6: from first contact to particle transport

R1.5 stopped tuning the current in the previous geometry. This iteration runs two independent checks: exporting particle entries from Blender and simulating a published graphite target. This is **not an end-to-end Orion simulation**: geometric contacts do not yet initiate cascades in spacecraft components.

## Blender: matched entries with field on and with a control

Each layout repeats the 6,000 charged entries of the broad R1.2 grid. Each entry is traced twice, with the original field and with zero current. Instead of substituting the neutral control coordinates, the same particle species goes through the solver with zero current. IDs match across runs and layouts and include the coil pair, speed, species, nominal current and initial ray. The ID is a pairing key, not a physical flux weight. Nominal and applied currents are recorded separately. Several nominal assignments reduce to the same straight control ray; do not treat them as independent measurements.

The `orion.first_contact.v1` schema stores position (m), total particle kinetic energy (MeV), last-step chord direction, triangle normal and index, the absolute cosine of the angle to the normal, the part tag and outcome. Misses have no contact fields. The direction is not the continuous tangent; the index applies only to the same scene revision and geometry build. Through-crossings, side exits and unresolved rays are not absorption. The model does not infer a material, thickness or dose from a Blender object name.

| Layout | Mode | Nose | Magnets / trusses | Direct crossings | Median angle at nose |
|---|---|---:|---:|---:|---:|
| Spaced | Field off | 4080 | 480 | 0 | 17.8° |
| Spaced | Original field | 3900 | 284 | 29 | 24.1° |
| Compact | Field off | 4080 | 480 | 0 | 17.8° |
| Compact | Original field | 3859 | 257 | 36 | 24.3° |

Across all 24,000 rows, outcomes, part tags and rounded coordinates match R1.2. The control was compared with the straight He0 rays. Halving the near step changed neither outcome nor part for 422 spaced and 430 compact entries, covering all direct crossings. The median angular change for matched contacts with the field on is about 0.04°, with a maximum of 2.25°. Preserve that uncertainty for grazing hits rather than assigning a precise material path from one angle.

[Spaced check](evidence/r16/spaced.json) · [compact check](evidence/r16/compact.json) · [three paired entries and outcomes](evidence/r16/paired-example.jsonl).

### Blender render: one entry, two outcomes

![Orion render: He⁺ with and without the field](evidence/r16/orion-r16-pair.webp)

Compact layout, He⁺ at 0.9c, pair A, original setting of 30 MA·turns. With the field off, the path ends on a feed line to block C. With the field on, it crosses the x = 22 m plane inside the 3 m radius. Both panels use the same camera. The line and endpoint marker are schematic. This is a selected diagnostic case, not an average field effect or a cascade model. The geometry is taken from R0 with the compact spacing of R1.2.

```sh
blender -b models/shield-r0/Orion-Shield-R0.blend -t 4 --python-exit-code 1 \
  -P tools/render_r16.py -- docs/evidence/r16/paired-example.jsonl runs-r16/render
# Python with Pillow and the DejaVu Sans font:
python tools/render_r16.py --assemble runs-r16/render
```

### Reproduce (Blender 4.3.2)

```sh
mkdir -p runs-r16
run() {
  OPENBLAS_NUM_THREADS=1 blender -b models/shield-r0/Orion-Shield-R0.blend \
    -t 1 --python-exit-code 1 -P tools/export_r16.py -- "$@"
}
for lo in spaced compact; do
  run --layout "$lo" --output "runs-r16/$lo.jsonl" || exit 1
  python tools/check_r16.py "runs-r16/$lo.jsonl" "runs-r12/$lo-base.csv" \
    --make-subset "runs-r16/$lo-subset.json" || exit 1
  run --layout "$lo" --step .125 --subset "runs-r16/$lo-subset.json" \
    --output "runs-r16/$lo-half.jsonl" || exit 1
  python tools/check_r16.py "runs-r16/$lo.jsonl" "runs-r12/$lo-base.csv" \
    --half "runs-r16/$lo-half.jsonl" || exit 1
done
```

See [R1.2](r1-layout-comparison.md) for the baseline CSV files.

## Geant4: graphite cylinder benchmark

[Meier et al., LA-11518](https://www.osti.gov/servlets/purl/6455417#page=1) used 113 MeV protons and a carbon cylinder of radius 3.65 cm, length 5.83 cm and mass 394.8 g. [EXFOR C0171011](https://github.com/IAEA-NDS/exfor_master/blob/327f66310fb1f52c45d1cc4314ac718cfea33da4/exforall/C01/C0171.x4) lists 293 differential neutron-yield points at 7.5°, 30°, 60° and 150°, in particles per primary proton, MeV and steradian. These measure neutrons, **not** heating or proton escape.

The target dimensions and mass imply 1.618 g/cm³. The published [G4-Med setup](https://pmc.ncbi.nlm.nih.gov/articles/PMC8054528/) uses 1.867 g/cm³ for the same dimensions, equivalent to about 456 g. Both densities were tested. Neither is assumed erroneous, and density was not tuned to fit the curve. Axial areal density is 10.88 g/cm² in the denser case and 9.43 g/cm² in the lighter case. The [G4-Med description](https://twiki.cern.ch/twiki/bin/view/Geant4/NeutronYieldTest) specifies a uniform parallel monoenergetic beam covering the target disk. A pencil beam on the axis checks sensitivity. The experimental spatial profile was not reconstructed.

Geant4 11.4.p01 uses the stock `QGSP_BIC_HP` list through geant4-pybind 0.1.3, a cylinder surrounded by vacuum, and 150,000 histories per variant. The stock [`QGSP_BIC_HP` list in Geant4 11.4.p01](https://github.com/Geant4/geant4/blob/v11.4.1/source/physics_lists/lists/src/QGSP_BIC_HP.cc#L65) already includes `G4EmStandardPhysics_option4`, as used by G4-Med. For a comparison with [`QGSP_BERT_HP`](https://github.com/Geant4/geant4/blob/v11.4.1/source/physics_lists/lists/src/QGSP_BERT_HP.cc#L77), explicitly match and record the EM setting; that list uses a different default. Even with matched EM, this compares physics lists, not only the cascades. Each particle is counted once at first exit. “Back face” means the downstream end cap and excludes side exits.

| Density, g/cm³ | Beam profile | Primary protons through back face | Energy in cylinder, MeV/proton | Neutrons through all surfaces, particles/proton |
|---:|---|---:|---:|---:|
| 1.867 | Disk | 6.92% | 106.58 | 0.0609 |
| 1.618 | Disk | 84.53% | 77.73 | 0.0598 |
| 1.618 | Pencil | 87.96% | 79.43 | 0.0607 |

The model gives **nearly the same total neutron yield but sharply different primary-proton transmission**. This is not a measured transmission result; it is a sensitivity check on modeled areal density. Energy deposited in the cylinder is not the heat load of Orion's layered structure.

Spectra use ±3° angular bands with solid-angle and energy-bin-width normalization. EXFOR gives thick-target bin centers but not their boundaries or covariances. For a preliminary comparison, integrate a linear interpolation of the published centers only over the data range. This neither reconstructs experimental bins nor tests statistical agreement. For example, at 30° and 10–20 MeV, the 1.618 g/cm³ disk-beam case gives **1.55×** the comparable EXFOR estimate. At the backward angle of 150°, counts are much lower; a zero error estimate in an empty bin does not make the upper bound zero. This is not validation.

[Graphite 1.867 (disk)](evidence/r16/graphite-g4med.json) · [1.618 (disk)](evidence/r16/graphite-sample.json) · [1.618 (pencil)](evidence/r16/graphite-pencil.json) · [comparison with EXFOR](evidence/r16/benchmark-comparison.json).

### Reproduce (Python 3.12)

```sh
python -m pip install geant4-pybind==0.1.3
# The first import needs the official Geant4 data sets.
mkdir -p runs-r16
curl -fsSL 'https://raw.githubusercontent.com/IAEA-NDS/exfor_master/327f66310fb1f52c45d1cc4314ac718cfea33da4/exforall/C01/C0171.x4' \
  -o runs-r16/C0171.x4
g4() {
  python tools/benchmark_graphite_r16.py --events 150000 "$@"
}
g4 --density g4med --beam disk --seed 94811 --output runs-r16/graphite-g4med.json
g4 --density sample --beam disk --seed 94812 --output runs-r16/graphite-sample.json
g4 --density sample --beam pencil --seed 94813 --output runs-r16/graphite-pencil.json
python tools/compare_graphite_r16.py runs-r16/C0171.x4 runs-r16/graphite-*.json
```

**Next.** Clarify measurement bin boundaries, detector geometry and target properties; check a second hadronic model. Then set ranges of areal density for candidate materials in the nose and equipment. Use matched entries and measure not just the cascade behind an individual part, but also what reaches the protected plane. Do not extrapolate 113 MeV results to protons and helium nuclei at 0.5c or 0.9c without a separate check.
