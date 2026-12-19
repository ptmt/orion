# Smaller brakes without a flip

**Keep the shield pointed forward.** Four outlets behind its rim exhaust forward and outward. Opposite outlets cancel transverse force in the balanced case. The aft engine shuts down after acceleration. Removing the reverse disk clears its jet and saves the [disk charge](ship-inventory.md). The ship never turns around in this trajectory. Apparent gravity aboard still reverses during braking, so H1 needs both orientations.

**Carry the 20° option into the next mount study.** Place the outlets 6 m behind the shield front face. On Ø19.5 × 115 m at 0.50c, start braking at 0.05 g axial, hold thrust as mass falls and throttle back at 0.10 g. The trip takes 13.32 onboard years. The four brakes together need 0.926 MN at onset versus 4.964 MN for departure. A smaller thrust rating does not establish a smaller physical engine.

![Matched Blender sections showing a 30 degree rim strike and three layouts that clear the nose disk](evidence/fore-drive/section.png)

[54 Blender placements](evidence/fore-drive/geometry.json) · [774 comparisons](evidence/fore-drive/comparison.csv) · [Speed limits](evidence/fore-drive/limits.csv) · [Opposing pair loss](evidence/fore-drive/pairs.csv)

## Why 0.05 g and 45° need a change

1. **Distance.** At 0.10 g departure and constant 0.05 g braking, reaching 0.50c takes 1.499 ly and stopping takes 2.997 ly. The two legs exceed 4.37 ly by 0.126 ly. The minimum constant brake is 0.05219 g just to fit the distance. Even 0.055 g takes 15.25 onboard years including coast. Lowering speed to the no-coast maximum of 0.49431c still exceeds the 15-year stores plan. These accelerations are axial. If 0.05 g describes the total nozzle force per unit mass, only 0.03536 g is axial at 45°.
2. **Propellant.** At 45° only 70.7% of thrust slows the ship. A 20° cant delivers 94.0%. At fixed cruise speed, throttling down reduces peak power but does little for propellant. The same change in rapidity still has to be delivered. Even after switching to variable acceleration, 45° at 0.50c is short 1,285 m³ of working fluid on Ø19.5 with one trapped cell. It also exceeds the ideal frame and departure heat screens.
3. **Clearance.** The 45° geometry itself works in the proxy. At x = 2.25 m it clears the rim by 521 mm including the plume guard. Moving farther behind the shield allows a shallower angle. At x = 6 m, 20° clears by 169 mm. The assumed outlet size and plume spread need a drive design.

## Alternatives on Ø19.5 × 115 m

All rows start with 0.10 g departure and use 50% conversion. The arrow denotes constant thrust from the listed onset g until the ship reaches the cap, followed by throttling to hold that cap. Margins include the trial hardware charges. Each fault row sizes a fresh departure inventory.

| Cant | Cruise | Brake g | Trapped cells | Onboard years | Total brake MN | Remaining fixed t |
|---|---:|---|---:|---:|---:|---:|
| 20° | 0.50c | 0.06 constant | 1 | 14.84 | 1.112 | 26.43 |
| 20° | 0.50c | 0.04 → 0.10 | 1 | 13.76 | 0.741 | 26.82 |
| 20° | 0.50c | 0.05 → 0.10 | 1 | 13.32 | 0.926 | 26.62 |
| 20° | 0.46c | 0.05 → 0.10 | 2 | 13.68 | 1.012 | 29.51 |
| 45° | 0.44c | 0.05 → 0.10 | 1 | 13.77 | 1.444 | 18.03 |

The 0.04 g start leaves only 0.190 ly of coast compared with 0.702 ly for 0.05 g. The latter leaves more room to begin braking early. On Ø19 the 20° / 0.05 → 0.10 g single-cell case at 0.50c leaves 10.08 t. Ø17 fails the inherited 150 mm forward guard even where individual nozzles clear.

For 0.05 → 0.10 g on Ø19.5, the upper tested speed is capped at 0.50c. Bisection finds the other limits between 0.30c and 0.50c before checking duration. Figures near a boundary have effectively no spare margin.

