# Orion · The Other Left

[Watch the scene](../../references/Orion-lunar-watch.mp4) · [Original take](../../renders/lunar-watch/lunar-watch.mp4)

[Scene prompt and dialogue](scene.txt) · [Anime reference sheet](../../renders/lunar-watch/sheet.png) · [Art prompt](art.txt)

Ilya tries to get out of Yan's shot before the last sunlit crater disappears from the screen. She needs him in it. The scene takes place during [the lunar pass](../lunar/zenith.md), before the scouts depart. This separate dialogue study leaves cut 6 unchanged.

## Staging

The ship flies above unlit terrain. Only high points on the sunlit side of the terminator show in the camera feed. The monitor stays powered when the last ridge drops out of view. Amber task lights keep the faces readable. The passage of the light across the monitor is staged for the conversation. The [existing flight solution](../lunar/flight.py) supplies context for the altitude and speed.

ImageGen used Yan's profile from [Through the Rail](../watch-handover/README.md) and a frame of the wider lunar pass at 1.2 seconds. The sheet supplies eight separate reference views for a single Kling 4.5 Preview draft with 14 shots and 12 short English lines.

## Local preparation

The sheet and raw render live in the ignored `renders/lunar-watch` directory. From the project root, extract the reference panels and check the request without network access.

```sh
sh film/lunar-watch/refs.sh
python3 film/watch-handover/draft.py --lunar
```

Only `--lunar --submit` sends the eight panels and prompt to fal for a paid 45-second 480p draft. Use `--lunar --resume` to finish an interrupted download of an existing job.

Run `sh film/lunar-watch/finish.sh` to prepare the viewing copy locally. The 480p preset produced a 976 × 416 widescreen image at 24 fps with stereo audio. The script trims the extra frame and audio tail to exactly 45 seconds without re-encoding either stream.

## Dialogue timing

[Silent 45-second board](../../renders/lunar-watch/dialogue-board.mp4) · [Shot overview](../../renders/lunar-watch/boards.jpg)

Run `python3 film/lunar-watch/board.py` after extracting the reference panels to test timing locally. The script reads the shot times and English lines from the scene prompt. Captions sit below the drawings for this review only.
