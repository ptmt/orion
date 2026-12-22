# Orion · Autonomous medical recovery

Orion’s fictional cell therapy repairs radiation injury and clears cancers. After successful treatment a crew member can tolerate a heavier radiation burst than before. **That extra tolerance wears off.** A crew member can still lose consciousness during the first exposure, and an extended radiation field can outlast the benefit. The ship keeps shielding, dosimetry and autonomous rescue available throughout the voyage.

For this planning run, assume 24 hours of enhanced tolerance after a completed cycle, with at least 72 hours between completions per person. These are adjustable story assumptions. The increase in tolerable dose is unspecified. A burst 12 hours after repair falls inside the window. At 30 hours the benefit has expired and the next cycle cannot finish for another 42 hours. Continuous exposure therefore remains a mission constraint.

## When nobody answers

1. Independent crew monitors detect that all four people are unresponsive. The ship maintains autonomous flight and suspends routine work. Rescue starts without a conscious operator or a ground command.
2. Three dedicated indoor robots retrieve the crew in parallel. Each brings a restrained patient to a waiting point outside the working trunk. Keep the trunk clear until the previous carrier has exited. The first carrier returns for the fourth person.
3. Admit one carrier at a time. Each berth takes over monitoring and automatically initiates the fictional repair cycle as soon as the unit and a kit are available. Close the water plugs after the final transfer.
4. Keep the ship under automatic control until crew readiness is independently confirmed. If therapy fails, continue monitoring and retry when available. If both entries are blocked, report the failed retrieval and keep tracking the crew at their locations.

### All four unconscious at minute zero

**With either trunk unavailable, all four patients reach their berths by minute 19 and D4 seals at minute 20.** That leaves one minute against the 21-minute target. The [nine scheduled cases](evidence/mission/medical-support.json) reserve one minute to dispatch, six per retrieval and three per transfer. Opening the working entry happens during retrieval. Each transfer reserves the entire trunk and shared aisle through docking and empty carrier exit. Allow one further minute to close and verify the plug.

| Patient | Carrier | Retrieval | Wait outside trunk | Exclusive transfer | Cycle ends if available |
|---|---|---|---|---|---|
| 1 | A | 1–7 | None | 7–10 | 70 min |
| 2 | B | 1–7 | 7–10 | 10–13 | 73 min |
| 3 | C | 1–7 | 7–13 | 13–16 | 76 min |
| 4 | A | 10–16 | None | 16–19 | 79 min |

The previous schedule assigned one carrier per trunk. Losing a trunk left a single carrier and delayed the fourth handoff to minute 37. Sharing the remaining trunk with two carriers brings that down to 22. Three carriers keep the aisle busy from minute 7 through minute 19. A fourth cannot shorten that sequence. These times assume space for two waiting carriers clear of the return path and a fresh pod available for carrier A’s second pickup.

| Case | Last berth occupied | D4 sealed | Last scheduled cycle ends |
|---|---:|---:|---:|
| Full availability or one trunk available | 19 min | 20 min | 79 min |
| One trunk and one carrier lost | 22 min | 23 min | 82 min |
| Only one carrier available | 37 min | 38 min | 97 min |
| Therapy offline for 48 h | 19 min | 20 min | 49 h |
| Permanent therapy loss | 19 min | 20 min | None |
| Both plugs stuck closed | No transfers | Already closed | None |
| Two kits left | 19 min | 20 min | 73 min for the second person. Two remain under observation. |
| Previous cycle ended 30 h ago | 19 min | 20 min | 42 h |

