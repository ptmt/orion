# Fore brake supports and fuel access

**Keep the Ø19.5 m twin-header trial for the next isolation check.** With one full cell trapped at 0.50c it retains 15.85 t for all unpriced additions. Losing a whole slot at 0.50c still fails. At 0.46c, sizing for the slot loss leaves 18.65 t. These results assume successful isolation and a full opposing pair available after a fault.

![Blender view of the forward spine, four braced outlets, H1 and two separate rings reaching the forward tanks](evidence/fore-pickups/assembly.png)

[Direct routes](evidence/fore-pickups/fit.json) · [Direct loads](evidence/fore-pickups/loads.csv) · [Twin headers](evidence/fore-pickups/headers.json) · [Header loads](evidence/fore-pickups/header-loads.csv)

## Why the first routes fail

Keep the [four 20° outlets](fore-drive.md) 6 m behind the shield. Each has a separate source corridor to the forward face of the cartridge sleeve and a second route for ordinary working fluid. On the first layout the four fluid routes reach four different forward cells. At Ø19.5 and 0.50c, braking alone requires 742.00 t usable. Four full cells hold 499.68 t. Losing one pair leaves only two direct connections. Even with perfect valves the first layout needs additional feed paths.

The second layout runs one ring per opposing pair. The 30°/210° pair uses x = 38 m and radius 7.25 m. The 120°/300° pair uses x = 39.3 m and radius 7.65 m. Each ring has its own branch to each of the 12 forward cells, offset ±0.25 m tangentially from the cell axis. The first 12 branches and second 12 terminate at separate places on the same cells. A breach affecting both ports remains possible.

- Both larger hulls clear the tested meshes. The [Blender probe](../tools/probe_headers.py) checks the expected junction contacts, the other routes, bracing, H1 fittings, inflated tanks, source and engine envelopes, shield and guarded plumes. The 100 mm service radius reserves space along each route. The twin-header trial on Ø17 violates the forward shadow allowance by 93 mm and intersects H1 fittings.
- Contacts at the 50 mm inflated tank surfaces identify interfaces. Pipe bores, fittings and shutoffs are absent. The source routes stop at the cartridge envelope. Delivery from the separate partner sleeve remains open. The render cuts the tanks at x = 44 m and hides the source sleeves.
- Assume departure draws down the healthy aft halves first and leaves braking inventory forward. One isolated cell or a shared axial slot can remove one of the twelve forward halves. At Ø19.5, 11 remaining fronts hold 1,374.13 t versus 744.85 t needed for the single-cell case or 767.30 t for the slower slot case. This is a capacity comparison. It does not show that a particular fault and draw sequence leaves the necessary fluid accessible. The full departure feed network is still missing.

## Loads and mass feedback

At the back of each outlet, two ideal pinned tubes terminate on the spine at x = 3 and 13 m, radius 1.20 m. Balance the surviving outlet's axial and inward force against the two member directions. The forward tube takes tension and the rear tube compression. Use the [frame study](r5-frame-audit.md) aluminium proxy, 70 GPa and 2,700 kg/m³. Compare π²EI/L² for the compressed arm against its axial force. This in-plane triangle lacks out-of-plane restraint. Joint geometry, eccentricity, shear transfer to the spine, fatigue and local shell buckling are unresolved.

The [sweep](../tools/fore_pickups.py) tests Ø380 mm tubes with 4, 6, 8, 10 and 12 mm walls and 5, 15 or 30 kg/m of installed service route. These are sensitivity inputs. Retain the earlier 1 t/MN engine allowance for both full-rated pairs and the aft engine, treating the new long arms and distribution runs as extra stock. Add 25% of tube mass for joints. The old allowance has no itemized mount credit, so this may overcharge the interfaces.

| Hull and cruise | Trapped | Fixed margin t | Fluid margin m³ | Surviving outlet kN | Rear Euler ratio |
|---|---:|---:|---:|---:|---:|
| Ø19 at 0.50c | 1 | −0.58 | −2.81 | 454 | 2.95 |
| Ø19.5 at 0.50c | 1 | +15.85 | +76.22 | 472 | 2.69 |
| Ø19.5 at 0.50c | 2 | −135.05 | −649.58 | 573 | 2.21 |
| Ø19.5 at 0.46c | 2 | +18.65 | +70.70 | 514 | 2.47 |

The table uses 10 mm walls and 15 kg/m. On Ø19.5 the eight arms weigh 2.32 t, joints 0.58 t and 460.43 m of routes 6.91 t. At 0.50c with one trapped cell, the forward and rear loads are 266 kN tension and 518 kN compression per surviving outlet. The remeasured sky gives +21.38 MW at departure, +47.87 MW on one brake bank and +28.09 MW with three fins under the [existing heat assumptions](ship-thermal-audit.md). Doubling route mass per metre to 30 kg/m leaves 8.94 t of fixed margin.

**Next test.** Place isolation hardware at all 24 branches. Simulate a closed branch, leaking ring, shared cell loss and failed pair during drawdown. Verify the healthy ring can deliver the full rate without draining through the disabled one. Dividing the entire 15.85 t by 24 gives only 660 kg per branch before any other unpriced additions. No valve or pump rating follows from this bound.

## Reproduce

Run from the root with Blender 5.2 and Python 3. The numerical sweeps use saved probe results.

```sh
out=docs/evidence/fore-pickups
B=${B:-blender}
"$B" -b -t 4 --python-exit-code 1 -P tools/probe_pickups.py -- "$out"
"$B" -b -t 4 --python-exit-code 1 -P tools/probe_headers.py -- "$out"
"$B" -b -t 4 --python-exit-code 1 -P tools/render_pickups.py -- "$out"
python3 tools/fore_pickups.py > "$out/loads.csv"
python3 tools/fore_pickups.py --headers > "$out/header-loads.csv"
python3 -m unittest discover -s tools
```
