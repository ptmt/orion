# Orion · Through the Rail

[Scene prompt](scene.txt) · [Local draft](../../references/Orion-through-the-rail.mp4)

Ilya asks Yan to close her eyes and tell him when the two scouts are home. She feels the latches close through the ladder. Her answer recalls the taps in [the opening](../../plot/screenplay.md).

This is a standalone 45-second test for Watch Handover. The docking overlaps the end of the scout sequence in cut 6. The test leaves that cut unchanged.

## Shot design

The [Make a Wish production notes](https://higgsfield.ai/@higgsfield.studio/blogs/kling-4-5-film) inspired the timed shot list and reference map. This test passes seven separate images to [Kling 4.5 Preview via fal](https://fal.ai/models/kling/v4.5-preview/reference-to-video/api). It requests a single edited sequence in 480p at 21:9 with English dialogue and diegetic effects only.

| Reference | Source | Purpose |
|---|---|---|
| 1–4 | D1 study 05, frames 06, 07, 01, 05 | Profile and room, hand, face, ladder geometry |
| 5 | Outbound, wing | Ship and scout scale |
| 6–7 | Outbound, dock | Port and starboard units, with the camera overlay cropped out |

## Local workflow

From the repository root, use the existing D1 images in `renders/d1/study-05` and the revised Outbound takes. References, job records and raw footage stay in the ignored renders tree. The preview checks the seven files without uploading them.

```sh
sh film/watch-handover/references.sh
python3 film/watch-handover/draft.py
```

Only `--submit` uploads the references and requests one paid generation. At the quoted draft rate of $0.066 per second the expected charge is $2.97. After submission, use `python3 film/watch-handover/draft.py --resume` to retrieve a pending job. The local .draft file keeps the returned draft ID and expiry for possible future conversion. No conversion is requested.

## First draft

[Raw output](../../renders/watch-handover/through-the-rail.mp4) · [Viewing copy](../../references/Orion-through-the-rail.mp4) · [Frame samples](../../renders/watch-handover/review.jpg)

Kling returned 1,081 frames at 24 fps and 976 × 416 pixels with stereo English audio. The requested 480p setting is the service's draft tier. The generated opening zooms out of a reference montage. Run `sh film/watch-handover/finish.sh` for this take only. It fades up on a clean profile, retimes that first shot to fill its original duration and drops the extra sample at 45 seconds. The viewing copy contains 1,080 frames and preserves the generated soundtrack and the other twelve shots at their original times.

All twelve cuts landed within two frames of the prompt. The latch sounds are roughly 1.5 seconds apart and the answering taps roughly 2.3 seconds apart. The requested matching 0.66-second rhythm was lost. In the mechanical close-ups the model interprets the optical housings as docking fittings. Use the existing Outbound geometry for a physically matched edit.

## Anime version

[Anime cut](../../references/Orion-through-the-rail-anime.mp4) · [Raw output](../../renders/watch-handover/anime/through-the-rail.mp4) · [Synchronized comparison](../../references/Orion-through-the-rail-compare.mp4)

The [anime prompt](anime.txt) keeps the thirteen shot windows and the five lines of dialogue. ImageGen redrew the first draft's frame samples as an [eight-panel sheet](../../renders/watch-handover/anime/sheet.png) using the [art direction](anime-art.txt). The additional reference shows the raised index finger for the last shot. The input map assigns each panel a role independent of its position on the sheet.

To extract the panels and preview the 45-second 480p request locally, use the saved sheet and run these commands from the project root.

```sh
sh film/watch-handover/anime-refs.sh
python3 film/watch-handover/draft.py --anime
```

The anime job has its own record under `renders/watch-handover/anime`. Use `--anime --resume` for an interrupted download. The comparison puts the first take above the anime take and plays only the anime audio. Both viewing copies run at their own pace on the same timeline.

Kling returned 976 × 416 at the 480p draft tier. The viewing cut removes the initial reference grid by using frames 36–107 for the opening 4.5 seconds and keeps the original audio timing. All twelve transitions match the first take to the frame. The two mechanical impacts are about 1.4 seconds apart, the two finger taps about 2.2 seconds apart. The exterior changes the hull behind the shield and places the clamps near the lenses. Treat these shots as visual studies.

```sh
sh film/watch-handover/finish.sh --anime
sh film/watch-handover/compare.sh
```