The schedule assumes the monitors, flight computer, carriers and entry drives survive a treatment outage. It makes no prediction of survival while waiting. The two-kit case uses arrival order solely to count stock. A completed cycle does not establish consciousness or fitness for duty. Each record keeps exposure, cancer outcome, tissue recovery and crew performance separate and unknown. The [rescue exposure trial](crew-radiation.md#exposure-during-rescue) compares individual dose budgets and temporary tolerance across these schedules using hypothetical rates.

## Incremental installation

All figures are fictional allowances per unit. Store 32 kits in each of two cabinets. Used supplies remain aboard. Reserve one spare berth module for replacement between events. The standby controller and spare module still need independent power and a demonstrated changeover.

| Item | Count | kg each | Packed m³ each | Standby W each | Peak W each |
|---|---:|---:|---:|---:|---:|
| Indoor carrier | 3 | 90 | 0.35 | 50 | 750 |
| D4 berth module | 4 | 45 | 0.15 | 25 | 800 |
| Monitor and controller | 2 | 12 | 0.04 | 50 | 100 |
| Spare module | 1 | 45 | 0.15 | 0 | 0 |
| Storage cabinet | 2 | 30 | 0.30 | 100 | 200 |
| Single-use kit | 64 | 2 | 0.008 | 0 | 0 |
| Powered entry mechanism | 2 | 60 | 0.12 | 25 | 800 |

The trial adds **827 kg and 3.232 m³**, with 0.60 kW standby and 7.65 kW peak electrical demand and equal warm heat. Kits cover 16 full-crew events if no kits are lost or used individually. Allow 30 minutes per week for inventory and automatic equipment checks, or 391.5 crew-hours over 15 years. The rescue sequence requires zero crew operators.

Charging all peak loads alongside the 48-camera ship’s repair load gives 52.91 kW electrical demand, leaving **2.09 kW** on the 55 kW emergency feed. Warm rejection reaches 55.96 kW. The static solver retains 1,408 m³ of working-fluid margin. The trial adds the entire package to retained mass with no credit against deck allowances. The baseline flight configuration stays unchanged.

## D4 transfer geometry

[Animated Blender assembly](../models/deck-briefs/Orion-D4-rescue.blend) · [Clearance results](evidence/deck-briefs/rescue.json) · [Blender probe](../tools/rescue_d4.py)

**Either trunk reaches all four berths in the furnished D4 model.** The trial starts with a person already secured inside a rigid pod. The two example transfers in the animation run in sequence. Frame 45 shows the entries open, frame 131 shows the lower berth handoff, frame 251 shows the upper handoff and frame 330 shows the plugs closed again. Playback time is illustrative.

| Gates and water plugs closed | Gates lowered and plugs parked |
|---|---|
| ![Both gates and the two 360 kg water plugs blocking entry](evidence/deck-briefs/rescue-closed.png) | ![Gates stacked below the openings and plugs parked toward the spine](evidence/deck-briefs/rescue-open.png) |

The [earlier access check](habitat-h2.md#two-ways-into-medical) removed the gates and plugs. Here the original 1.24 m gate bars would overlap the trunk posts during retraction. The trial shortens them to 1.10 m and stacks them below the opening. Each powered slide pulls the complete plug assembly 335 mm toward the trunk and shifts it 960 mm toward the spine. Both closed entries obstruct the pod as expected. The rail and motor boxes reserve space. Drive linkages, seals, gate guides and load paths still need design.

![D4 cutaway with one carrier inserting a pod at upper left and the first pod already at lower right](evidence/deck-briefs/rescue.png)

The 1.84 × 0.68 × 0.16 m carrier moves a 1.80 × 0.40 × 0.60 m pod down the trunk in ship XYZ. In the aisle the pod turns 90°, moves to the berth height and extends 1 m into the berth. The drive stays outside. The berth positions leave the pod suspended above the existing bedding. A positive docking latch must support it before the carrier releases.

The probe sweeps bounding boxes along each straight segment and encloses the full turn in a box spanning the pod’s diagonal. For each trunk it keeps the opposite entry closed and adds each delivered pod as an obstacle for later deliveries. All eight paths clear. The check uses nominal dimensions without a motion allowance. A 1.80 m external length also leaves the usable patient size unresolved.

### Next demonstration

Fit the patient and restraints, retrieve someone from a cabin and a workstation, and verify loaded docking and release at every berth. Repeat under both thrust directions and in coast with one controller disabled. Check power loss, plug seals and crew monitoring throughout. Time the full sequence with two waiting carriers, the empty return path and a pod reload. Verify the seal by minute 21 with each trunk blocked in turn. The geometry probe covers individual loaded paths only.

Regenerate the Blender evidence from the repository root with Blender 5.2.

```sh
blender -b models/deck-briefs/Orion-D2-D4.blend --python-exit-code 1 -P tools/rescue_d4.py
python3 -m unittest discover -s tools -p 'test_deck_details.py'
```

Run `python3 tools/medical_support.py` to regenerate the report and `python3 -m unittest discover -s tools -p 'test_medical_support.py'` to check the assumptions.
