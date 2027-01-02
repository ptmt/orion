# Orion · v28-ambient · Leaving Sol

[Full film](../../references/Orion-voyage-v28-ambient.mp4) · [Stereo master](../../renders/voyage28-ambient/mix.wav) · [Listening copy](../../renders/voyage28-ambient/Orion-v28-ambient.mp3) · [Cut 27 and field recording credits](../sound/README.md)

This sound edition follows the 8,092 frames and 12 chapters of Cut 27. The separate freight edit has its own timeline. All outputs for this edition use the v28-ambient suffix or live in renders/voyage28-ambient.

## Score

Sound generated four orchestral passages and one sustained analog layer from the [music briefs](cues.json). The two continuations retain the timbre of their preceding movements. The [edit](score.py) spaces them around the lunar observation and the rescue. Music occupies 235.7 seconds, about 70% of the film, including the fades.

| Start at 24 fps | Passage | Listening guide |
| --- | --- | --- |
| 00:01:04 | The Architects / First Light | Strings emerge inside the factory. The organ opens over Earth, dips under the desk contacts and stops at the exterior cut. |
| 01:31:06 | Beyond the Moon / Intersection / Three Pulses | A quiet lead-in brings the crew back. The register falls to cellos as the object approaches. The score drops 5 dB around each discharge. |
| 03:13:13 | Leaving Sol | The first distant strings precede the Earth shot at 03:26:14. The organ swells as the trajectory widens and the ship slips into darkness. The last sustained note ends with the radiation alert at 04:15:13. |
| 05:05:11 | Still Alive / Half the Speed of Light | The piano returns by the bed. The last chord blooms over the engine and decays as the drive cuts out. |

Times in the table are rounded to the closest frame. The 48 kHz stereo music track in renders/voyage28-ambient/score.wav starts at frame zero and includes the quiet intervals. For a different picture edit, align each passage to its shot landmarks before mixing.

## Rebuild and verification

Run the following command at the project root using the local production archive, Python 3.11 with NumPy and SciPy, FFmpeg and ffprobe.

```sh
renders/gamma/physics/bin/python film/ambient/score.py
```

Keep the five original WAV inputs named arch, cross, sol, coda and halo in renders/voyage28-ambient. The two continuation WAVs contain the new passages only. Reproduction also uses the Cut 26 shot list, the Cut 27 movie, four Cut 27 effects tracks and the prior score and premix for a null check. The original music does not feed the new film. The four effects tracks retain their relative levels and timing, with a shared final limiter on the new mix.

The reconstruction of the earlier premix differed by at most two 16-bit PCM steps. The new AAC track measured −20.4 LUFS integrated, 12.0 LU loudness range and −2.2 dBTP. The script compares the compressed video stream hash and chapter times with Cut 27, checks stereo duration and start, decodes the movie and validates the MP3 sample count. The stereo WAV master is 24-bit. The isolated music is 32-bit floating point.
