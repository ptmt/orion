# People and moving cameras

[Watch the cut](../../references/Orion-cinema.mp4) · [Factory](factory.py) · [Orbit and flight](space.py) · [Crew](people.py)

Three shots at 24 fps in the finish of the assembly shot [`seat`](../assembly/README.md): path traced, weathered surfaces, film grade. They follow the [original animatic](../draft/README.md) and are not in the opening cut yet.

| Shot | Story beat | Seconds | Action and camera |
|---|---|---:|---|
| `shield` | 3A | 9 | Mara waves with both arms in front of the shield. The camera comes down from crane height until the shield no longer fits. Thirteen workers walk, inspect and watch. |
| `rigger` | 3E | 7 | A suited rigger on tank 5 signals tank 6 in. The camera pulls out over the rigger's shoulder and focus moves to the tank. A second rigger works by the weld. |
| `burn` | 2D | 8 | Along the glowing radiators and tanks, then out to the whole ship. |

Run from the repository root with Blender 5.2 and FFmpeg. Output goes to `renders/cinema/`.

```sh
B=${B:-blender}
for shot in shield rigger burn; do
  "$B" -b --factory-startup --python-exit-code 1 -P film/cinema/render.py -- $shot --width 1280 --samples 32 --save
  "$B" -b --factory-startup --python-exit-code 1 -P film/assembly/grade.py -- renders/cinema/$shot/frames renders/cinema/$shot/graded
  ffmpeg -y -framerate 24 -i renders/cinema/$shot/graded/%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p renders/cinema/Orion-$shot.mp4
done
printf "file 'Orion-%s.mp4'\n" shield rigger burn > renders/cinema/cut.txt
ffmpeg -y -f concat -safe 0 -i renders/cinema/cut.txt -c copy -movflags +faststart references/Orion-cinema.mp4
```

Finished frames are skipped, so a stopped render can be continued. Delete `frames/` after changing a scene. Use `--frames 1 100` for stills. With 24 GB of memory run `shield` and `rigger` one after the other.

The crew uses [Mara's body and rig](../performance/README.md#character-asset) with different clothes and sizes, so faces repeat up close. The hall, suits, foot restraints, hull lamps, star field and radiator colour are film dressing and are not in the engineering model. In `rigger` the sleeve named `Partner` is hidden because it flares white between the tanks.

## Rigger · still study

[View the 65 mm close-up](../../references/Orion-rigger.png) · [Blender script](rigger_still.py) · [Suit geometry and materials](eva.py)

This single frame looks past a service rail at the rigger signalling to the tank handlers. Focus sits on the visor. The suit fittings, pose, dock light and camera belong to this study only.

The sleeve and glove meshes follow the joint positions at build time. Their folds are modelled for this pose. Rebuild the still after changing the arm pose in the script. The animated `rigger` shot continues to use the original suit.

Run from the repository root with Blender 5.2. [get_maps.sh](../get_maps.sh) fetches the Earth day and cloud maps by [Solar System Scope](https://www.solarsystemscope.com/textures/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The shader adjusts colour and brightness and adds procedural cloud detail.

```sh
blender -b --factory-startup --python-exit-code 1 -P film/cinema/rigger_still.py -- --preview --width 960 --samples 12
blender -b --factory-startup --python-exit-code 1 -P film/cinema/rigger_still.py
```

The preview writes only `preview.png`. The full render writes a packed Blender scene, an AgX PNG and a scene-linear half-float EXR under `renders/cinema/rigger-still/`. Both images include the compositor glow. The default is 2880 × 1200 at 128 Cycles samples.

## Rigger · video tests

[ImageGen prompt](rigger/img2img-prompt.txt) · [Motion prompt](rigger/prompt.txt) · [Revised hand and camera for the assembly cut](../berth/prompts/03/)

The original tests use local `references/Orion-rigger.png` and `references/Orion-rigger-photo.png`. [trial.py](rigger/trial.py) compares Kling and MiniMax on the Blender frame. [photo.py](rigger/photo.py) reads the earlier MiniMax record and uses the same settings on the ImageGen version. Both require `--submit` for paid generation. Job records and clips stay in `renders/restyle/rigger`. Retrieve queued clips with `python3 film/restyle.py --resume` followed by the corresponding record path.

Run `python3 film/cinema/rigger/compare.py` for the two models or add `--photo` for the two MiniMax inputs. These local comparisons use FFmpeg, Pillow and macOS Arial fonts.
