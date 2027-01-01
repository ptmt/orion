# Sound · What do we hear after Yan’s hand falls away?

[Handbook](README.md) · [Editing](editing.md) · [D4 case study](incident-v11.md)

Cover the picture after the click. Can you tell by ear when Yan stops moving and when the automated system takes over?

## Leave room to listen

“Characters need to have the opportunity to listen.” In [Designing a Movie for Sound](https://filmsound.org/articles/designing_for_sound.htm) (1999), Randy Thom suggests planning those moments at the script stage. Decide when a character can listen and when the camera can linger after the visible action ends. Sound can reveal part of a space the camera has yet to show. Leave time for that in the edit.

In [Jennifer Walden’s interview about *A Quiet Place*](https://www.asoundeffect.com/a-quiet-place-sound/), Ethan Van der Ryn and Erik Aadahl describe finding different degrees of quiet and linking shot size to what one character hears. Look for the discussion of levels of quiet. The same room can sound different depending on whose perspective we share.

**In Orion**, the camera is close enough to Yan in the shaft that we might hear her sleeve brush a rung. At the empty call station after the fall, we’re listening from the corridor. If we stay there and every sound stops when Yan stops moving, it may seem as if the ship itself has shut down.

## What’s in the V11 mix?

For `latched`, the [sound edit](../emergency/cut11.py) uses a quieter stretch of earlier material with short fades at both ends. The measurements below come from the [finished stereo mix](../../renders/voyage11/mix.wav) before video encoding. Each window covers a single shot, except for `localB`, which is split in two.

| Window | Master frames, end excluded | RMS level (dBFS) |
|---|---|---:|
| Button press | `[5766, 5797)` | −26.7 |
| Fall | `[5797, 5849)` | −27.1 |
| Call light stays on | `[5849, 5876)` | −37.7 |
| System check | `[5876, 5896)` | −29.7 |
| Operation begins | `[5896, 5943)` | −25.1 |

At 24 fps and 48 kHz, each frame spans 2,000 samples per channel. For each window, the level is `10 × log10(mean((x / 32768)²))`, where `x` contains the PCM16 samples from both channels. The level drops about 10.6 dB between the fall and the pause. That measurement alone can’t tell us how loud the sequence feels to a listener.

## Two tests with the picture locked

**What does the quiet do?** Keep all 27 frames of `latched`. In A, use the original mix. In B, bring back a steadier bed of room tone over the same interval. Keep the edit points and all other sounds in place. Use clean room tone so a repeated impact won’t suggest a second fall. Compare at the same playback volume. What do you expect to hear next while the strip stays lit?

**Let the sound lead the picture.** For a separate test, take the start of the lift motor sound from the rescue scene. In A, keep it with the first image of the lift. In B, let it begin six frames before `lift`, while the display still reads `IN PROGRESS`. Move only the onset of the continuous motor sound. Keep the impacts in sync. This is a J-cut. Leave the rest of the stereo track in place.

Check the listening position. If the motor is on another deck, the early sound can take us into the rescue scene. If we’re meant to hear it at the D4 door, establish a plausible path for the sound, such as the ship’s structure or an open communications channel.

## Three weeks at the bedside

Try this over `meter → logD4 → lineB1 → wake`. Introduce a short mechanical sound in the pump shot. Keep its tone recognizable as the dates change, then restore continuous room tone before we see Mara’s face. Try letting her eyelid move for the first time without a sound cue.

Avoid matching each new day on the display to a piston stroke. That rhythm would imply a connection between the calendar and the delivery schedule. The device in the [D4 model](../emergency/ward.py) is a prop. The film specifies no treatment settings.
