# Orion: fore brake frame routing

![Blender view of the proposed outboard load route and cutaway showing the rejected direct line](evidence/fore-brake-frame/Orion-Fore-Brake-Frame.webp)

**Keep the brake outlets at x = 2.25 m, but rotate the pairs 15° around the ship.** Keep the aft part of the path outside the secondary shield reserve and reach the fore rails from the outboard side. The exterior scene is unchanged. This is a geometric envelope, not a designed thrust frame.

## Corrected clearance check

The [original Blender fit](brake-fit.md) evaluated only mesh objects. Here the archive's visible curves, surfaces, and text are also converted to evaluated triangles before testing. The 45°/225° and 135°/315° housings overlap their common load rails, which are curves in the film model. Their plume envelopes still clear. Rotating both pairs to **30°/210° and 120°/300°** clears the four housing proxies and guarded plume envelopes against all 583 evaluated objects. All 3,201 aperture rays per outlet are intercepted by the nose absorber in the same 0°/1° sample. The four-outlet arrangement is a packaging study, not verified independent propulsion.

## Two routes to the fore rails

- **Reject the straight line.** The line from the rear of each proxy housing to the x = 11.6 m rail entrance crosses the secondary shield reserve. Do not rely on a new hole in that shield or attach the thrust structure to the removable nose sectors.
- **Carry the staged path as an envelope.** A radius-80 mm geometry probe moves inboard just behind the housing, follows the existing clear middle route, then swings around the reserved secondary shield at radius 2.65 m. It returns to the matching fore longeron at x = 13.00 m. Each segment has no detected clash except the intended last-segment contact with its rail. This is not a continuous clearance guarantee, and the 80 mm is an envelope radius, not a wall thickness or a claim that one bent tube can carry the load.

At 0.50 g on **one balanced pair**, each mount transmits 2.45 kN/t aft and 1.72 kN/t inward, normalized by instantaneous whole-ship mass. Transferring that force to the proposed local rail point has an equivalent moment of about **12.8 kN·m/t per mount** (moment of the thrust force about the rail point). Opposite outlets cancel the transverse force and global moment for the balanced case, not these local reactions. Use a braced pickup across frame nodes, not a pin at x = 13.00 m. A real joint needs a finite contact area, bending and buckling checks, and a path through the interrupted cabin rails. No verified thrust transfer or one-outlet dynamics are implied.

[Full geometry flags and forces](evidence/fore-brake-frame/frame-fit.json).

## Reproduce

```sh
out=/tmp/orion-fore-brake-frame
blender -b models/exterior/Orion-Exterior.blend -t 6 --python-exit-code 1 \
  --python tools/render_brake_frame.py -- "$out"
repo="$PWD"
(cd "$out" && python3 "$repo/tools/assemble_brake_frame.py")
```

The check uses the complete evaluated scene. Only the cutaway render hides equipment; the script never saves over the source Blender file.
