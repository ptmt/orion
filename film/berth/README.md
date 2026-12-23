# Orion · Tank 06B

[Film](../../references/Orion-berth.mp4) · [Smaller copy](../../renders/berth/Orion-berth-review.mp4) · [Six frames](../../renders/berth/Orion-berth.jpg)

An alternate version of the orbital assembly in [Two taps](../../plot/screenplay.md). The last shot skips forward to the completed ship with the shield and radiators in place. The docking pin, indicators and tug details are production design. The engineering model and the existing opening cut are unchanged.

| Start at 24 fps | Plan | Take | Source frames, inclusive |
|---|---|---|---|
| 00:00 | Move into the yard | 01/1 | 7–134 |
| 05:08 | Track along tank 06B | 02/1 | 12–115 |
| 09:16 | Close on the signal | 03/2 | 9–109 |
| 13:21 | Lift over the rigger's shoulder | 04/2 | 24–140 |
| 18:18 | Dock and lock | 05/1 | 6–147 |
| 24:16 | Pull away above Earth | 06/2 | 7–134 |

## Rebuild locally

Run `python3 film/berth/cut.py` from the project root with Python 3.11+, FFmpeg and ffprobe. It reads the local media under `renders/berth`, mixes the sound and replaces `references/Orion-berth.mp4` (2208 × 920, 24 fps, 720 frames). Both media directories are local, outside version control. The source archive includes the takes, stills, prompts and sound sources. Extract it into an empty folder to rebuild independently.

[cut.py](cut.py) contains the edit decisions and grade. The source frames are zero based. The contact sound starts at frame 535, followed by a double tone when the lamp turns green at frame 542. Sound generated the instrumental score, helmet breaths and lock foley. The mix adds the low vibration and two tones. See [sound.json](prompts/sound.json) for the audio prompts. [audio_stats.py](audio_stats.py) measures the original PCM sources with NumPy.

## Generation notes

Each numbered folder under [prompts](prompts) holds the ImageGen and MiniMax H3 Max prompts. The matching folder under `renders/berth` holds the starting frames and video takes. Shot 03 corrects the left thumb and keeps the foreground clear. Shot 04 uses an edited start frame matching the tug in 02. Shot 06 uses a wider camera arc on the second take.

Nine requests totalled 55 requested seconds in the 1080P mode of [H3 Max image to video](https://fal.ai/models/minimax/h3-max/image-to-video). At $0.16 per requested second the estimate is $8.80 for video alone. Actual billing was not checked. This excludes earlier tests and other production costs.

For a new take in the original repository, [take.py](take.py) uses [restyle.py](../restyle.py) and its Python dependencies. For example, `python3 film/berth/take.py 3 3` previews the inputs. For this example, `film/berth/prompts/03/take3.txt` overrides `prompt.txt` and `renders/berth/03/take3.png` overrides `start.png`. Adding `--submit` uploads the frame and starts a paid job. Resume a recorded request with `python3 film/restyle.py --resume renders/berth/03/take3.json`.
