# Orbital assembly

[Watch the cut](../../references/Orion-assembly.mp4) · [Shot list](render.py) · [Yard and robots](yard.py)

Three five-second shots at 24 fps for the assembly beat of the [original animatic](../draft/README.md). They are not in the opening cut yet, which still uses shot 3E.

| Shot | Action |
|---|---|
| `yard` | Row of docks with ships at different stages. Tanks queue on the near side. |
| `tanks` | Two tugs ease tank 6 through the last metre into its saddles. |
| `seat` | Close, side-lit version of the same action with [weathering and plumbing](detail.py) and its own [robots, boom skin and tank numbers](closeup.py), graded by [grade.py](grade.py). Used for first and last frames. |
| `weld` | A crawler welds the outer strap. The bead cools behind the torch. |

Run from the repository root with Blender 5.2 and FFmpeg. Output goes to `renders/assembly/`.

```sh
B=${B:-blender}
for shot in yard tanks weld; do
  "$B" -b --python-exit-code 1 -P film/assembly/render.py -- $shot --save
  ffmpeg -y -framerate 24 -i renders/assembly/$shot/frames/%04d.png \
    -c:v libx264 -crf 16 -pix_fmt yuv420p renders/assembly/Orion-$shot.mp4
done
```

Add `--frames 40 110` for stills and `--traced --samples 128 --width 1920` to render them in Cycles. The ship comes from [Orion.blend](../../models/current/Orion.blend). The scaffold, saddles, straps and robots are film dressing and are not in the engineering model or its mass budget. The [current cut](../../references/Orion-assembly.mp4) predates the slower docking and new finishes. In `yard` a distant tank still brakes at 1.5 m/s², which is quick for a load this size.
