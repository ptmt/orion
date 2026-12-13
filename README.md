# Orion

Orion is a sublight spacecraft study and a concept for a short film. The models illustrate design hypotheses; neither flight at 0.9c nor the effectiveness of the proposed shielding has been demonstrated.

![R0 nose module](models/shield-r0/Orion-Shield-R0.png)

- [R0 requirements and calculations](docs/shield-r0.md): a physical screen, a primary magnetic channel, and three candidate backup channels.
- [Editable R0 Blender scene](models/shield-r0/Orion-Shield-R0.blend).
- [R0 on-axis field data](tools/field-probe.json). The on-axis integral does not establish coverage across the aperture.
- [R1 roadmap](docs/roadmap.md): analyses to run before locking down the geometry.
- [An impact you can't see](docs/dust-study.md): a window, an instrument signal, and a panel inspection in Blender.
- [Exterior render candidate and system TODO](docs/exterior-design.md): three cameras, one editable ship, and what is not designed yet.
- [Whole spacecraft: Layout A](docs/systems-layout.md): screen shadow, radiators, and propulsion bay, with a render and Blender scene.
- [Flight profiles at 0.50–1.00 g](docs/flight-acceleration.md): travel times and axial loads over 4.37 light-years.
- [Cabin bridge sizing example](docs/cabin-bridge-sizing.md): estimated steel tube walls and mass under axial compression.
- [Coils, cryogenic power, and the 1 g load case](docs/r1-magnets-and-loads.md).
- [Cryocooler radiator dry fit](docs/cryo-fin-study.md).
- [Cryocooler radiator area trade](docs/cryo-fin-area.md).
- [Orbital reference render](references/Orion-Orbit-LEO.png): an earlier spacecraft design, not an R1 drawing.

Use English for documentation, captions, and labels on new render boards. For geometry and trajectory comparisons, keep the same camera setup where practical and report the numerical results separately.

## Reproduce the on-axis check

From the repository root, using Blender 4.3:

```sh
blender -b models/shield-r0/Orion-Shield-R0.blend -P tools/probe.py -- /tmp/orion-field-probe.json
```

The Blender file also contains a copy of the requirements. To regenerate the original R0 camera plates and the English comparison board (Pillow with DejaVu Sans):

```sh
blender -b -t 10 --python-exit-code 1 -P tools/build_r0.py
python tools/assemble_r0.py renders
```

The commands write working files to `renders/`. Large orbital scenes are not part of the repository baseline.
