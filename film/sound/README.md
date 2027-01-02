# Orion · Cut 27

[Film](../../references/Orion-voyage-v27.mp4) · [Stereo WAV](../../renders/voyage27/mix.wav) · [Listening copy](../../renders/voyage27/Orion-v27.mp3) · [Previous cut](../../references/Orion-voyage-v26.mp4)

In Orion Player, open **Orion · 3D → V00 → Film · 27**. The cut preserves the 114 shots and 12 chapters of [Cut 26](../fit/README.md). Picture runs at 24 fps. Each frame spans 2,000 samples per channel at 48 kHz. The new stereo master runs for 16,184,000 samples per channel.

## Listening guide

Times are minutes, seconds and frames. The original stereo effects remain under the new recordings. A low shelf and shot automation make space for the details. Machinery heard over exterior photography represents vibration through an attached pickup. Distant views lose that sound.

| Time | What to listen for |
| --- | --- |
| 00:00:00 | The motor, steel and factory floor share the same space. The sector reaches its seat at frame 215. |
| 00:23:04 | The air in the factory disappears. The tank settles against the cradle. |
| 00:56:04 | The desk and exterior use the B perspective study. The journal, tape and pen follow the [contact simulation](../weight/drop.py). |
| 01:11:04 | The observer hears the tracking drive and their breath before the view changes to the long lens. |
| 01:48:02 | A chain drive and individual stops give the moving arms a sense of load. |
| 02:41:02 | Each of three pulses has a rising charge and a short decay through the frame. |
| 03:26:14 | The view of Earth carries the full piano and string cue. |
| 04:10:17 | The knock heard as Mara waves on Earth returns on the small speaker. |
| 04:17:06 | The normal fans stop at the trip. The call stays lit for 38 frames after the fall. The lift starts six frames before its image. |
| 05:15:08 | Breathing and room air come back into focus at different times. |
| 05:31:16 | After the last contact, the sustained vibration gives way to the end of the score. |

## Sources

The nine recordings below came from the public high-quality Freesound previews. Their source pages list CC0. The mix uses excerpts with filtering, level changes, spatial placement and speed changes. These are sound design choices for a fictional ship.

| Use | Recording and contributor |
| --- | --- |
| Factory and recorded wave | [Factory Ambience · JWS24](https://freesound.org/people/JWS24/sounds/790753/) |
| Low machinery | [MiningVentilator_ST · blaukreuz](https://freesound.org/people/blaukreuz/sounds/440123/) |
| Air systems | [Utility room front · blaukreuz](https://freesound.org/people/blaukreuz/sounds/212781/) |
| Sleeves, grips and falls | [Wild Cloth Movement for Foley · CHallSmith](https://freesound.org/people/CHallSmith/sounds/870604/) |
| Exertion | [breathing_female · Kuroseishin](https://freesound.org/people/Kuroseishin/sounds/95567/) |
| Quiet breaths | [quiet respiration woman · dynamique](https://freesound.org/people/dynamique/sounds/554735/) |
| Spoon | [Clink · egomassive, from Ani_Music](https://freesound.org/people/egomassive/sounds/536780/) |
| Contacts | [Small metal clank 2 · wasserbjorn](https://freesound.org/people/wasserbjorn/sounds/761156/) |
| Mechanical movement | [Electrical mechanism · xkeril](https://freesound.org/people/xkeril/sounds/869543/) |

Sound generated the original 32-second instrumental cue *Distance* from the [music brief](score.json). It appears in three passages. The first uses the opening phrase, the outbound sequence uses the entire cue and the ending returns to the second half. The rescue has no score. The heavier locks use the earlier [Tank 06B](../berth/README.md) Sound recording. Keep the existing picture credits with this cut.

## Rebuild

From the repository root, use Python 3.11 with NumPy and SciPy, FFmpeg and ffprobe. The local archive supplies references/Orion-voyage-v26.mp4, renders/voyage26/{sources.csv,mix.wav}, renders/berth/lock.wav and renders/voyage27/distance.wav. Keep the original cue for exact reproduction. The field download skips existing files.

```sh
python3 film/sound/field.py
renders/gamma/physics/bin/python film/sound/mix.py
renders/gamma/physics/bin/python film/sound/publish.py
ffmpeg -v error -y -i renders/voyage27/mix.wav -codec:a libmp3lame -q:a 2 renders/voyage27/Orion-v27.mp3
ORION_TEST_BLEND=renders/voyage26/table.blend node --test .air/apps/orion-pipeline/server.test.mjs
```

The five synchronized working tracks in renders/voyage27 are production, rooms, machines, people and score. The premix is 16-bit PCM. The gain and stereo limiter run before the 24-bit WAV export. The film uses stereo AAC at a target of 320 kb/s. The encoded film measured −21.4 LUFS integrated, 13.6 LU loudness range and −2.1 dBTP. The publisher checks the compressed picture hash, chapter positions, audio duration, level and full decode before replacing the Cut 27 movie.
