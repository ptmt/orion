# Orion · Cut 25

[Film](../../references/Orion-voyage-v25.mp4) · [Matched frames](../../renders/voyage25/cast.png) · [Shot board](../../renders/voyage25/boards.jpg) · [Frame sources](../../renders/voyage25/sources.csv) · [Edit](../../renders/voyage25/Orion.edl)

The film runs for 7,766 frames at 24 fps with the 48 kHz stereo mix of [Cut 24](../reshoot/README.md). Every shot with people, including the distant workers in the assembly hall and the recorded greeting on the bedside screen, comes from Blender Cycles. The 57 new shots supply 3,149 native 1920 × 800 frames. The remaining 4,617 frames use Lanczos enlargement of the 1440 × 600 exterior and graphic reels. The 2.40:1 framing stays intact.

| Sequence | What to look for |
| --- | --- |
| [Assembly](../../references/Orion-assembly-v25.mp4) | Window light on the workers under the shield. The wave later plays on a physical screen in cabin 02. |
| [Departure](../../references/Orion-launch-v25.mp4) | Follow the cool return from Earth across the faces, eyewear and desk. Compare Li Yan in profile with the watch scene. |
| [Lunar watch](../../references/Orion-watch-v25.mp4) | The light from outside falls away while the warm cabin lamps remain visible in the reverse angles. |
| [Six decks and rescue](../../references/Orion-incident-v25.mp4) | The loss of main power changes the light on the same faces. Amber guides and cold shaft light lead to the quieter bedside portraits. The fixed surveillance cameras retain their reduced colour. |

## Photography

[Motion](motion.py) samples the existing solver offline. It exports geometry, facial animation, props, camera poses and focus. [The deck cameras](unit.py) photograph these performances as animated meshes in the [Living](../living/README.md) set. The earlier browser renders supply no picture frames. [The other cameras](first.py) reopen the assembly, launch, watch and rescue sets with their original blocking.

[Bind](bind.py) transfers Ilya and Li Yan's neutral portrait shapes. [Cache](cache.py) attaches hair to the moving heads, fitting the rigid upper skull on the earlier point caches so jaw and eyelid movement can remain independent. [Look](look.py) shares the portrait skin maps, subsurface response, AgX transform and contrast across cameras. The characters retain their original digital sculpts and stylised proportions. Lighting is staged for the camera.

The final passes use adaptive sampling with a fixed seed, up to 10 samples on selected portraits and 7 elsewhere, followed by denoising. Fast action uses a short shutter. [Conform](cut25.py) restores deck clocks, surveillance marks, the optics overlay and the fades, then encodes H.264 at CRF 14. The new master keeps the original edit points.

## Rebuild

Run from the repository root with the local production archive, Blender 5.2 on Metal, Chrome, Playwright, Python with Pillow, FFmpeg and ffprobe. Keep the Living set, motion assets, original assembly sets, Cut 22 optics anchor, Cut 24 scenes, linked media, reels, film and mix available. Render files and movies live outside Git.

```sh
run_orion_blender() {
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 "$@"
}
python3 film/cast/motion.py
run_orion_blender -P film/cast/bind.py
run_orion_blender -P film/cast/first.py --
run_orion_blender -P film/cast/unit.py --
python3 film/cast/cut25.py
python3 film/cast/check.py
run_orion_blender renders/voyage25/gravity.blend -P film/weight/check.py
ORION_TEST_BLEND=renders/voyage25/gravity.blend node --test .air/apps/orion-pipeline/server.test.mjs
```

Pass scene names after `--` to select a subset. For example, `-- --proof react dizzy` on the deck script renders two lighting tests at 768 × 320. Render the full `wave` sequence before `lake` and `memory`. Existing PNG frames and complete motion folders are reused. Move affected outputs aside before changing a performance or its lighting. Use `python3 film/cast/cut25.py --available` to encode complete reels during photography.

The conform checks motion, timing, chapter boundaries and four excerpts against the master. [The audit](check.py) compares the edit and decoded audio with Cut 24, checks the source dimensions, measures luminance differences by shot and extracts the comparison sheet. In Orion Player open **Orion · 3D → V00** for the film and **V01–V07** for the individual Blender sets.
