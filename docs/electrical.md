# Orion electrical consumer inventory

**Allow about 40 kW for an average coast day, 53 kW at brake onset and 67 kW if repairs overlap a medical emergency with every virtual window lit.** These are estimates at the generator terminals for four people. The largest uncertainty is the equipment still to be specified. The [selected mission](mission-study.md#energy-cooling-and-frame) retains its existing 60 kW continuous and 55 kW emergency assumptions.

[Load by consumer and operating mode (CSV)](evidence/mission/electrical.csv) · [Calculation](../tools/electrical.py) · [Power and cooling roadmap](roadmap.md#power-generation-and-thermal-management)

## What do all the screens cost?

The [habitat tour](../film/shots/habitat_fit.py) has eight virtual windows covering **17.73 m²**. D1 alone accounts for 45% of that area. The four D2 privacy screens are sliding partitions. The tour replaces the original D1 and D5 wall displays, so the inventory charges only the replacement windows there.

| Deck | Virtual windows | Size of each, m | Total area, m² | All lit, kW | Work shift, kW |
|---|---:|---|---:|---:|---:|
| D1 desks | 1 | 5.54 × 1.43 | 7.92 | 2.87 | 2.87 |
| D2 bunks | 4 | 1.93 × 0.48 | 3.71 | 1.34 | 0.35 |
| D3 lounge | 1 | 3.75 × 0.91 | 3.41 | 1.24 | 1.24 |
| D5 exercise | 2 | 1.32 × 1.02 | 2.69 | 0.98 | 0.01 |
| **Total** | **8** | | **17.73** | **6.43** | **4.47** |

Use a commercial OLED as a scale reference. [LG’s 55EF5K specification, page 7](https://media.us.lg.com/m/50815100d1a9e5ea/original/55EF5K-Spec-Sheet.pdf#page=7) lists 309 W typical and a 1.2249 × 0.6962 m landscape enclosure. Scaling by enclosure area gives **362 W/m²**. Orion’s brightness, image content, tiling, electronics and lifetime still need testing. At an illustrative 200 W/m², all eight draw 3.55 kW. The [earlier room cases](../tools/mission_trials.py) assigned 130 W live or 200 W simulated to each panel regardless of size. The flight model allowed 250 W each during repair, or 2 kW total.

- **Work** runs D1, one cabin and D3. Five blank panels draw 5 W each. Running both exercise windows adds about 0.97 kW at the panels.
- **Sleep** keeps one cabin window at 40% power and blanks the others, using 0.17 kW. Blanking all eight during rescue leaves 0.04 kW.
- **Task displays** have a separate 0.50 kW work allowance. Budget 50 W each for three D1 and four D2 workstations, plus 150 W shared by mess, medical, maintenance and wired fallback displays. Retain 100 W for essential displays at night or during rescue. This excludes the medical kit’s own monitors, already charged to D4. The [crew controls](cameras.md) and alarms must work with all virtual windows blank.

Together the screens use about **4.97 kW during work** and **6.93 kW with all windows lit**, before distribution losses. Budget their input power as room heat until measured. Blanking the virtual windows during the overlap case saves 6.72 kW at the generator, leaving demand near 59.83 kW. Screen control alone cannot restore the worn 57.69 kW normal supply.

## What else runs during braking?

| Consumer group | Routine brake onset, kW | Basis |
|---|---:|---|
| Air and oxygen, water and sanitation, ventilation and humidity | 11.00 | Trial split of 5 + 3 + 3 |
| Warm pumps, aft hot pumps, drive feeds and valves | 6.00 | Trial split of 1 + 3 + 2 |
| Flight computers, navigation, communications, science and crew computing | 5.50 | Trial split of 2 + 1.5 + 2 |
| Lighting, food storage, galley, exercise and workshop | 4.50 | Work shift allowances |
| Windows and task displays | 4.97 | Tour dimensions and assumed usage above |
| Cameras, network and 14 exterior robots | 4.61 | [86-camera retrofit](mission-study.md#camera-and-rail-retrofit) on standby |
| Forward shield refrigeration and habitat winding controls | 6.00 | [4 kW refrigeration](mission-study.md#energy-cooling-and-frame) plus [2 kW controls](habitat-magnets.md) |
| Cartridge standby | 2.00 | [Two channels](drive-fit.md) |
| Medical and rescue system | 0.60 | [Standby](medical-support.md), rising to 7.65 kW in rescue |
| Forward coolant pumps | 5.04 | [Brake loop](hot-return.md) recalculated with winding and medical mass |
| **Equipment total** | **50.21** | Before distribution losses |
| **Generator output** | **52.86** | Assume 95% delivery to consumers |

The 11 kW life-support allowance uses a rough comparison with the six-person lunar habitat estimate of 16 kW in [Microgrids for Extraterrestrial Habitats, table 2](https://ntrs.nasa.gov/api/citations/20250002250/downloads/Main%20Manuscript.pdf?attachment=true#page=4). Scaling by crew count gives 10.7 kW. The split and the other new allowances are design assumptions. Airflow through six decks, water recycling and equipment duty cycles could change them substantially.

## Operating cases

The table compares required output with the two alternative supply ratings after the [flight model’s](../tools/mission.py) annual loss of 0.5% of initial rating. Each row samples the start of its phase. Positive margins are spare power. All entries are kW.

| Case | Required | Normal margin | Emergency margin |
|---|---:|---:|---:|
| Departure, work shift | 47.56 | +12.44 | +7.44 |
| Coast, work shift | 43.87 | +14.53 | +9.67 |
| Coast, sleep shift | 32.72 | +25.69 | +20.82 |
| Coast, one furniture robot active | 44.92 | +13.48 | +8.61 |
| Braking, work shift | 52.86 | +4.83 | +0.03 |
| Braking with repair and charging | 57.07 | +0.62 | −4.18 |
| Braking with repairs, all windows and peak medical | 66.55 | −8.86 | −13.67 |
| Braking with peak medical after shedding loads | 49.83 | +7.86 | +3.06 |

A coast day with 16 hours of work and eight hours of sleep needs **964 kWh**, averaging **40.15 kW**. This excludes repairs and changeover. The overlap case tests what happens before automatic controls respond. During rescue, suspend external repairs and charging, blank scenery, pause cooking, exercise, workshop and nonessential processing, and reduce lighting and task displays. Keep the flight computer, cameras, communications, medical system, cooling and life support running.

## Generator sizing

**Compare a 100 kW primary source with smaller options.** At year 15 the model retains 92.5% of the initial rating. To cover the 66.55 kW overlap with an illustrative 20% extra output at that age requires 86.3 kW initially. Increasing the new equipment allowances by 25% raises overlap to 73.79 kW and that starting rating to 95.7 kW. These are sizing sensitivities. The actual brake onset occurs in year 7.70.

An independent supply covering the reduced rescue load under the same 20% and 15-year assumptions would start at **64.6 kW**. The existing 55 kW emergency assumption has only 3.06 kW spare at brake onset. Raising the new allowances by 25% pushes rescue to 55.62 kW, above the 52.88 kW then available. Measure the essential loads and switching time before sizing backup storage.

## Accounting and open loads

- The [original 48-camera repair case](../tools/mission.py) totals 45.26 kW from 30 kW unallocated, 2 kW for windows, 3.26 kW for cameras and robots, 4 kW for repair and charging, 2 kW cartridge standby and 4 kW refrigeration. The inventory **replaces** the 30 kW and flat panel terms. It keeps existing service rates and adds 1.35 kW for 38 more cameras and a network upgrade. The CSV also gives the 48-camera alternative.
- The [pump model](../tools/hot_return.py) uses the 48-camera ship with the filled brake circuit, winding and medical payloads. The camera retrofit and new consumer estimates are electrical adjustments only. Their mass and cooling feedback still need a coupled flight run. The two optional lock modules, additional inspection heads, scout drones and optical defense are outside this case.
- Generator self-consumption, transmitter bursts, magnet switching and recharge, motor starts, exchanger pressure losses, freeze protection and battery recharge after a fault remain unpriced. The 25% sweep varies only the new equipment allowances. It does not bound these unknowns or the display, medical and existing subsystem rates.
- Propulsive jet power, converter heat deposition and the provisional **5 MW thermal** allowance are separate from electrical demand. A generator design must assign fuel, conversion losses and waste heat to their actual sinks.

Run `python3 tools/electrical.py` from the repository root to regenerate the CSV. Run `python3 -m unittest tools.test_electrical` to check the display area, original budget, operating cases and saved results.
