# Orion: wider or longer cryocooler radiators?

![Cycles renders of wider and longer cryocooler panels and their position on the full ship](evidence/cryo-fin-area/Orion-Cryo-Fin-Area.webp)

[Editable Blender scene with the wider panels](../models/cryo-fin-area/Orion-Cryo-Fin-Area.blend) · [Geometry and ray counts](evidence/cryo-fin-area/cryo-fin-area.json)

The [orientation study](cryo-fin-study.md) placed a low-temperature panel above and below the magnetic section. Its 3.71 kW of direct radiation fell short of the illustrative 4.05 kW cryocooler load. Here, only panel area changes; the nose disk, coils, cryostats, mounts, cabin, and aft hot radiators are frozen. Only the two outward faces radiate in this calculation.

| Candidate | Active area | Direct to space at 275 K, ε = 0.90 | Margin over 4.05 kW | Minimum padded disk-shadow clearance at 2° |
|---|---:|---:|---:|---:|
| Original, 1.30 m wide, x = 12–18.20 m | 16.12 m² | 3.71 kW | −0.34 kW | 77 mm |
| Wider, 1.50 m wide, x = 12–18.20 m | 18.60 m² | 4.28 kW | +0.23 kW | 53 mm |
| Longer, 1.30 m wide, x = 12–19.30 m | 18.98 m² | 4.53 kW | +0.48 kW | 38 mm |

Neither candidate intersects the evaluated ship mesh in this dry-fit (the original panels were removed), including with a 0.10 m box expansion. The baseline uses the same sampling points and reproduces the original counts (47,233 and 47,428 clear rays from 60,000 per face). Each added patch also gets 60,000 cosine-weighted rays. The added side strips see about 78.8% open sky; the new aft strips see about 98.5%. Direct power is the sum of patch area × sky fraction × εσT⁴, treating deep space as cold. The warmer or cooler hardware in obstructed directions was not part of that power calculation. See [NASA's thermal-control overview](https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/).

I would prototype **the wider panels first**. They clear the illustrative direct-radiation target without taking the panels aft of the x = 18.5 m end of the fore longerons in Layout A. The longer panels buy another 0.25 kW but put the end 0.8 m beyond those longerons and leave less geometric shadow clearance. Neither variant has a designed 1 g attachment. Screen clearance here means a straight-line projection behind the ideal Ø8.2 m disk with a 2° flow tilt, not protection of the surrounding coils, a pointing specification, or a particle-transport result.

The wider option has little headroom. At the earlier illustrative 80 W of electricity per watt of 20 K lift, an extra ~2.9 W entering the cold stage would consume its entire 0.23 kW direct-radiation margin, all else equal. This is a sensitivity, not a prediction of heat leaking into the cold stage. Measure or bound the cryostat exterior temperatures and conductive paths, then model net exchange and close the load path across the cabin gap. The constant coil power and 1 g strength are not established by this study.

## Reproduce

Run from the repository root with Blender 4.3 and Pillow. The analysis treats the amber markup as part of the continuous plate, not as a seam or extra component. The tool writes both close-ups, the whole-ship view, the JSON report and the editable wider-panel scene.

```sh
blender -b -t 10 --python-exit-code 1 --python tools/check_cryo_fin_area.py -- \
  models/cryo-fins/Orion-Cryo-Fin-Study.blend /tmp/orion-cryo-fin-area
python tools/assemble_cryo_fin_area.py /tmp/orion-cryo-fin-area
```
