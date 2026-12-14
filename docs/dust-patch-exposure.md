# Orion: a dust patch before or after braking

![Matched profiles allocate the same whole-route dust column differently to the fore and aft faces](evidence/dust-patches/Orion-Aft-Exposure.svg)

[Quarterly and patch-edge samples](evidence/dust-patches/patches.csv) · [Fore/aft exposure, flux inputs, and energy bins](evidence/dust-patches/patches.json) · [Uniform reference and Blender timeline](dust-flight.md)

The paired runs use the same 0.50 g, 4.37 light-year flight as Run 01. Replace the uniform 0.20 H nuclei/cm³ by 0.40 through 20% of the route and 0.15 elsewhere; keep the dust/gas ratio at 1%. Place the synthetic patch at 30–50% of distance, then at 50–70%. Both give the same total H column and about **10.2 mg** through the same reference disk as the uniform case. The patch crosses either 2.14–2.69 or 2.69–3.23 years onboard, depending on the case. Its placement near peak speed, rather than its total column, gives about **15% more total incident energy** than uniform density.

## If the ship flips at midpoint

| Route | Incoming dust energy, fore | Incoming dust energy, aft | Aft share of dust energy | Aft share of incoming H above 600 MeV |
|---|---:|---:|---:|---:|
| Uniform | 4.91 GJ/m² | 4.91 GJ/m² | 50.0% | 50.0% |
| Patch before braking | 7.61 GJ/m² | 3.68 GJ/m² | 32.6% | 28.3% |
| Patch after braking | 3.68 GJ/m² | 7.61 GJ/m² | 67.4% | 71.7% |

The two patched runs have the same **11.28 GJ/m²** whole-route incoming dust energy, to rounding. Putting the patch on the braking leg more than doubles the aft value. The high-energy column share counts incident H nuclei, not their deposited energy. The script integrates each section analytically with the Run 01 speed profile, and records the patch edges explicitly as well as regular onboard samples. The attached spectra give integrated counts in incident energy bins per square metre; neutral and ionized populations are not split.

For the nose-forward braking placeholder, all ideal axial incidence stays fore in both cases. This does not establish a propulsion mode. Likewise a flip does not establish an aft shield: the comparison uses equal projected reference area and omits actual aft geometry, transient broadside incidence, material response, engine interactions, transmitted particles and crew dose. No arrival or survival probability follows from it. The original film scene and uniform Blender timeline are unchanged.

## Reproduce

```sh
python tools/simulate_dust_patches.py /tmp/orion-dust-patches
python tools/assemble_dust_patches.py /tmp/orion-dust-patches
```

The geometry decision is still open. Use the paired fore/aft spectra as inputs to a finite stack comparison; keep the aft view and materials schematic until a viable protection and propulsion layout is selected.
