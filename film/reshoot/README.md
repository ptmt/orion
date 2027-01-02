# Orion · Cut 24

[Film](../../references/Orion-voyage-v24.mp4) · [Light by deck](../../renders/voyage24/interiors.png) · [Shot board](../../renders/voyage24/boards.jpg) · [Source frames](../../renders/voyage24/sources.csv) · [Edit](../../renders/voyage24/Orion.edl)

Cut 24 keeps the 108 cuts, 24 fps timing and 48 kHz stereo mix of [Cut 23](../weight/README.md). The camera returns to the [furnished habitat](../living/README.md) for all 55 onboard shots, including instrument inserts and both halves of Mara's awakening. These occupy 3,003 of 7,766 frames. The other 53 shots come straight from the encoded master. They include the lunar station, the external scouts, trajectories and full-screen graphics.

| Playback | Replaced frames, end excluded | Light and blocking |
| --- | --- | --- |
| [Departure](../../references/Orion-launch-v24.mp4) | 806–1,142 and 1,190–1,310 | Cool return from the Earth display crosses the warm desk lamps. Keep the faces readable in profile and leave the far wall in shadow. The outside engine view interrupts the run. The camera check retains its AR overlay. |
| [Lunar watch](../../references/Orion-watch-v24.mp4) | 1,896–2,148 | A separate two-seat nadir station has matching ribbed panels, upholstery, a shielded lamp and an ash lip. The lunar reflection dies away as the view passes into shadow. The wall lamps stay on. |
| [Six decks and rescue](../../references/Orion-incident-v24.mp4) | 5,246–7,444 | The orbit in the exercise room is a recording. The galley lights pick out the planted wall. Cabin 02 has a bedside player on a short stand. After the trip, warm guide lights and cool spill from the shaft separate the climber from the rails. Bedside pools return on the emergency circuit. |
| [Cutoff](../../references/Orion-cutoff-v24.mp4) | 7,537–7,634 | Three moving displays illuminate a recessed console. A warmer reflection along the lower edge reveals the switch guards. The centre screen uses the existing English flight display with its baked vessel. |

## Staging and limitations

The [departure](departure.py) uses the Living set, the original crew actions and the [prop motion](../weight/drop.py). The [medical stages](sets.py) bring D4 into the local frame of the actors, door and panel, with D2 six metres above it for the shaft angles. The nadir station, the macro eye and the cutoff console remain separate close-up sets. D4 keeps its water jacket and bed layout. The changes there are primarily material, exposure and lighting.

The [offline character unit](rooms.py) uses the same architecture via a [mesh export](../gamma/three/export.py) and a [Three.js lighting pass](rooms.js). It preserves the original performances, monitor inserts and surveillance viewpoints. Materials and light falloff approximate the Cycles look. The two renderers differ in hair, skin, reflections and shadow softness. Illumination is staged for the camera and has no photometric certification. See the [design study](../living/README.md) for human factors, attribution and assumptions.

## Rebuild

Run from the repository root with Blender 5.2, Chrome, Playwright, Python with Pillow, FFmpeg and ffprobe. Use the local production archive. It includes the Living blend, the saved sets in the SHOTS list, the Three.js build and recorded wave frames, three console movies, the Cut 22 AR anchor and the Cut 23 film and mix. Movie and render outputs live outside Git. Keep the previous cuts intact.

```sh
run_orion_blender() {
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 "$@"
}
SET=renders/living/Orion-Living.blend
run_orion_blender "$SET" -P film/gamma/three/export.py -- --living
python3 film/reshoot/rooms.py --proof
run_orion_blender "$SET" -P film/reshoot/departure.py -- --proof
run_orion_blender -P film/reshoot/sets.py -- --proof
python3 film/reshoot/rooms.py
run_orion_blender "$SET" -P film/reshoot/departure.py -- --render
run_orion_blender renders/voyage24/gravity.blend -P film/weight/check.py
run_orion_blender -P film/reshoot/sets.py --
python3 film/reshoot/cut24.py
python3 film/reshoot/lighting.py
ORION_TEST_BLEND=renders/voyage24/gravity.blend node --test .air/apps/orion-pipeline/server.test.mjs
```

Append `--cpu` to the two Blender camera scripts on systems without Metal. The camera scripts resume missing frames. Start with a fresh output directory when changing an existing shot. The WebGL camera records 1,440 × 600. Cycles uses 960 × 400 and 1,200 × 500 with Lanczos enlargement for the master. The conform restores clocks, recorder marks, the delayed wake title, the operator display and the fade into cutoff. It checks every shot for motion, compares decoded luminance previews with Cut 23, checks chapter boundaries and verifies the four excerpts against the master. In Orion Player open **Orion · 3D → V00** for the edit or **V04** for the room panoramas.
