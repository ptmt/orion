# Shot study: noticing a dust impact

![Orion: window, instrument signal, and panel before and after the event](evidence/dust-study/Orion-Dust-Study.webp)

1. **Window.** The cabin is dark, with dim instruments, no visible grain, and no staged flash. The star field is illustrative, not an aberration calculation. The camera follows the Lighting V2 cockpit study, but the shot moves from Earth orbit to cruise.
2. **Instrument.** A nose sensor registers a short transient. Its location, time trace, and interface are hand-designed screen graphics with synthetic data and no physical units. The crew cannot identify the cause from a single signal.
3. **Inspection (before and after).** Blender 4.3.2, Cycles. Camera, material, exposure, and grazing light stay fixed. Only the local surface relief on a notional external inspection panel changes, between frames 1 and 2 of the inspection scene. The light reveals the mark; it does not simulate impact energy.

Preferred edit: don't show the impact. Let the signal redirect the crew's attention, and let the comparison with the reference frame establish what changed. This is a storyboard made from stills, not an edited video.

The mark's size and shape were chosen for legibility. There is no model here for material failure, impact rates, heating, magnetic performance, or crew protection. See [R1.6](r1-material-transport.md) for the engineering status.

See also the [whole-flight dust run](dust-flight.md) for staged outside views and accumulated exposure.

## Files and render replay

The [editable Blender scene](../models/dust-study/Orion-Dust-Study.blend) contains the cabin and inspection. Switch from frame 1 to 2 in the inspection scene to change the panel's shape.

```sh
blender -b models/dust-study/Orion-Dust-Study.blend -t 8 --python-exit-code 1 \
  -P tools/replay_dust_study.py -- runs-dust
python tools/assemble_dust_study.py runs-dust
```

Board assembly requires Pillow and DejaVu Sans. The telemetry is drawn in the assembly step; it is not embedded in the Blender file.
