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

## Kling 4.5 Preview comparison

[Kling take with original audio](../../renders/berth/03/kling45.mp4) · [Silent comparison](../../renders/berth/03/Orion-kling45-vs-minimax.mp4) · [Alternate cut](../../renders/berth/Orion-berth-kling45.mp4)

[kling.py](kling.py) uses the same `03/start.png` and [motion prompt](prompts/03/take2.txt) as MiniMax take 2, with a short introduction describing the role of `@Image1`. Kling uses a reference image while MiniMax starts from the supplied frame. This separate five-second test at 1080p and 21:9 adds an estimated $1.23 at the [published rate](https://fal.ai/models/kling/v4.5-preview/reference-to-video).

Run `python3 film/berth/kling.py` to preview the request. Only `--submit` sends a paid job. With both clips available locally, `python3 film/cinema/rigger/compare.py --berth` stacks the first five seconds. Run `python3 film/berth/cut.py --kling` for the alternate edit with the same timing and soundtrack.

## Automatic assembly

[Watch the 24 s alternative](../../renders/berth/Orion-berth-automatic.mp4) · [Edit and grade](automatic.py)

Run `python3 film/berth/automatic.py` from the project root. This version omits the signal, crops shot 04 to the tug and its cradle, and removes the helmet sound. The new grade reduces the blue fill on the pin and the flare on the bow truss. The ocean reflection and direct light on the hull are still baked into the generated footage. A physically consistent final shot needs a shared Sun direction for the spacecraft and Earth.

## Shot 06 · one Sun

[Cycles](../../renders/sun/Orion-sun.mp4) · [MiniMax](../../renders/sun/Orion-sun-h3.mp4) · [Comparison](../../renders/sun/Orion-sun-compare.mp4) · [Packed scene](../../renders/sun/Orion-sun.blend)

The camera retreats from 149 to 214 m from its target, arcing 20 degrees toward the bow over six seconds. The 42 mm lens and exposure stay fixed. The cold ship and Earth share one Sun 31 degrees above the local horizontal, with a 0.533 degree disc and a constant world direction. Light intensity is normalized for the exposure. Space is black and the ship materials have no emission. Earth and hull reflections come from Cycles paths.

The spherical Earth is 6,371 km in radius, with the ship 420 km up. The clouds at 7 km and the thin scattering layer at 24 km approximate the atmosphere. The ocean shader estimates roughness from the day map. The two 8K maps are by [Solar System Scope](https://www.solarsystemscope.com/textures/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The shader adjusts colour and cloud density. This is a cinematic lighting study with a simplified ground track and atmosphere.

[check_sun.py](check_sun.py) checks for one light and packed maps, projects the smooth ocean's specular point into the camera on frames 1, 72 and 144, then renders a reduced frame 72 with the Sun disabled in memory. In the saved scene the specular point projects to 2.88, 2.14 and 1.77 frame widths from the left, beyond the right edge at 1. The dark frame must be zero in linear RGB.

### Rebuild

Run from the root with Blender 5.2, FFmpeg and the dependencies of [restyle.py](../restyle.py). The comparison also uses Pillow and the macOS Arial font. Omit `--metal` for CPU rendering. The full render resumes missing frames under `renders/sun/frames`. Move the folder aside before changing the scene. Add `--frames 1 72 144` to preview in a separate folder.

```sh
sh film/get_maps.sh
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P film/berth/sun.py -- --metal --width 1296 --samples 12 --save
"$B" -b renders/sun/Orion-sun.blend --python-exit-code 1 -P film/berth/check_sun.py
python3 film/berth/sun_finish.py
python3 film/berth/automatic.py --sun cycles
```

Only `python3 film/berth/sun_finish.py --submit` uploads the encoded six-second clip and its first frame and starts a paid H3 Max 3D to Video job with the [motion prompt](sun-motion.txt). Fetch an existing job with `python3 film/restyle.py --resume renders/sun/Orion-sun-h3.json`. The MiniMax output is a generative interpretation with no lighting guarantees.

With the downloaded take, run `python3 film/berth/sun_finish.py --compare` and `python3 film/berth/automatic.py --sun h3`. Both versions of the assembly edit keep the first four shots and the soundtrack. They use 128 frames of the new ending and skip the original truss flare correction.

### ImageGen and Kling 4.5 Preview

[Enhanced starting frame](../../renders/sun/Orion-sun-photo.png) · [Kling shot](../../renders/sun/Orion-sun-kling45.mp4) · [Three takes](../../renders/sun/Orion-sun-compare-kling45.mp4) · [Assembly cut](../../renders/sun/Orion-assembly-kling45.mp4)

The [ImageGen edit](sun-img2img.txt) uses only `renders/sun/frames/0001.png`. Save the result as `renders/sun/Orion-sun-photo.png`. Check the shadowed bow, lit blanket panels and ocean before animation. ImageGen can change the brightness even when the light direction is preserved.

Run `python3 film/berth/kling.py --sun` to preview the [motion prompt](sun-kling.txt) and input hash. Adding `--submit` sends the edited still as the start frame to [Kling 4.5 Preview Image to Video](https://fal.ai/models/kling/v4.5-preview/image-to-video/api) for one paid six-second take at 1080p. The camera arc and lighting are described in words. The model receives no camera matrices or intermediate Blender frames. Resume an existing request with `python3 film/restyle.py --resume renders/sun/Orion-sun-kling45.json`.

Run `python3 film/berth/sun_finish.py --compare-kling` to stack the full frames of Cycles, H3 and Kling at 24 fps. Run `python3 film/berth/automatic.py --sun kling45` for the separate 24-second cut with the same soundtrack as the earlier assembly versions.

### Shot 06 with both endpoints

[Silent take](../../renders/sun/Orion-sun-pair.mp4) · [Cycles and both Kling takes](../../renders/sun/Orion-sun-compare-pair.mp4) · [Midpoint and end](../../renders/sun/comparison-pair.jpg) · [Assembly cut](../../renders/sun/Orion-assembly-kling45-pair.mp4)

The [second ImageGen edit](sun-img2img-end.txt) takes [Cycles frame 144](../../renders/sun/frames/0144.png) as the target and the enhanced first frame as a material and exposure reference. Save the [edited last frame](../../renders/sun/Orion-sun-photo-end.png) alongside the first. Both are 1942 × 809. The Kling request adds `end_image_url` and keeps the original first image, motion prompt, six-second duration and 1080p mode. A single additional take costs approximately $1.48 at the [listed rate](https://fal.ai/models/kling/v4.5-preview/image-to-video/api).

Run `python3 film/berth/kling.py --sun-pair` to preview. Only `--submit` sends a paid request. Retrieve an existing job with `python3 film/restyle.py --resume renders/sun/Orion-sun-kling45-pair.json`. To rebuild locally with the existing audio mix and Blender's Python for NumPy, run from the project root.

```sh
ffmpeg -v error -y -i renders/sun/Orion-sun-kling45-pair.mp4 -map 0:v:0 -an -c:v copy -movflags +faststart renders/sun/Orion-sun-pair.mp4
python3 film/berth/sun_finish.py --compare-pair
ffmpeg -v error -y -i renders/sun/Orion-sun-compare-pair.mp4 -vf "select='eq(n,72)+eq(n,144)',scale=720:-1,tile=2x1" -frames:v 1 -q:v 2 renders/sun/comparison-pair.jpg
python3 film/berth/automatic.py --sun kling45-pair --reuse-audio
/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13 film/berth/check_pair.py
```

[Screen measurements](check_pair.py) use 144 matching samples at 24 fps, scaled to 1296 × 540. The comparison holds the final Cycles frame for the extra Kling sample at 6 s. Each horizon measurement uses the median of 20 columns near 5% or 95% of the width. The stern measurement tracks the rightmost lit edge above mid-frame.

| Mean absolute difference from Cycles in pixels | First frame | Both frames |
|---|---:|---:|
| Left horizon height | 22.52 | 2.55 |
| Right horizon height | 47.57 | 2.30 |
| Horizontal stern position | 3.61 | 10.40 |

In this pair of takes the second frame keeps Earth much closer to the Cycles composition. The stern moves left more slowly through the middle of the new take. Screen positions capture both framing and changes to the ship during generation, so they cannot establish the exact 3D camera path.
