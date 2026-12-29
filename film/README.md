# Orion · From assembly to 0.50c

[Watch cut 6](../references/Orion-voyage-v6.mp4) · [Outbound](../references/Orion-outbound.mp4) · [Lunar flyby](../references/Orion-lunar-v6.mp4) · [Shot board](../renders/voyage6/boards.jpg) · [Edit archive](../renders/voyage6/Orion-edit-v6.zip) · [Rebuild and 30-minute plan](outbound/README.md)

Cut 6 runs 4 min 22 s. At 00:29.7 the lunar telescope catches a glint off the hull. At 00:35.3 two scouts leave their cradles. After Orion deflects a meteoroid, both scouts return behind the bow shield at 02:07.3. The ship crosses the heliopause with the pair secured for reuse on final approach. Open **Orion · 3D → V00** in Orion Player for the three cuts. V03 and V03A–D contain the lunar and outbound takes.

## Previous cut

[Watch the fifth 3D cut](../references/Orion-voyage-v5.mp4) · [Incident only](../references/Orion-incident-v5.mp4) · [Face comparison](../renders/voyage5/Orion-portraits.mp4) · [Close-ups](../renders/voyage5/coverage.jpg) · [Shot board](../renders/voyage5/boards.jpg) · [Cameras, edit and rebuild](voyage/README.md) · [Incident notes](../plot/incident.md)

The film runs 2 min 19 s at 24 fps. Li Yan descends three decks as the crew lose consciousness one by one after a gamma flash. Intensive cell therapy takes weeks. In Orion Player, choose **Orion · 3D** to compare the clean camera takes or watch earlier edits.

# Orion Player in Air

Use **Find Action → Orion Player** to watch a shot in its own window, or **Orion Player во вкладке** to keep it in an editor tab. You can also run `air-ide app open orion-player main` or `air-ide app open orion-player tab`. On first use, approve the [player app](../.air/apps/orion-player.yaml) in the Air banner. It uses the same Node.js 18+ server and WebGL 2 viewer as Orion Pipeline.

The player opens the [bundled 1B transfer](../.air/apps/orion-player/1b.gz) at frame one. This five-second 3D preview works on a clean checkout without Blender or FFmpeg. Use **Пуск** to play, **−1** and **+1** to step, and **1×** to cycle between full, half and quarter speed. Switch to **Свободная камера** to orbit, pan and zoom. With the viewport focused, Space toggles playback and the arrow keys step through frames.

The library lists shots with local media. Select a shot and choose a take below the viewer. **Встроенная сцена** is a snapshot. Click **3D Blender** for the current local scene, or select a frame sequence or movie for rendered playback. The graph and job records remain in Orion Pipeline.

# Orion Pipeline in Air

Open the project in Air and run `air-ide app open orion-pipeline`. Approve the local Node.js server in the tool window on first use. The [project app](../.air/apps/orion-pipeline.yaml) needs Node.js 18 or later. Install FFmpeg and ffprobe for silent playback of rendered PNG sequences and MP4 previews.

For interactive 3D, install Blender 5.2 in `/Applications/Blender.app` or put `blender` on your PATH. Choose a shot with a local Blender file, such as **1B** after building the [opening](draft/README.md). Click **▷ 3D** on its Blender row. Use **Пуск** or the frame slider to inspect the animation. Switch to **Свободная камера** to orbit by dragging, zoom with the wheel and pan with the right mouse button. **Камера Blender** restores the shot framing. **Развернуть** enlarges the player. Esc returns to the graph.

On demand, [the exporter](../.air/apps/orion-pipeline/export_scene.py) runs Blender in the background with automatic scripts and online access disabled. It bakes animation to a temporary GLB and samples the shot camera at each frame. The bundled Three.js player needs WebGL 2 and uses preview lighting without textures. Inspect final materials and effects in the rendered frames. The server keeps the last compressed preview in memory until you load another file, modify the shot file or restart it. For changes to linked assets alone, restart with `air-ide app restart orion-pipeline`. The current limits are 3,600 frames, 128 MiB of GLB and three minutes per export.

Select a sequence, a shot and then a take. The graph reads the opening cut, the optional Gamma animatic, the performance studies and the assembly and lunar renders. It refreshes on demand and every 30 seconds while visible and paused. The team shares the app. Each checkout shows its own media and job records under `renders/`, which Git ignores.

The app never submits jobs. A JSON record with a `request_id` means a request was submitted. A nonempty output file with the same stem means a local result exists. A missing file alone cannot distinguish a running request from a failed job or a pending download. The graph does not track creative approval.

