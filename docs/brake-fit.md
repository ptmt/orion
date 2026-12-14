# Orion: nose braking fit on the film hull

![Matched side and fore-quarter Blender views of exposed nose outlets and a tucked rim pair](evidence/brake-fit/Orion-Braking-Fit.webp)

**Carry the diagonal rim pair into the next mock-up.** The openings sit behind the shield in the sampled directions, without cutting the absorber. The open face pair is a useful comparison: it clears the hull with straight exhaust but has no shield in front of its openings. Neither proxy is attached to a verified thrust frame.

## What fit

The check used the evaluated visible meshes in [Orion-Exterior.blend](../models/exterior/Orion-Exterior.blend) (451 mesh objects). The rim pair is placed opposite itself on the cross-section, with 35° outward cant. Its outlet centers are 3.70 m from the axis. The check uses a 0.15 m aperture radius, a 10° plume half-angle, and a deliberately generic 0.26 m radius × 0.75 m housing. These are geometry stand-ins, not sized engines. For the clearance test, a second envelope is enlarged radially by 100 mm in planes normal to the exhaust axis. This is a separate, three-dimensional check from the radial-at-fixed-x distance in the [earlier sketch](exterior-design.md#nose-forward-braking-first-clearance-check).

| Pair checked | Bare exhaust envelope | Envelope with guard | Housing |
|---|---|---|---|
| Forward-facing, ahead of the shield | Clear in test | Clear in test | Clear in test |
| Tucked at x = 2.00 m, diagonal (45°) | Clear in test | Hits rim sectors | Clear in test |
| Tucked at x = 2.25 m, diagonal (45°) | Clear in test | Clear in test | Clear in test |
| Tucked at x = 2.25 m, vertical (90°) | Clear in test | Hits leading cryostat clamps | Clear in test |
| Tucked at x = 2.50 m, horizontal (0°) | Clear in test | Clear in test | Intersects cryogenic service housings |

For each layout tested for shadow, cast upstream rays from each aperture center and 96 perimeter points, straight up the flight axis and at 1° in 32 azimuths. The absorber intercepted **3,201/3,201** per aperture for the 2.25 m diagonal pair and **0/3,201** for the front pair. This samples geometric aperture shadow only. The mesh checks used 96-sided proxy envelopes, triangle intersections and existing mesh vertices inside the proxies; a passing row is not a continuous clearance guarantee. The render makes no claim about actual flow, backflow, heat, or shielding performance.

[Fit data for all sampled placements](evidence/brake-fit/fit.json).

## What remains, in order

1. **Fore thrust pickup and engine-out case.** Show where the force enters the actual frame, without crediting removable shield sectors. Give the engine body and service lines real envelopes. Check the balanced pair, then the single-outlet force and moment separately. A shared source or feed still needs its own failure analysis. A [planned 0.25 g brake](flight-acceleration.md#reduced-braking-capacity) requires switching near the first third of the trip; the same braking capability at the nominal midpoint misses the target.
2. **Heat and protection through the maneuver.** Check actual plume and radiator geometry after the package is defined; compare against an aft shield for the flip option. Keep [incident dust](dust-flight.md) and [downstream particle transport](r1-material-transport.md#forward-graphite-control-for-the-flight-ledger) separate before assigning wear or crew risk.
3. **Lock the hero exterior after the above moves stop.** Finish the coil and radiator clearances, then rerender the approved silhouette from the front, side and aft. Keep the energy store as an unallocated story envelope until a propulsion and thermal budget exists.

## Reproduce

From the repository root, with Blender 4.3 and Pillow:

```sh
out=/tmp/orion-brake-fit
mkdir -p "$out"
blender -b models/exterior/Orion-Exterior.blend -t 4 --python-exit-code 1 \
  --python tools/check_brake_fit.py -- "$out/fit.json"
blender -b models/exterior/Orion-Exterior.blend -t 6 --python-exit-code 1 \
  --python tools/render_brake_fit.py -- "$out"
repo="$PWD"
(cd "$out" && python3 "$repo/tools/assemble_brake_fit.py")
```

The tools read the published Blender scene and do not save over it. The image is a Workbench review plate, not a replacement for the film shots.
