# Orion exterior photography

Use Blender Cycles for exterior photography. Run `python3 film/exteriors/build.py` from the repository root for both picture edits. The build uses the staged Blender scenes from the preceding cuts, the linked Orion library, the two 8K Earth maps, the lunar plates and EXRs, Python with Pillow, FFmpeg and ffprobe. Blender 5.2 supplies the Python interpreter with OpenImageIO. Set BLENDER and BLENDER_PYTHON for a nonstandard installation.

[Settings](exposure.py) · [Shot assignments](sets.py) · [Scout animation](scouts.py) · [Camera checks](check_sets.py) · [Release assembly](finish_cut.py)

## Photography

Expose 3,840 × 1,600 at 24 fps with a centered 180° shutter (1/48 s), native Cycles motion blur and at least eight samples per pixel. Keep lossless PNGs until the edit downsamples to 1,920 × 800. The three lunar telescope composites integrate eight time samples over the same shutter using the original station plates and daylight EXRs. The engine exhaust, camera displays and chapter captions are separate finishing passes.

The seven outbound shots use the launch vehicle from Cut 21, the insulation from the assembly yard and the capture rig from the return sequence. The Earth surface, clouds and atmospheric shell share the ship's sun direction. The scout cameras follow the earlier Outbound framing and timing. Three.js remains available for interactive previews and historical comparisons. The release builder has no browser dependency.

To preview a camera, run this from the repository root on macOS and substitute the shot and frame numbers as needed.

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P film/exteriors/scouts.py -- unlock --proof 25 64
```

Proofs in renders/exteriors/proofs use half resolution and four samples. The release never reads this folder.

## Editing

Register new ship photography in SETS or SCOUTS. Keep the three lunar composites in LUNAR and other shots in RETAINED. An unassigned shot stops the build. Verify the source ranges and cameras when the edit changes. Run the release pass on newly staged scenes before reusing them in another master. Use renders/exteriors/reels/clean for subsequent edits without chapter captions.

The work directory is renders/exteriors. Reuse an interrupted batch by rerunning the build. The builder renders one set at a time. It exports a silent [29-second scout review](../../references/Orion-outbound-cycles-180.mp4) before developing the remaining sets.

The long and short versions have different cut points. Each uses its own chapters and stereo track. The release files are [Cut 28](../../references/Orion-voyage-v28-180.mp4) and [Ambient](../../references/Orion-voyage-v28-ambient-180.mp4). The source lists are in renders/exteriors/v28 and renders/exteriors/v28-ambient.

## Four Aboard

After building the clean reels and the original Cut 29, run `python3 film/exteriors/four_aboard.py` for the separate [Cut 29 release](../../references/Orion-voyage-v29-180.mp4). This uses the Cut 29 edit, chapter markers, English audio and selectable captions. The new exteriors retain the 180° source shutter. On the 22 retimed exteriors the editor blends adjacent source frames at the positions recorded in renders/voyage29/conform.json. This can soften fast motion. See renders/exteriors/v29/sources.csv for the per-shot timing mode.

[Escort comparison](../../references/Orion-escort-180-renderers.mp4) shows the archived Three.js exposure above the Cycles shot. Both run at 24 fps with the same shutter.
