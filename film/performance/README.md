# Mara aboard Orion

[Watch the interior cut](../../references/Orion-interior.mp4) · [Watch the jump in one take](../../references/Orion-ascent.mp4) · [Galley still](../../references/Orion-interior-mess.jpg) · [Portrait](../../references/Orion-interior-Mara.jpg)

[![Mara at the table on D3](../../references/Orion-interior-mess.jpg)](../../references/Orion-interior.mp4)

The [original animatic](../draft/README.md) gives Mara a small task after the accident. She has to get breakfast. She takes a packet up the ladder, touches her cup and looks at Ilya’s empty place. The sound of the dispenser prompts the glance. Enable Russian subtitles for the two lines. There are no recorded voices.

This is a Cycles study of 2B and 2C at 960 × 400 and 24 fps. Each Blender file includes the posed character, lights, camera and the [D2–D4 deck model](../../models/deck-briefs/Orion-D2-D4.blend). Open a file in Blender 5.2 and scrub the timeline in camera view. Use Rendered shading to see the lighting and materials.

| Editable scene | Local frames | Action |
|---|---|---|
| [Ascent](../../models/performance/Mara-jump.blend) | 1–34, 35–101, 102–144 | Push off at D6, approach from above, reach the D3 rail |
| [Galley](../../models/performance/Mara-galley.blend) | 1–66, 67–102, 103–134, 135–168, 169–216 | Table, cup, glance, Ilya’s seat, reply |
| [Continuous ascent](../../models/performance/Mara-tracking.blend) | 1–144 | A second camera follows the same movement through three openings without a cut |

The edited ascent gives a better view of the ladder and fingers. The continuous version keeps the legs in frame through the push and most of the flight. Its lens widens to 7.15 mm to fit inside the 1.24 × 1.50 m opening. Expect some distortion at the edges.

## Movement and limits

- [jump.py](jump.py) reads the acceleration from [ship_model.json](../../ship_model.json). Three deck intervals give 9 m. At 0.10 g the root follows a 4.20 m/s launch and reaches the rail after 4.28 s of flight. The trunk gates and matching medical plug on the +Y side are hidden as in the habitat tour.
- [acting.py](acting.py) solves shoulder, elbow and wrist positions from hand targets. In the galley the eyes move before the head. Breathing, blinking and finger curls have separate timing. [dress.py](dress.py) adds named cups, a single serving, tray details and storage to D3.
- [check.py](check.py) samples evaluated mesh vertices at every frame against simplified ladder, table, tray and cup profiles. The nearest distances to the rail and cup are under 1 mm. The tracking camera is also checked against the three slab openings. The characters use keyed poses. Cloth dynamics, grip forces, full collision detection and dialogue lip sync remain open.
- [cutlist.py](cutlist.py) defines the eight cut points for both the Blender markers and individual clips. For a stylization test, use one silent clip at a time or the original PNGs under `renders/performance/{jump,galley,tracking}/frames/`. No generative video processing was used.

## Rebuild

Run from the repository root with Blender 5.2, Python 3.11+, FFmpeg with libx264 and ffprobe. The default device is CPU. Add `--metal` after the shot name on a compatible Mac. For a quick check, replace `--movie` with `--frames 33 126` on the galley command. The gallery stills use `--width 1536 --samples 20`.

```sh
B=${B:-blender}
deck=models/deck-briefs/Orion-D2-D4.blend
"$B" -b "$deck" --python-exit-code 1 -P film/performance/render.py -- jump --samples 8 --save --movie
"$B" -b "$deck" --python-exit-code 1 -P film/performance/render.py -- galley --samples 9 --save --movie
"$B" -b "$deck" --python-exit-code 1 -P film/performance/render.py -- jump --tracking --samples 7 --save --movie
for shot in jump galley tracking; do
  "$B" -b "renders/performance/$shot/Mara-$shot.blend" --python-exit-code 1 -P film/performance/check.py -- --publish
done
python3 film/performance/encode.py --opening --plates
python3 film/performance/encode.py --tracking
```

Omit `--publish` to validate without replacing the portable copies in `models/performance/`. The encoder writes the two linked MP4s in `references/`. The optional `--plates` flag writes eight silent clips in `renders/performance/plates/`. The optional `--opening` flag inserts the 15 s cut at 00:33 in a copy of the [animatic](../../references/Orion-opening.mp4). It replaces 11 s, moves subsequent chapters by 4 s and saves the 2:55 preview to `renders/performance/Orion-opening.mp4`.

## Character asset

[mara.json.gz](mara.json.gz) contains rest geometry, joints and skin weights derived from [MPFB data at 30c159e](https://github.com/makehumancommunity/mpfb2/tree/30c159e4632ce72a6c0c6ec9650987cf432608cc/src/mpfb/data) under the [MakeHuman asset licence, CC0](https://static.makehumancommunity.org/about/license.html). The bundled data is enough for an offline build. [mara.py](mara.py) builds the Blender armature, skin, eyes, hair and flight clothes.

To recreate the packed asset from that revision, run `python3 film/performance/pack.py /path/to/mpfb2/src/mpfb/data`. The inputs are `3dobjs/base.obj`, `targets/macrodetails/caucasian-female-young.target.gz`, `rigs/standard/rig.default.json` and `rigs/standard/weights.default.json`.
