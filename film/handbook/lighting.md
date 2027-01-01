# Lighting · Keeping a face visible through a power failure

[Handbook](README.md) · [Camera](camera.md) · [D4 case study](incident-v11.md)

For exterior lighting, see the [Cut 21 lighting audit](../departure/README.md#lighting-audit) and [matched frames](../../renders/voyage21/lighting.png). Follow the light across the insulation during inspection, then watch the outlet and fins separately at cutoff.

Pick a handrail you can see before and after the alarm. Which way does its shadow fall now? If the highlight keeps the same direction, brightness, and shape and only its color changes, viewers will have to guess which fixtures went out.

## Lighting *Alien*

In [Alien and Its Photographic Challenges](https://theasc.com/article/alien-and-its-photographic-challenges/) (*American Cinematographer*, August 1979), cinematographer Derek Vanlint recalls working with low ceilings and four-walled sets. The crew hid fixtures, shone light through grilles, and used practical lamps visible in the shot. They planned distinct lighting for the ship before the crew woke up, during normal operations, and in an emergency. As systems failed, the audience could tell what was still lighting the space.

**Before placing the lights**, list the sources that still have power in each state. For every prominent band of light, find the surface it falls on. Carry that patch of light across changes of angle.

## What to adjust in Blender

In the [ARRI Lighting Handbook, 4th edition](https://www.arri.com/resource/blob/127830/409091c612f371b0c68b41d9dcb636db/arri-lighting-handbook-english-data.pdf#page=5), Bill Holshevnikoff covers light quality on pp. 5–9, the roles of individual lights on pp. 12–15, and patterns of light, shadow, and highlights on p. 16. Try these exercises as you read.

| Goal | Change one thing | Where to look |
|---|---|---|
| Soften a shadow edge | Increase the apparent size of the source as seen from the face. Keep its direction fixed and match the brightness of the lit cheek between versions. | The edges of the shadows cast by the nose and the frames of the glasses |
| Give the face more depth | Reduce the fill from the camera side. | The cheek in shadow gets darker while the pupil and the edge of the eyelid remain visible. |
| Separate a figure from the wall | Light a patch of wall behind the shoulder or skim the shoulder with a narrow beam. Test each option separately. | The silhouette reads clearly without a glowing rim around the entire figure. |
| Bring out the metal | Move a long light source until it produces an elongated reflection. | Even in grayscale, a facet of the bolt head stands out against the flat washer. |

## Orion lighting plan

| State | Light source in the scene | What we see | What to avoid |
|---|---|---|---|
| Before the alarm | Work lights in strips along the deck | Both uprights and the far wall are easy to see. | Making the opening shot as dark as the emergency |
| Bus A trips | Emergency sign and standby lights | The overhead wash disappears, leaving isolated warm reflections on the metal. | Making red light look like a visible gamma pulse |
| D4 threshold | Cool light from the compartment, warm spill from the alarm, and the call indicator | Yan’s hand crosses the boundary between the two areas. The green reflection stays close to the indicator. | Letting a tiny indicator light up the whole corridor |
| Rescue in D4 | Local bus B powers the aisle and berth lights | Steady light falls on the patient, with a small highlight on the cartridge. | Making the pump look unpowered while it’s running |

The [Orion incident scenario](../../plot/incident.md) defines the split between power supplies. [NASA’s avionics overview](https://www.nasa.gov/smallsat-institute/sst-soa/small-spacecraft-avionics/) explains redundancy and shared points of failure. We have no calculation showing that this particular circuit on Orion would survive the pulse.

## A four-frame lighting test

Use frames 24, 43, 44, and 108 from the [call station scene](../emergency/call.py). Lock the exposure, color transform, and camera position for each frame. Render four sets, starting from the original setup each time.

1. Leave all lights on for the control.
2. Switch off only `Alarm bounce`. Find the surfaces that lost their warmth.
3. Switch off only `Threshold spill`. Check how much of the silhouette depended on light from the doorway.
4. Switch off only `Call reflection`. Keep the strip itself glowing. Compare 43 and 44 to see what the simulated bounce contributes.

Watch in grayscale. Can you tell that the button has been released and the call is still active? If hue is the only cue, try a second one. For example, change the length of the lit strip when the switch trips. Keep the new length in the [next shot](../emergency/hold.py).

**When to stop.** The viewer sees the press, follows Yan’s fall, and recognizes the same button after the cut. If the bright edge of a berth keeps drawing the eye, dim it before adjusting the light on the face again.
