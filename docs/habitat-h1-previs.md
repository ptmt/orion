# Orion H1: two transverse decks under thrust

This is a Blender layout and camera study, not a final interior. It uses two stations in the fixed Ø12 × 22 m [habitat basis](habitat-h1-basis.md). Neither the flight-deck viewport nor the 70.3 m film or 115 m engineering exterior changes.

![H1 section: galley above medical with a guarded ladder opening and aft direction down](evidence/habitat-h1/Orion-H1-section.webp)

- The galley and medical floors span **YZ**, with evaluated walking surfaces at ship X = **29.30 m** and **32.30 m**. During departure at **0.10 g**, feet point aft (+X), heads noseward (−X). The 3 m pitch includes the 0.20 m floor allowance.
- The eye-level camera is **1.60 m above the actual galley surface**. It sees four fixed seats and a guarded ladder opening; the next deck only appears in the cutaway. The crew figure is a scale marker. The set leaves parts of the liner open for the section.
- The shown gate is a closed fall guard, not a seal. The ladder lands one deck below. The bare spine and removable liner are proxies. No evacuation, equipment-transfer, pressure containment, shielding or net habitable-volume claim follows from the set.
- The scene is for departure, not for unpowered coast or sustained nose-forward braking. A flip-to-brake preserves the aft-down convention in ship coordinates; nose-forward braking does not.

![Eye-level galley from the same scene, with the witness, fixed table and closed landing guard](evidence/habitat-h1/Orion-H1-galley.webp)

[Editable Blender scene](../models/habitat-h1/Orion-H1.blend) · [generator](../tools/render_habitat_h1.py) · [numeric check](evidence/habitat-h1/orientation.json)

## Reproduce

```sh
blender -b -t 10 --python-exit-code 1 -P tools/render_habitat_h1.py -- /tmp/orion-h1
```

Checked in Blender 4.3.2. The script ray-checks evaluated deck faces and the landing aperture, derives eye height from the floor hit, and checks that both render cameras put the standing marker's crown above the feet with both in frame. The galley and section use projected ship-up (−X); the separate axial inspection camera uses fixed in-deck +Z for roll. A shaft camera looking along X cannot obtain its roll from ship-up alone.
