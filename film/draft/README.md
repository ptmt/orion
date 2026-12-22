# Orion opening · Two taps

[Watch the cut](../../references/Orion-opening.mp4) · [Screenplay](../../plot/screenplay.md) · [Continuity](../../plot/README.md)

22 shots, 2:51. Russian intertitles and dialogue subtitles, synthetic guide sound, no recorded voices. The four sequences are rescue and replay, the first meal, the Earth flashback and a departure recording played at the bedside.

Run from the repository root with Blender 5.2, Python 3.11+, Pillow, FFmpeg and either the macOS system fonts or DejaVu Sans and DejaVu Sans Mono. Set `B` to the Blender executable if needed.

```sh
sh film/get_maps.sh                     # Optional Earth textures for the reference look
python3 film/draft/make.py --stills     # Two frames per shot
python3 film/draft/make.py              # Render changed shots and assemble
python3 film/draft/make.py 2 4d         # Just the meal sequence and the laser insert
python3 film/draft/make.py --keep-ship  # Reuse an existing snapshot
```

Look in `renders/draft/` for `Orion-draft.mp4`, `sheet.png`, `stills.png`, `sound.wav` and the editable Blender files in `scenes/`. A partial render only assembles a movie once all shots are current at the same frame rate. The default 12 fps blocking is encoded at 24 fps. Copy a reviewed cut to `references/Orion-opening.mp4` to update the linked preview.

- [cut.py](cut.py) sets shot order, target and story dates. It reads flight inputs from [ship_model.json](../../ship_model.json).
- [interior.py](interior.py) stages the shared breakfast and its ceiling-camera reverse angle, recovery, meal and jump. The interiors are blocking sets with local +Z toward the bow. Their layouts simplify the [deck study](../../docs/deck-briefs.md).
- [scenes.py](scenes.py) handles the rest of the cameras and action. The side view uses a fixed synthetic sky, with ten intervals in rapidity. It omits spectral and brightness effects.
- [finish.py](finish.py) adds displays, subtitles and sound at assembly time. Run the normal build again after changing it. The two metal taps recur in 1A, 1E and 4G.
- [ship.py](ship.py) reduces a snapshot of [Orion.blend](../../models/current/Orion.blend) to nine parts. Update `PARTS` if collections change. The 115 m framing omits experimental windings, camera heads and internal decks. Radiator colour, plumes, laser pulses, scales in the intercept insert and planet alignment are illustrative. The escape shot includes Earth gravity alone.

The reference uses the Earth day map from [Solar System Scope](https://www.solarsystemscope.com/textures/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), lit and projected on a sphere. Without the map the script uses a blue sphere.
