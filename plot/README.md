# Orion short film

- [Read the screenplay draft](screenplay.md)
- [Flyby 02: current exterior plate and frame references](../film/README.md#flyby-02)
- [Flyby 03: 115 m tracking candidate](../film/README.md#flyby-03) · [Flyby 04: 115 m locked-camera candidate](../film/README.md#flyby-04)
- [Existing 20-second departure animatic](../docs/departure-animatic.md)
- [Engineering baseline and open propulsion questions](../docs/r5-design-gates.md)

The film starts in Earth orbit, not with a surface launch. The fixed port frame establishes Earth; the forward window shows the back of the shield. A distinct external optical feed supplies the clear view ahead. Use one fixed lens for stellar aberration: no zoom, warp streaks or sudden star movement at thrust cutoff. Keep shipboard hum separate from the receiver sound.

The opening and nose-forward braking beat come from the earlier scene discussion. **Not Our Voice** is a working story choice, drawn from one of the proposed premises, not a settled title or proof of extraterrestrial life. It fits the later story constraint: Orion is the first arrival and cannot depend on a station, relay or brake beam at the far end. The reason for going is to get close enough, and stop long enough, to distinguish a real source from our own noise. Earth is not in peril; a return leg is not promised.

Mara and Ilya are working names. The receiver interference, the final feature and their choices are fiction. An off-target check is an observation to log, not proof of origin. The nose-forward shot is a dramatic branch, not an engineering decision. If the eventual layout flips to brake, keep the same tether and rebuild the framing around the turn rather than pretending the gravity cue works the same way. Keep the energy source off-screen for this draft. Sealed storage is a stated fictional premise; neither thrust conversion nor heat and radiation are solved by it.

In the receiver insert, match cadence on separately labeled tracks, not uncorrected pitch at 0.50c. For the close-up, leave the live recording active while Ilya mutes a noncritical onboard reference. Drop just the bright cadence on the live track, not the weak trace or the Earth archive. The mute tests one component of the new observation; it does not identify the weak feature or explain the prelaunch archive. The labeled scope can be a separate graphics/audio insert, independent of the exterior and braking attitude. The delay preview compares two trajectories using the same burn; it is not an abort limit. Fifteen onboard minutes at 0.50c moves that model's stop by about one AU in the departure frame. The actual brake starts roughly 1.50 light-years out and spans years aboard, so preserve the time cut before arrival. The extra fifteen minutes are passive listening, not time for a fresh ping and reply. In the ideal route model, even an instantaneous target reflection seen at brake onset would have to be from an earlier transmission, about 2.85 years after departure on Orion’s clock. No such origin is established in the scene.

## Orbit exterior to first cabin shot

Use [Flyby 02, frame 232](../references/Flyby2-232.jpg) and the quiet tail as the current exterior reference for the **70.3 m film silhouette, Ø16 m shield**. It is not the 115 m engineering model. Try Ilya's first two archive tones over the tail, then the third on the inside cut if it makes the playback source clear. This is a sound bridge, not sound heard outside the ship. Keep the existing Earth texture credit with any separate edit.

To compare the 115 m locked-camera candidate without rendering the full clip, look at [Flyby 04](../film/README.md#flyby-04) frames 700 and 768 against 02 frame 232. Check the stern and Earth in both rendered frames before moving the cut or archive tones. The Earth angles below apply to Flyby 02 only.

Before promising the Earth strip in Mara's viewport, choose the actual port side and test the aperture against the same Earth placement. In this asset the solid Earth limb is **35.8° off a −Y broadside ray** and **4.7° off +Y** (about 36.0° and 4.8° respectively if steering only in YZ toward −Z). The earlier cabin animatic does not assign physical port to a sign. These are angular checks from the ship origin, excluding hull occlusion and atmospheric glow. Reproduce using center direction `normalize(0.12, 0.28, −1)` and angular radius `asin(6371/6791)`; a candidate view ray intersects the ground sphere if it lies within that cone. Verify from the actual eye point through the shutter and shell before matching the shot. Under parking conditions Earthward is not deck-down: use [the transverse H1 orientation](../docs/habitat-h1-basis.md) as the fixture datum and allow the limb to be sloped in frame.

## Locked-camera pouch insert

Use the same side-on framing, clip, camera roll and asymmetric nose/stern landmark for all three takes. Under departure thrust, the pouch pulls aft (+X). At cutoff, Mara's nudge toward the clip gives it slack; let it drift rather than hang. For the screenplay's nose-forward brake, it pulls toward the nose (−X) without rolling the room. One timing reference: 0.30 m of free axial travel from rest at an ideal step to 0.10 g takes about 0.78 s, or 19 frames at 24 fps. This is not a tether simulation or a measured thrust ramp.

If the flight layout eventually flips for a straight brake, keep the pouch pulling aft under both burns; show the turn separately. The nose-forward branch keeps apparent down noseward for 5.321 years aboard in the route reference. A strapped crew shot does not establish that the reversed habitat is usable. Treat this as a flight-deck insert, not [the H1 galley](../docs/habitat-h1-basis.md), and don't use it to pick an exterior or make the film design a flight design.