Gamma uses the default shot order in `orion-gamma/page.html` and zero-based frame positions. Edits made in the animatic window stay in that window. For each shot, use a folder such as `renders/gamma/G05/` with an optional `start.png`, `detail1.json` and `detail1.png` for detail work, and `take1.json` and `take1.mp4` for animation. Check the shot IDs again if the default cut changes.

Run `node --test .air/apps/orion-pipeline/server.test.mjs` from the repository root to test the app without Air or local renders. Set `ORION_TEST_BLEND=renders/draft/scenes/1b.blend` for the optional Blender integration test.

# Shared ship model

Edit [models/current/Orion.blend](../models/current/Orion.blend) and save it. Blender reads the changes when you open a film scene or start a fresh background render. Keep the relative paths between the scene and the master intact.

The [loader](ship_library.py) links the seven hull collections and always includes `Trial   Habitat windings` with the habitat. The yard, flight shots, animatic and live console plan share the same mesh data. A shield on a factory jig uses only its own section. The cameras, animation controls, local finish materials and set dressing belong to the shots. Keep collection names and object identities stable. If you reorganise the hierarchy, rebuild the affected shots to assign their controls and finishes to new parts.

For two open Blender windows, start the **shot** with the [live reload script](watch_ship.py). It watches the master for this session and waits for Object Mode and an idle renderer. The master window needs no script.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" renders/stern/long/Orion-console.blend -P film/watch_ship.py
```

The [link test](check_ship_links.py) edits a temporary copy of every source mesh and checks both live reload and reopening. Supply one or more local film scenes from this checkout.

```sh
"$B" -b --factory-startup --python-exit-code 1 -P film/check_ship_links.py -- \
  renders/stern/long/Orion-stern.blend renders/stern/long/Orion-console.blend
```

After a model edit, regenerate any exported geometry, render passes, display movies and final cuts you want to update. Start a fresh render instead of resuming frames from the older model.

# Orion at 0.50c · stern

[Watch the 20 s cut](../references/Orion-cutoff.mp4) · [Exterior · 4K](../references/Orion-stern-4K.mp4) · [Bridge insert](../references/Orion-console.mp4) · [Flight display](../references/Orion-flight-display.mp4) · [Physics and render instructions](stern/README.md)

The camera moves out from behind the drive at the end of acceleration. Six seconds before cutoff, the edit switches to the [centre flight display](../renders/stern/long/insert.png) showing proton tracks and dust around the ship. The two shots share the same 20 seconds before cutoff.

# Lunar flyby

[Flight path and render instructions](lunar/README.md) · [Tracking telescope](lunar/zenith.md) · [Reverse view](lunar/crossing.md)

# Tank 06B · orbital assembly

[Watch the 30 s scene](../references/Orion-berth.mp4) · [Six frames](../renders/berth/Orion-berth.jpg) · [Edit, sound and takes](berth/README.md)

The yard, the rigger's signal and the docking of tank 06B, followed by a view of the completed ship above Earth. This is a separate study of beat 3E.

# Mara aboard Orion

[Watch the 15 s interior cut](../references/Orion-interior.mp4) · [Continuous jump](../references/Orion-ascent.mp4) · [Editable scenes and render instructions](performance/README.md)

Mara jumps from D6 to D3 and sits down at a table set for four. This character study revisits shots 2B and 2C inside the detailed deck model. The two versions of the jump use the same poses and different cameras.

# Two taps · opening animatic

[Watch the opening](../references/Orion-opening.mp4) · [Screenplay](../plot/screenplay.md) · [Rebuild the cut](draft/README.md)

The first 2:51 follow Mara from an interrupted breakfast to the first response from a second crew member. The assembly and departure scenes are memories of the flight to Alpha Centauri A. The cut uses the current 115 m ship and separate blocking sets for the crew.

# Habitat ascent

[Watch the continuous tour](../references/Orion-Habitat-Tour.mp4) · [Animated Blender scene](../models/habitat-tour/Orion-Ascent.blend) · [Camera checks](../models/habitat-tour/timeline.json)

Start at the camera repair bench, climb 15 m toward the nose and finish among three quiet desks overlooking a simulated lake. The camera looks up through each opening, with a slight side-to-side shift as the climber changes hands. The labeled MP4 includes six chapters, synthetic machinery ambience and rung contacts. The editable scene contains the camera move and landing signs. Open the **Ascent** camera and play the timeline.

| Chapter | Time | View |
|---|---:|---|
| D6 | 00:00 | Camera cartridges and optics tester beside life support |
| D5 | 00:12 | Treadmills facing simulated orbital views |
| D4 | 00:27 | Shelter berths and medical console |
| D3 | 00:47 | Galley, four-seat table and panoramic lounge window |
| D2 | 01:08 | Private cabin with a lake view above the bunk |
| D1 | 01:24 | Focus room, wired docks and covered backup terminal |

The [tour refit](shots/habitat_fit.py) adds the furniture and packs simulated views into the scene. The [camera study](../docs/cameras.md) describes the proposed live feeds and robotic maintenance.

This is a Blender Workbench motion preview under departure gravity. It follows one person’s viewpoint through the [D2–D4 detailed set](../docs/deck-briefs.md) with no visible avatar. The +Y trunk gates and matching medical plug are hidden for passage. The shaft and other plug remain in the scene. The camera path clears the visible mesh surfaces by at least 0.21 m at the sampled frames. Straight segments between samples have no detected surface crossings. Body clearance, fall protection and operating the closures still need separate tests.

### Reproduce the tour

Use Blender 5.2, Python 3 with Pillow, FFmpeg and ffprobe from the repository root. The camera script writes the scene, timeline and 2,205 frames under the output directory. Add `--preview` after the output directory for a reduced one-frame-per-second inspection using a separate scratch folder.

```sh
B=${B:-blender}
"$B" -b models/deck-briefs/Orion-D2-D4.blend --python-exit-code 1 \
  -P film/shots/habitat_tour.py -- renders/tour
