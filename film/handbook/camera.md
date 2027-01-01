# Camera work in a cramped compartment

[Handbook](README.md) · [Lighting](lighting.md) · [Editing](editing.md)

**First decide who the camera stays close to.** A camera beside the rung makes us feel the strain of hanging on. A camera near the ceiling shows us there’s nobody close enough to help. Both can cover the same second. Cut between them when the question on the viewer’s mind changes.

## Inside the cockpit on *First Man*

In [Moon Walk: First Man](https://theasc.com/article/moon-walk-first-man/) in *American Cinematographer*, Linus Sandgren describes shooting the flight sequences. For the X-15, the crew built a full-scale cockpit on a motion platform in front of an LED screen. The actor could play through a long stretch of the flight with the camera right beside him. A change of film format between the spacecraft interior and the lunar surface gave extra weight to the first step on the Moon.

**In Blender**, keep the walls, handrails, and doorframes in the rough scene. Play the entire movement from one position a camera could physically occupy. If something blocks the action, decide whether it’s worth making the audience wait for the reveal. Only then add a second camera. Orion is under steady thrust, so there’s no reason to copy the vibration of a test aircraft.

## Three ways to reveal a detail

1. **Let something move out of the way.** In the *Staging in ‘Scope* section of [Bordwell’s analysis](https://www.davidbordwell.net/blog/2023/12/04/die-hard-revived-an-entry-revisited/), a character moves aside to reveal the floor indicator in an elevator. The staging does all the work. At D4, Yan’s forearm could drop to reveal the lit strip while the camera stays still. First check how much of the panel her arm covers from that angle.
2. **Rack focus.** If the silhouettes of the near and far details are already distinct, hold focus on the first until the action finishes, then shift to the second. At B1, try leading the eye from the nearest bend in the tube to its attachment point. If the bend hides the entire fitting, move the camera sideways. A focus pull can’t reveal a hidden surface.
3. **Move the camera.** During a tracking shot, a nearby post and a distant berth appear to move at different speeds. Zooming from a fixed position won’t produce that parallax. Jared Gardner’s [Cinematography II](https://ohiostate.pressbooks.pub/introfilm/chapter/cinematography-ii/) illustrates camera movement and changes in focal length. See the [previous chapter](https://ohiostate.pressbooks.pub/introfilm/chapter/cinematography-i/) for framing.

## V11 camera setups

These settings come from the [descent](../emergency/descent.py), [button press](../emergency/call.py), [pause](../emergency/hold.py), and [med bay](../emergency/ward.py) scenes. Frame numbers are local to each Blender scene and include both endpoints. The effect of a given focal length depends on sensor size, camera position, and framing.

| Shot | Frames | Lens and aperture | What to watch for |
|---|---:|---|---|
| `landing` | 72–135 | 23 mm, f/3.5 | From overhead, can we still tell which way Yan steps off the ladder? |
| `door` | 136–190 | 22 mm, f/2.4 | The camera drops from 1.55 to 1.12 m. When can we see the way beyond the threshold? |
| `bracing` | 1–25 | 29 mm, f/3.8 | Yan and the station share the frame. How much farther does she have to reach? |
| `press` | 26–56 | 40 mm, f/6.3 | Can we see both the fingers making contact and the strip changing above them? |
| `slip` | 57–108 | 28 mm, f/3.8 | The camera starts 46 cm above the deck. Which arm takes her weight? |
| `latched` | 1–27 | 45 mm, f/3.8 | We return to a familiar object. What’s changed now that the hand is gone? |
| `berths` | 1–82 | 10.2 mm, f/5 | In the wide shot of all four berths, do we have time to find B1 at lower left? |
| `lineB1` | 217–263 | 44 mm, f/4 | Can we trace the line from the pump to Mara? |

## A test at the threshold

The [camera rig](../emergency/set11.py) sets the camera’s position, aim point, and focus point independently at each key pose. That lets us test a single choice without rebuilding the scene.

- **A.** Keep the existing `door` move. Mark the first moment you recognize the room.
- **B.** Keep the camera positions and focus from A. Adjust only the tilt near the end so that the edge of a berth comes into view sooner. Compare frames 136, 156, and 190, then watch the entire move at normal speed.
- **Choosing a take.** If B reveals the med bay sooner but loses the sensation of tipping over, keep the move from A and try lighting the end of the berth. If the route is clear in both, keep the steadier one.

Inspect the full frame in the draft render. Even with a clear line of sight down the center, the doorframe can still clip the edge of the shot.
