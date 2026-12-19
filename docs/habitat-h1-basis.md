# Habitat H1: transverse deck basis

**Status: geometric layout inputs; no habitable design is established.** The independent [H1 Blender trial](habitat-h1-previs.md) tests two of these decks and their camera orientation. Keep four crew and the authored Ø12 × 22 m shell. Orion's +X axis runs from nose to stern; at 0.10 g departure thrust apparent down is +X. Floors occupy YZ planes, and furniture, equipment and people stand with feet aft, heads toward the nose. Rooms on different decks are stacked along X. In coast there is no apparent down. A straight flip keeps aft down in ship coordinates during the braking burn; nose-forward braking reverses it. A departure render does not establish that the latter layout is usable under braking.

## First two-deck trial

Use the authored stations `x = 20.5, 23.5, 26.5, 29.5, 32.5, 35.5, 38.5 m`. The two-deck trial spans the galley (`x = 26.5…29.5 m`) and the adjacent medical/shelter level (`x = 29.5…32.5 m`); floors are at the larger-x end of each level. A 200 mm floor allowance leaves 2.80 m before fittings and liners. Keep the 0.78 m-radius centerline spine visible. Build at least one landing with a gated opening and handholds; don't imply an open fall path through several floors.

For world placement use `(x_floor − h, u, −v)` for local floor coordinates `(u,v)` and height `h`. Check the occupied direction of each floor, fixtures and the crew poses against −X. A galley eye-level camera starts near `x = 27.9 m`, looks toward the table and adjacent landing, and uses the projection of −X as screen up. Use a separate roll datum for near-axial shaft shots. In the first cutaway mark the apparent down arrow toward the stern. Don't try to stage a level sightline from the galley into stores on a different deck.

## What fits the empty geometry

| Test | Result | Still open |
|---|---|---|
| One or two axial trunks, each 1.24 × 1.50 m, at `(y,z) = (±2.20,0) m` | Near edge is 0.80 m from the spine surface. Far corner is 2.918 m from the axis, leaving 2.862 m on a 5.78 m guarded barrel radius. | Landings, door and guard clearances, cross-links, handholds, and actual protected access to shelter. |
| Carry a trunk to either hatch station | With 0.16 m radial reserve and the authored taper, the empty rectangle fits only about `x = 18.85…40.09 m`. The two end faces are at 18.5 and 40.5 m. | Forward and aft transitions. The centerline rod still crosses the authored forward hatch; don't hide it and call that a fit. |
| Move the 0.80 × 1.00 × 1.77 m equipment mock-up along an empty trunk | With the 1.77 m dimension along X, nominal cross-section clearances are 0.22 and 0.25 m per side. | Keep these distinct from entry into the trunk, landing and door clearance, restraint/handling, and getting the equipment to stores. |

These are comparison dimensions, not a human-factors standard. Do not copy the longitudinal aisle, furnishings or camera roll from [H0](habitat-h0.md). Leave the film exterior untouched.

## Separate fall protection, radiation shelter and pressure refuge

The galley landing gate is a fall guard, not a seal. The adjacent room is **medical / proposed radiation shelter**, not a pressure-safe refuge. Two access trunks can offer alternate routes without providing independent atmospheres. Keep any pressure-boundary comparison in a separate layer so the first galley view does not imply it is fitted.

An off-spine medical room trial can reserve `y = −3.20…+3.20 m`, `z = +1.15…+3.85 m` on the `x = 29.5…32.5 m` level. The rectangular keep-out is 17.28 m² in plan and at most 48.38 m³ at the nominal 2.80 m height. It clears the bare spine by 0.37 m and the guarded circle by about 0.77 m at its farthest corner. Start the two door-position trials at `y ≈ ±2.20 m` on the lower-z wall. The shaft ends at `z = 0.75 m`; the 0.40 m gap to the wall is not a landing. Test each approach with the other blocked, including a helper, equipment, gate travel and a route to the bed. These are keep-outs, not a pressure vessel shape or evidence of evacuation clearance.

For scale, if the full 5.78 m-radius deck were made a sealed barrier, a **70 kPa differential** would put **7.35 MN** on the closed assembly. A sealed 1.24 × 1.50 m opening carries **130 kN** of that reaction. Use pressure difference times projected area; do not add the hatch force again to the full assembly or enter either figure as net ship thrust. The numbers are not a cabin atmosphere choice or a structure/operability check. If a separate pressure refuge is pursued, identify its own boundaries, closures, penetrations, mounts, independent supplies and duration before adding a mass or survival credit. [NASA's safe-haven trade](https://ntrs.nasa.gov/citations/20170012311) is a method reference for the distinction, not a requirement for Orion.