python3 film/encode_tour.py renders/tour references/Orion-Habitat-Tour.mp4
```

# Flyby 04

Watch Orion pass the stationary camera · 32 seconds · 24 fps · silent

The [camera](shots/flyby_04.py) closes from 25 to 14 m laterally from the ship’s axis, then retreats to 25 m. At eight seconds the position, orientation and focus lock. Orion moves at a constant 4.875 m/s relative to the camera along the ship’s axis. The stern leaves the frame and Earth remains in view.

The commands below generate `renders/flyby4/Orion-Flyby.mp4`, a compact `references/Orion-Flyby4.mp4` and `references/Flyby4-*.jpg` stills locally.

This shot uses the same linked hull and Earth maps as Flyby 03.

## Render Flyby 04

Run from the repository root with Blender 5.2 and FFmpeg. Set `ORION_METAL=1` for Metal preview rendering on macOS. The generated scene packs the maps and includes the animated camera.

```sh
B=${B:-blender}
sh film/get_maps.sh
"$B" -b --factory-startup --python-exit-code 1 \
  -P tools/render_film.py -- flyby4 --width 2400 --samples 20 --cpu --frames 1 77 239 390 563 700 --save
"$B" -b renders/flyby4/Orion.blend --python-exit-code 1 -P film/check_pass.py
"$B" -b --factory-startup --python-exit-code 1 -P film/export_stills.py -- flyby4
"$B" -b renders/flyby4/Orion.blend --python-exit-code 1 -P film/preview.py -a
sh film/encode.sh flyby4
sh film/encode.sh flyby4 review
```

# Flyby 03

Watch the full hull pass · 26 seconds · 24 fps · silent

The [camera](shots/flyby_03.py) starts 26 m ahead of the forward screen, tracks along the habitat, crosses both banks of working fluid cells and turns back toward the radiator fins from 26 m beyond the stern. Three-second ramps ease the camera into and out of the pass. Peak speed is 7.28 m/s and peak rotation is 6.37°/s.

The commands below generate `renders/flyby3/Orion-Flyby.mp4`, a compact `references/Orion-Flyby3.mp4` and `references/Flyby3-*.jpg` stills locally.

The [shared loader](ship_library.py) links the [current 115 m ship](../models/current/Orion.blend), including its 19.5 m shield, habitat windings, 24 tanks and eight fins. Keep the model available when reopening the saved scene. Earth uses the same credited Solar System Scope maps as Flyby 02.

## Render Flyby 03

Run from the repository root with Blender 5.2 and FFmpeg. Set `ORION_METAL=1` for Metal preview rendering on macOS. The generated scene packs the maps and includes the animated camera.

```sh
B=${B:-blender}
sh film/get_maps.sh
"$B" -b --factory-startup --python-exit-code 1 \
  -P tools/render_film.py -- flyby3 --width 2400 --samples 24 --cpu --frames 1 173 312 476 624 --save
