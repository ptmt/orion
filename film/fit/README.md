# Orion · Cut 26 · A07

[Earth sequence](../../references/Orion-assembly-v26.mp4) · [Film](../../references/Orion-voyage-v26.mp4) · [Nine shots](../../renders/voyage26/hangar.png) · [Edit](../../renders/voyage26/Orion.edl) · [Camera sources](../../renders/voyage26/sources.csv)

Mara waves at the end of a ground test. Much later, the same recording plays by the bed in cabin 02. The opening lasts 556 frames at 24 fps. Cut 26 runs for 8,092 frames with 114 shots. It carries forward the [Cut 25](../cast/README.md) picture and stereo mix from the wave onward, including the orbital tank installation. The existing 115 m ship and 19.5 m shield remain the flight reference.

| First frame, zero based | Image and sound |
| --- | --- |
| 0 | Morning light crosses the face-up shield. Workers stand outside the footprint. A hoist motor accelerates. |
| 84 | The spreader identifies A07. Its four pads carry one sector. |
| 128 | The exposed carrier and the installed neighbours show where the plate belongs. |
| 182 | A07 comes level with A06. The hoist slows to a stop. The empty bore remains visible. |
| 228 | Time cut past tool change and initial thread engagement. One turn advances the M30 fastener 3.5 mm. The socket withdraws. |
| 312 | A second setup begins. The optical tracker pitches up. |
| 356 | The full disk stands in a saddle with rear restraints. Reference targets surround the rim. |
| 432 | The survey console identifies the fitted sector, its transport unit and its orbital destination. |
| 504 | Mara waves. The next cut goes to the orbital yard. |

## Why two orientations?

The ground test checks whether the parts meet. With distributed supports under the carrier, gravity keeps a seated sector against its mounting face. The hoist approaches along the surface normal. On a vertical carrier, a loose sector would need a separate restraint to keep it from sliding. The four rings in the [original hall](../cinema/factory.py) contain 8, 16, 24 and 32 plates. The lifting frame travels 1.76 m over the same A07 footprint used for the [detailed joint](../emergency/sector.py).

The vertical shot gives the team a second direction of loading for a survey. It reduces the component of weight normal to the disk, while introducing other loads at the rim and supports. The principle has an analogue in [NASA's study of gravity distortion in thin mirrors](https://ntrs.nasa.gov/api/citations/20080039426/downloads/20080039426.pdf). [Webb's integration team](https://www.nasa.gov/universe/nasa-webb-telescope-mirrors-installed-with-robotic-arm-precision/) used controlled lowering and laser measurements. These precedents inform the staging. The hardware, support spacing and test results are fictional.

The 19.5 m circle covers about 299 m². Its mass, stiffness, transport envelope and launch vehicle remain open. The film assumes that the flight sectors and carrier travel in parts for assembly in Earth orbit, a use case for [in-space assembly](https://www.nasa.gov/mission/on-orbit-servicing-assembly-and-manufacturing-2-osam-2/). Turnover, disassembly, packing, launch and orbital shield installation happen off screen. The panel bore, backing pads, pickup feet and instruments are visual models. The shots establish neither a qualified lift nor zero-gravity alignment. A real design would require a load model, measured deflection, a turnover fixture and verification after reassembly.

## Rebuild

Use the local archive with the saved Cut 11 and 25 sets, linked ship, Cut 24 PCM mix and all Cut 25 reels. Run Blender 5.2 with Cycles and Metal, FFmpeg and Python with Pillow. Each camera set renders at 1920 × 800. Render one set at a time to keep GPU memory available. Existing frame files are reused. Move the affected sequence aside before revising a shot.

```sh
run_orion_blender() {
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 "$@"
}
run_orion_blender renders/voyage25/shield.blend -P film/fit/hangar.py -- --keep
run_orion_blender renders/voyage11/sector.blend -P film/fit/hangar.py -- --keep
run_orion_blender renders/voyage25/wave.blend -P film/fit/hangar.py -- --keep
run_orion_blender -P film/fit/check.py
python3 film/fit/cut26.py
ORION_TEST_BLEND=renders/voyage26/table.blend node --test .air/apps/orion-pipeline/server.test.mjs
```

Append `--proof 18 106 151 185 223` to the first camera command to check the table on CPU. Use `python3 film/fit/cut26.py --excerpt` to assemble only the opening. The complete conform checks decoded frame counts, chapter timing, shot motion, the excerpt and the retained footage at proxy resolution. Orion Player groups the film and opening under V00 and the three Blender sets under V01. Keep the [existing map credits](../departure/README.md) with the film.