| Cant | First clear x (m) | One cell (c) | Shared slot (c) |
|---|---:|---:|---:|
| 20° | 6.00 | ≥0.5000 | 0.4670 |
| 25° | 4.00 | 0.4997 | 0.4596 |
| 30° | 4.00 | 0.4898 | 0.4502 |
| 35° | 2.25 | 0.4776 | 0.4386 |
| 45° | 2.25 | 0.4447 | 0.4076 |
| 55° | 2.25 | 0.3897 | No overlap with 15 years |

The full sweep also varies departure acceleration, efficiency, speed and trapped inventory. Of the constant 0.05 g rows with at least one trapped cell, only the Ø19 / 20° / 0.46c trial with 0.15 g departure and 60% conversion cleared the selected screens. Its 14.99 years leave little stores margin. This changes two assumptions beyond the baseline.

## Loss of one balanced pair

At 20° and 0.50c on Ø19.5, losing one pair at brake onset reduces 0.05 g to 0.025 g if the remaining pair cannot throttle up. Stopping now needs 4.286 ly instead of 2.170 ly. Even eliminating the entire coast would leave a 1.414 ly deficit. A single unopposed outlet would also produce a lateral force.

Give **each pair the full braking rating** and run both at half capacity initially. Repricing the extra hardware raises total engine and mount mass from 5.89 to 6.83 t. Each surviving outlet must then carry 464 kN including 159 kN inward. The screen leaves 25.65 t with one trapped cell at 0.50c, or 28.46 t with two at 0.46c. These assume instantaneous balanced transfer, unchanged efficiency and independent supplies. No transient, failed-open jet, common feed loss or enlarged housing has been tested.

## Model and limitations

- [Blender probe](../tools/probe_fore_drive.py) uses four azimuths 30°, 120°, 210°, 300° at radius D/2 − 0.60 m. Repeat the [old fit assumptions](brake-fit.md) of 0.15 m aperture radius, 10° plume half-angle, 100 mm normal guard and 0.26 × 0.75 m housing radius and depth. Test 24 m of jet, 1° shadow and 150 mm housing allowance. The rim test and mesh contacts agree on 42 clear and 12 rejected placements. Sky rays include the source sleeves, aft engine, braces and bounding boxes spanning all fore housings. They exclude feeds, mounts and exhaust heating.
- [Solver](../tools/ship_model.py) uses rapidity Y = atanh(cruise speed / c). For exhaust speed v in c units, Lorentz factor γ and conversion η, set k = (γ − 1)/η and s = (1 + k)/(γ v cos θ). Braking mass ratio is exp(sY). Departure uses θ = 0. At rapidity shed u the constant-thrust acceleration in g is min(g cap, g onset × exp(su)). Integrate ship time with c du / acceleration and distance with c sinh(Y − u) du / acceleration. Subtract the two burn distances before adding coast time.
- [Sweep](../tools/fore_brake.py) charges 1 t/MN on the sum of rated departure and brake thrust, plus 5 kg/t of antimatter for combined storage hardware. It retains the [drive trial](drive-fit.md) standby and warm loads. Engine power uses total thrust. Frame screening uses peak axial force. For the 20° / 0.50c / 0.05 → 0.10 g single-cell case on Ø19.5, departure, bank and damaged-bank heat margins are +23.97, +48.35 and +28.57 MW. These remain [thermal sensitivities](ship-thermal-audit.md).
- Thirteen inputs remain unknown. The source and working-fluid paths to the nose, actual thrust transfer to the spine, cartridge fit, erosion, radiation, trim and stores mass are open. The next geometry test should size the independent fore pickups for the surviving pair and trace their feeds past H1. Keep the existing film model unchanged.

## Reproduce

Run from the root with Blender 5.2 and Python 3. The saved geometry suffices for the numerical reruns.

```sh
out=docs/evidence/fore-drive
"${B:-blender}" -b -t 4 --python-exit-code 1 -P tools/probe_fore_drive.py -- "$out"
python3 tools/fore_brake.py > "$out/comparison.csv"
python3 tools/fore_brake.py --limits > "$out/limits.csv"
python3 tools/fore_brake.py --pairs > "$out/pairs.csv"
python3 tools/fore_brake.py --full > renders/fore-drive-full.csv
python3 -m unittest discover -s tools
```
