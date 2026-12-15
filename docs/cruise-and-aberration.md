# Orion: cruise at 0.50c and the view from the cabin

**Baseline proper acceleration is 0.10 g for both powered legs.** The visual and mission reference is cruise at **0.50c**. Acceleration and speed are independent: the former changes the forces, the latter changes the appearance of the sky. The cruise reference is not a permanent design speed limit, nor does the choice of baseline acceleration close the heat, mass, protection or habitat budgets.

## Flight reference

Assume a straight 4.37 light-year leg, departure and arrival at rest in one inertial frame, equal proper acceleration in magnitude during the two burns, and no maneuver time. When the ship reaches 0.50c, cut thrust and coast; then brake to rest. Compare with a 0.50 g development case capped at exactly the same speed:

| Proper acceleration during burns | Distance at 0.50c | Crew time: accelerate / coast / brake | Total onboard | Total in departure frame | Incoming dust energy |
|---|---:|---:|---:|---:|---:|
| **0.10 g baseline** | **1.373 ly** | **5.321 / 2.378 / 5.321 yr** | **13.02 yr** | **13.93 yr** | **1.77 GJ/m²** |
| 0.50 g comparison | 3.771 ly | 1.064 / 6.531 / 1.064 yr | 8.66 yr | 9.78 yr | 2.51 GJ/m² |

See the [coast equations and uniform dust assumptions](design-gates.md#compare-duty-cycles-before-selecting-the-habitat). Incoming energy is not absorbed heat, damage or dose. In the baseline, the two burns cover 1.499 ly each. The 0.10 g no-coast case already in the comparison is different: it reaches 0.578c and takes 12.78 years onboard. At 0.10 g, a round pair of 0.50c burns needs about 3.00 ly before there is room for a coast; each extra light-year at 0.50c adds 2.00 departure-frame years and 1.73 onboard years. See the [capped baseline load inputs](capped-baseline-loads.md) for updated incident exposure, heat and stowage comparisons.

## First sky test: aberration only

![The same synthetic star field at rest, 0.10c and 0.50c. At 0.50c, a circle of sources that was 90 degrees from forward appears 60 degrees from forward.](cruise-aberration.svg)

The nose camera uses a fixed 180° equidistant fisheye in every panel. The amber circle marks the same rest-frame 90° directions, not an overlay that changes the field of view. There is no color shift or brightness boost in this comparison. With angles measured **toward the source** from the velocity vector, the transformation is `cos θ_obs = (cos θ_rest + β)/(1 + β cos θ_rest)`. The inverse for an environment sampling shader is `cos θ_rest = (cos θ_obs − β)/(1 − β cos θ_obs)`; azimuth about the velocity axis stays fixed.

| Speed | A source initially 90° from forward appears at | Forward frequency multiplier |
|---|---:|---:|
| Rest | 90.0° | 1.000× |
| 0.10c | 84.3° | 1.106× |
| 0.50c | 60.0° | 1.732× |

At 0.10c the change is already about 6° for a side source, but it can be hard to notice in a dark starfield without comparison. At 0.50c the compression is conspicuous in a broad view with landmarks. Doppler and beaming are separate effects; real color needs a spectral assumption, not a blanket blue grade. See [Müller, Grottel and Weiskopf on relativistic rendering](https://pubmed.ncbi.nlm.nih.gov/20975164/).

**Film test:** lock the cabin camera and add a broad, identifiable band of background light or a named asterism. Remap the exterior sky in the ship camera, not the nearby cabin geometry. Keep aberration visible during cruise: it depends on velocity, not thrust. Add spectral shift and exposure separately after testing the sky match, and use velocity rather than the direction of the nose if depicting a flip. This is a geometric preview, not a Blender scene or simulated spectrum.

### Locked-window test for the first Blender shot

Set a rectilinear camera at **90° horizontal field of view**, fixed on the ship's forward direction. Put two recognizable sky markers at **±60°** from forward on the horizontal center plane in the source sky. Both are offscreen at rest. They enter at **0.32038c** (3.217 onboard years into the baseline burn) and reach **±36.87°** at 0.50c, or normalized horizontal positions **0.125 and 0.875** with 0 at the left edge. They hold through coast despite thrust shutting off, then move back out as the ship slows.

Use the same window and an opaque foreground mullion as fixed references. Use a full-sky or overscan asset: the frame edge at 0.50c samples a source direction **71.31°** from forward, outside the rest-frame crop. Use velocity in camera coordinates for the warp, not the hull axis during a flip. This is a regression specification, not a rendered shot.
