# Overhead crossing

[Kling 4.5](../../references/Orion-crossing-kling45.mp4) · [Cycles](../../references/Orion-crossing.mp4) · [Nine frames](../../renders/lunar/zenith/crossing.png) · [Local sources](../../renders/lunar/zenith/crossing-source.zip)

Both edits cover 27.5 seconds of the [same overhead flight](zenith.md), at 24 fps. The first fixed camera sees the ship rise above the dish. Mars is the warm, stationary point. The telescope takes over at 7.625 seconds, aligned with the flight path. The ship travels left to right with small corrections in framing. At 12.5 seconds it passes 100 km directly above the station at 27.32 km/s. The hull spans about 12% of the frame at its largest.

The operator falls behind and the hull clears the right edge at about 16.5 seconds. At 17.5 seconds a cut reveals a second locked view facing the opposite horizon. The slant range increases from 169 to 422 km over the last ten seconds. The ship remains about 14° above the horizon at the end.

The [compositor](crossing.py) reuses the original local Kling 4.5 and Cycles telescope footage. It measures the jet direction in the generated take and reads the body axis from the solver for Cycles. The telescope field in the Cycles shot narrows from 1.01° to 0.54° over 3.45 seconds. The Kling take has separate scale corrections. The blue exhaust and brightness are illustrative. The reverse view uses a [background](../../renders/lunar/zenith/reverse.png) made with built-in ImageGen using [this prompt](reverse.txt).

## Rebuild

Extract the local sources into an empty folder. Run from that folder with a C++17 compiler, FFmpeg and Python with NumPy and OpenImageIO. The example uses Blender's bundled Python on macOS. No generation services are called.

```sh
mkdir -p references
c++ -std=c++17 -O3 -shared -fPIC film/lunar/finder.cpp -o renders/lunar/zenith/finder.so
/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13 film/lunar/crossing.py
```
