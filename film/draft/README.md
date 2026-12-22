# Grey draft

Twelve rough shots across six scenes, for judging story, camera and timing. Needs Blender 5.2, FFmpeg and Python 3 with Pillow.

```sh
python3 film/draft/make.py --stills     # Two frames per shot, for a quick look
python3 film/draft/make.py              # Video. Unchanged shots are skipped
python3 film/draft/make.py 2 5b         # Only scene 2 and shot 5B
python3 film/draft/make.py --keep-ship  # Ignore newer changes to the ship
```

Results land in `renders/draft/`: `Orion-draft.mp4`, `sheet.png`, `stills.png` and an editable Blender file per shot in `scenes/`. Those files are overwritten on each rebuild. Lasting changes to cameras and timing belong in [scenes.py](scenes.py).

## When the ship changes

Save the ship to `models/current/Orion.blend` and run the command again. The script copies that file, reduces it to nine grey parts, measures them and rerenders the shots that show the ship. Shield size, length and brake outlet positions follow the model. Mission acceleration, cruise speed and distance come from `ship_model.json`.

- Renamed or reorganised collections stop the build and name the missing part. Update `PARTS` in [ship.py](ship.py).
- Cameras are placed for a ship about 115 m long. A large change in length needs new framing.
- Experimental windings, camera heads and crew decks are left out.

## Placeholders

The plumes mark thrust and do not predict what the exhaust looks like. The flight deck is a simple set, separate from the D1 model. Planet positions in scene 3 are illustrative. The heading assumes Alpha Centauri, based on the 4.37 light-year distance. The escape path in 2B includes Earth's gravity only.
