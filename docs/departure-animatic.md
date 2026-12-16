# Orion: Departure animatic

[Watch or download the 20-second MP4](../references/Orion-Departure-Animatic.mp4). Silent camera and edit test, 960 × 540 at 24 fps.

| Time | Picture | What it tests |
|---|---|---|
| 00–05 s | Orion above the Earth's limb, before the departure burn | Scale and orientation. Uses the earlier orbital exterior as stand-in, not the latest engineering silhouette. No launch from the surface. |
| 05–09 s | Direct view through the forward pressure window | The centerline leads to the back of the nose shield. This obstruction is intentional. |
| 09–13 s | Port window at Earth orbit | Establishes where Earth is without an external camera. The Earth plate and two quick interior frames are Blender renders; the interior is a previs set. |
| 13–20 s | A clean nose optical feed years later; acceleration compressed in time, then coast at 0.50c | Same camera and focal length. Stars move via the [aberration map](cruise-and-aberration.md), not a zoom or light streaks. The pattern holds when thrust shuts off. |

**Thermal continuity for the next cut:** the Earth opening stays pre-burn. Do not imply full 20 K magnet operation in the parking shot. Show a separate standby/cooldown and commissioning state before powered departure; actual startup demand and timing remain open. See the [parking thermal check](r1-system-check.md#parking-and-coil-commissioning-are-different-states).

## Why an external camera

A forward window behind the shield gives a useful local view including the back of the shield, but it does not see along the trajectory. Reserve a **replaceable optical head near the rim** for short unobstructed forward looks and a separate redundant view from another position. Keep the primary absorber continuous; do not make a hole in it just to make the frame pretty. Shutters, dust exposure, placement and occlusion still need an engineering check. The feed in this cut is a story and framing test, not a demonstration that an exposed camera survives cruise.

Keep the port window as a visual beat about leaving Earth. Use the optical feed to show the relativistic sky, and the direct forward view to show the price of protecting the ship. Next film assets: the current exterior in the orbital lighting setup, a coherent cabin with all views in the same model, a working exterior feed as a screen in that room, and a real departure maneuver rather than the pre-burn orbit shot. No final interior or propulsion plume is implied.

## Reproduce with the orbital source assets

The archived low-Earth-orbit Blender scene (packed Earth textures) and its orbital preview MP4 are inputs, not committed geometry in the engineering baseline. Use Blender 4.3, Python with Pillow and NumPy, DejaVu Sans, and FFmpeg:

```sh
out=/tmp/orion-animatic
mkdir -p "$out"
blender -b Orion-Orbit-LEO.blend --python-exit-code 1 --python tools/render_departure_elements.py -- "$out" earth
blender -b Orion-Orbit-LEO.blend --python-exit-code 1 --python tools/render_departure_elements.py -- "$out" shield
blender -b --factory-startup --python-exit-code 1 --python tools/render_departure_elements.py -- "$out" cabin
python3 tools/assemble_departure_animatic.py "$out" Orion-Orbit-LEO.mp4
```

The scripts do not change the source scene.
