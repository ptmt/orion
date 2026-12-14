# Orion: hot-wing shadow and sky view

![End-on Blender mesh projections for the current wings, larger nose disk, inward wings and fixed cant](evidence/hot-wing-shadow/Orion-Shadow-Review.svg)

The film exterior is unchanged. This check compares the existing hot-wing assembly against three layout hypotheses, all at the same **1° geometric test angle**. It preserves the 22 panel dimensions and includes backing seams, headers and standoffs. For the inward and canted variants, the truss-side mount endpoints stay fixed while the wing-side endpoints move with the plates. The replacement standoffs are round blockout envelopes; no fit or strength is implied.

## Geometric shadow

Project each evaluated vertex to the ideal solid nose disk at x = 0. For a fixed azimuth use (y + x tan(α) cos(φ), z + x tan(α) sin(φ)); for any azimuth the largest attainable radius is hypot(y,z) + x tan(α). The table shows the remaining radius. Positive numbers mean the tested hot-wing vertices are within that disk projection. The diagram shows convex visual envelopes per wing, not their filled area.

| Hot-wing layout | Ideal disk | +Y across wings | +Z normal to original plates | Worst azimuth | Direct sky, both faces |
|---|---:|---:|---:|---:|---:|
| Current | 8.20 m | −0.493 m | +0.278 m | −0.493 m | 90.5% |
| Larger disk, unchanged wings | 9.39 m | +0.102 m | +0.873 m | +0.102 m | 90.5% |
| Move both wings inward 0.65 m | 8.20 m | +0.157 m | +0.902 m | +0.157 m | 84.6% |
| Fixed ±85° cant around panel centerlines | 8.20 m | +0.193 m | +0.687 m | +0.165 m | 75.5% |

The larger disk includes a nominal 0.10 m test allowance beyond the zero-clearance diameter from the [aft transfer study](aft-transfer.md). It adds about 31% projected disk area versus Ø8.20 m. This is not a mass estimate or an attitude requirement.

**The flanges are a separate problem.** The eight imported R0 flange meshes, drawn in violet, already project beyond the unmodified disk on-axis. The most outboard vertex is about 6.36 m from the axis, still outside a 4.695 m-radius trial disk. These are legacy geometry envelopes, not proof of an exposure rate. Do not select a larger disk as a whole-ship protection solution from the hot-wing rows.

## Direct sky check

For each candidate, cast rays against the same render-visible Blender mesh/curve geometry, replacing the hot assemblies with the candidate meshes and adding the candidate ideal disk at x = 0. Use a matched stratified grid over both broad faces of each plate and a deterministic cosine-weighted hemisphere, 8 × 8 launch positions and 64 directions per face (180,224 rays per variant). The coarser 6 × 6, 48-direction check differs by less than 0.3 percentage points on each face. This is a geometric fraction directed to open sky, not a closed thermal balance. No material temperatures, reflections, heat exchange between surfaces, plume, or fluid limits have been modeled.

Canted outer faces still see about 100% direct sky, but inner faces fall to about 51.0%. The unchanged wings have 89.3% and 91.8% on their two respective sides; inward wings have 83.5% and 85.6%. Keeping plate area does not keep direct cooling. Also, none of these numbers tests shielding against neutral dust, ions, or secondary particles. Off-axis nose-first flight and a broadside braking flip are different cases.

**Working choice:** keep the larger disk as a hot-wing comparison reference, not a film change: it keeps the direct-sky fraction in this test. If the film nose diameter is fixed, test the inward layout before canting. Before choosing either, check clashes, mounts and net hot-loop rejection, then resolve the flange envelopes and run actual transport with identical field-off/on apertures. The screen and the radiator attitude during braking remain open.

## Reproduce

From the repository root with Blender 4.3 and Python:

```sh
blender -b models/exterior/Orion-Exterior.blend --python-exit-code 1 \
  --python tools/check_shadow_variants.py -- /tmp/orion-shadow
python tools/assemble_shadow_review.py /tmp/orion-shadow
```

The Blender command does not save to the source file.