"$B" -b renders/flyby3/Orion.blend --python-exit-code 1 -P film/check_flyby.py
"$B" -b --factory-startup --python-exit-code 1 -P film/export_stills.py -- flyby3
"$B" -b renders/flyby3/Orion.blend --python-exit-code 1 -P film/preview.py -a
sh film/encode.sh flyby3
sh film/encode.sh flyby3 review
```

# Flyby 02

[Watch the 960 × 400 review clip](../references/Orion-Flyby2.mp4) · 10 seconds · 24 fps · silent

The archived clip and stills show the [70.3 m film hull](../docs/film.md). Rebuilding the shot uses the current 115 m model and an adjusted ten-second camera path at 24 fps. It tracks across the shield, holds the rim in the foreground as the crew module appears, then slows into the wide view. The camera stays ahead of the shield plane throughout.

![Frame 19. Brushed metal, graphite and locking marks](../references/Flyby2-019.jpg)

![Frame 115. Foil and feed lines at the habitat shoulder](../references/Flyby2-115.jpg)

![Frame 232. Full ship with Earth below](../references/Flyby2-232.jpg)

## Timing comparison for the archived 70.3 m hull

| Measured at 24 fps | First cut | Second cut |
|---|---:|---:|
| Duration | 5 s | 10 s |
| Peak angular speed | 42.46°/s | 16.88°/s |
| Peak horizontal travel of a visible rim point per frame | 4.23% | 1.74% |
| Camera speed at cut | 16.34 m/s | 2.24 m/s |

[Scene checks](check_flyby.py) measure the camera relative to the ship. The rim measurement projects a fixed point at (−0.38, −7.95, 1) m into the frame.

## Shot construction

- [Camera](shots/flyby_02.py) uses a fixed 34 mm lens, animated focus and a 0.42-frame shutter for motion. The stills freeze the same poses with motion blur off.
- [Surface treatment](assembly/detail.py) adds insulation seams, creases and weathering to local copies of the hull materials.
- [Earth](environments/orbit.py) uses a 6,371 km sphere, a separate cloud shell 7 km above it and a view-dependent atmospheric tint on an 80 km shell. The camera and ship stay in a local metre-scale frame at a nominal altitude of 420 km. The map rotates to suggest orbital ground motion. Lighting uses a fixed sun and broad blue fill. The atmosphere and motion are artistic approximations.
- Earth day and cloud maps by [Solar System Scope](https://www.solarsystemscope.com/textures/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The scene adjusts surface saturation and brightness and adds procedural cloud detail. Retain the credit with published renders.

## Reproduce

Run from the repository root with Blender 5.2, curl, shasum and FFmpeg. The map script downloads and verifies two 8K images in the ignored render directory. The saved Blender scene packs both textures. To use the macOS app directly, set `B=/Applications/Blender.app/Contents/MacOS/Blender`.

```sh
B=${B:-blender}
sh film/get_maps.sh
"$B" -b --factory-startup --python-exit-code 1 \
  -P tools/render_film.py -- flyby2 --width 2400 --samples 24 --cpu --frames 19 115 232 --save
"$B" -b renders/flyby2/Orion.blend --python-exit-code 1 -P film/check_flyby.py
"$B" -b --factory-startup --python-exit-code 1 -P film/export_stills.py -- flyby2
```

The check samples all camera poses and checks the closing composition. To render the lighter 1440 × 600 motion review, run the following. On a Mac with Metal, optionally set `export ORION_METAL=1` first.

```sh
"$B" -b renders/flyby2/Orion.blend --python-exit-code 1 -P film/preview.py -a
sh film/encode.sh flyby2
sh film/encode.sh flyby2 review
```

The silent H.264 preview lands at `renders/flyby2/Orion-Flyby.mp4`. The 240 PNG frames in `renders/flyby2/preview/` can be regenerated in ranges with `-s 31 -e 60 -a`. The review command exports the compact MP4 to `references/`. The packed scene, maps, PNGs and 1440 × 600 movie stay local.

To regenerate the earlier cut, substitute `flyby` for `flyby2` and use frames `17 65 120`. Omit the review command for the first cut. Both versions share the cached Earth maps in `renders/flyby/`.

# Restyling a clip

[restyle.py](restyle.py) sends 5 or 10 seconds of a movie to a model on fal and saves the result in `renders/restyle/`. It needs FFmpeg, Python 3.11+ and a `FAL_KEY` in the environment or in the ignored `.env` file at the repository root.

```sh
python3 -m pip install fal-client python-dotenv
python3 film/restyle.py references/Orion-ascent.mp4 --prompt "Photorealistic live-action film"
```

| `--model` | Endpoint |
|---|---|
| `luma` (default) | [Luma Ray 3.2](https://fal.ai/models/luma/agent/ray/v3.2/video-to-video) |
| `h3` | [MiniMax H3 Max 3D to Video](https://fal.ai/models/minimax/h3-max/3d-to-video) |
| `ltx` | [LTX 2.3 Render to Real](https://fal.ai/models/fal-ai/ltx-2.3-quality/render-to-real), 5 seconds only |
| `refs` | [H3 Max Reference to Video](https://fal.ai/models/minimax/h3-max/reference-to-video). New shot from the prompt and up to four `--images`, no source video. `--start-image` and `--end-image` pin the first and last frames |

The command prints the request and its price. Add `--submit` to upload the clip and start the paid job. If the wait is interrupted, pass the saved job record to `--resume` instead of submitting again.
