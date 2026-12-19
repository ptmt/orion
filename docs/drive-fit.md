# Drive and source fit on the 115 m split hull

**The solid aft disk blocks the jet on all three hulls.** A 3.35 m radius opening clears the trial exhaust but leaves the center exposed during reverse flight. Keep the drive fit open pending a supported mount, protected braking path and actual module requirements. The film exterior and solver defaults are unchanged.

![Blender axial sections of the Ø19 trial showing separated source bays and the solid and open disk variants](evidence/drive-fit/section.png)

[Blender measurements](evidence/drive-fit/probe.json) · [Nine solver runs](evidence/drive-fit/comparison.csv) · [Input inventory](ship-inventory.md)

## Available space

Each reservation is an annulus around the existing spine. Distances are in metres from the forward screen. All dimensions below are trial allocations. The Blender probe found no surface intersections with the braced frame, inflated cells, core, H1 keepout, fins or disks. It tested both source sleeves at full circumference. The section hides surrounding components for readability.

| Reservation | Axial span | Radial span | Gross volume |
|---|---|---|---|
| Fictional nonmagnetic cartridges | 45.2–62.7 | 2.10 to guarded cell inner edge minus 0.15 | See table below |
| Ordinary partner | 63.1–80.6 | Same | Same |
| Local thrust mount | 110.4–110.9 | 2.10–3.25 | 9.66 m³ |
| Engine | 110.9–114.6 | 2.10–3.25 | 71.52 m³ |

The sleeves leave 0.18 m around the 1.92 m spine and 0.40 m between inventories. The forward sleeve starts beyond the aft diagonals. The mount starts 0.20 m after the fin ends. **The mount does not connect to the tapered spine.** A load path across that gap, feeds, service access, local shielding, dividers and failure separation must still fit. No mass credit is taken against the existing rails or pickups. Gross volume uses circular sections. The faceted Blender models check interference and sky exposure.

For the annular jet, use exit radii 2.25–3.10 m at x = 114.60 and 5° trial divergence on each edge. At the far disk face the outer edge needs 3.10 + 0.62 tan(5°) + 0.15 = **3.304 m** including guard. The 96-sided opening has a minimum radius of 3.348 m. The inner edge stays above 2.19 m before guard, outside the tapered core at the exit. The probe checks a conservative constant-width guarded envelope through the hole. This gives no allowance for plume scattering or steering beyond the stated geometry.

Keep the mass of the original small disk even with the opening. The [full-shadow alternative](r5-reverse-screen-budget.md) adds mass and still obstructs an axial jet if solid. The opening sacrifices reverse coverage even with a larger outer rim. No braking protection is credited.

## Coupled comparison

Hold one full cell trapped, 0.65c working-fluid exhaust, 0.50c cruise and 0.10 g. Reuse the [arithmetic test](ship-model.md) of 1 t/MN for engine plus mount and 5 kg per tonne of launch antimatter for both sets of storage hardware combined. These coefficients include any redundancy within their budgets. No rate or storage technology is established.

| Ø at 50% conversion | Gross m³ per sleeve | Required t per sleeve | Minimum payload t/m³ | Engine + mount t | Storage hardware t | Fixed margin t | Fluid margin m³ |
|---|---:|---:|---:|---:|---:|---:|---:|
| 17 | 656.81 | 719.09 | 1.095 | 4.15 | 3.60 | −59.93 | −265.91 |
| 19 | 937.70 | 848.02 | 0.904 | 4.90 | 4.24 | +1.04 | +4.61 |
| 19.5 | 1,013.88 | 882.74 | 0.871 | 5.10 | 4.41 | +14.18 | +78.84 |

Minimum payload density divides inventory by the **entire** sleeve volume. Any inaccessible fraction increases the density required in the remainder. For example, reserving half a sleeve as a fully empty backup doubles that requirement. No spare inventory is carried. A loss of access to either partner threatens braking. Independent feeds and failover remain unverified.

Trial two powered standby channels at 1 kW electric and 1.5 kW total warm rejection each, using the [auxiliary test](../tools/test_ship_model.py) totals. Both channels together draw 2 kW and reject 3 kW, including the electrical losses. The extra 1 kW is an assumed heat load with origin unresolved. One remaining channel would have only half the installed channel count. No single-channel takeover, supply, cooling capacity or endurance is demonstrated. Shield cooling is separate. **Thirteen inputs remain unknown**, including required packaged volumes. The measured reservations cannot establish those requirements.

At Ø19 the 50% trial needs 4.898 MN and 542.32 TW of jet power from 1,084.64 TW of source power at departure. The fate of the other 542.32 TW remains unresolved. The [thermal audit](ship-thermal-audit.md) applies. Repeating the 18 × 6 samples per fin face and 96 rays per sample with all reservations and the open disk gives the following margins under the existing 5 MW + 0.25 ppm load.

| Ø at 50% | Departure MW | Braking bank MW | Braking three fins MW |
|---|---:|---:|---:|
| 17 | +11.27 | +16.97 | +1.32 |
| 19 | +13.84 | +20.78 | +2.39 |
| 19.5 | +13.99 | +21.53 | +2.51 |

At 40% conversion every hull fails working volume, departure heat and damaged braking. At 60% Ø17 still fails working volume and the forward guard. The wider hulls clear the calculated screens at 50% and 60%. Empty failure fields in the CSV refer only to evaluated open-disk screens. No row establishes drive feasibility, crew protection or the ability to stop.

## Reproduce

Run from the root with Blender 5.2 and Python 3. The comparison can use the saved probe independently.

```sh
out=docs/evidence/drive-fit
B=${B:-blender}
"$B" -b -t 4 --python-exit-code 1 -P tools/probe_drive.py -- "$out"
"$B" -b -t 4 --python-exit-code 1 -P tools/render_drive.py -- "$out"
python3 tools/drive_fit.py > "$out/comparison.csv"
python3 -m unittest discover -s tools
```
