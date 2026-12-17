# Orion R5: working mass and antimatter bounds

**Result for first arrival, 0.50c cruise, 0.10 g and self-contained braking:** even with perfect energy-to-jet conversion, the idealized straight/flip and canted controls need roughly **779–1,020 t of reaction mass** and **60–79 t of antimatter**. These are mass-energy bookkeeping results for two hypothetical trajectories, not a way to produce, store, or handle antimatter, and not a flight-ready fuel budget.

![Sensitivity of liquid hydrogen volume and antimatter mass to conversion efficiency](r5-propellant-budget.svg)

## Departure load and braking reserve

Both trajectories use the same illustrative post-brake mass of 112.45 t and a physical exhaust speed of 0.50c in the ship frame. **Efficiency** is the fraction of total annihilation energy that becomes jet kinetic energy. Non-jet energy in this sensitivity escapes with zero net momentum in the instantaneous ship frame; if that assumption fails, these rows do not apply. This says nothing about whether it actually escapes past the ship without depositing heat or irradiating it.

| Efficiency | Brake attitude | Departure mass, t | Working mass, t | Working volume as LH₂, m³ | Antimatter at departure, t | Of which still aboard at brake onset, t |
|---:|---|---:|---:|---:|---:|---:|
| 100% | Straight / flip | 1,012 | 779 | 11,004 | 60.3 | 15.1 |
| 100% | Nose-forward cant | 1,290 | 1,020 | 14,402 | 78.9 | 21.3 |
| 75% | Straight / flip | 1,116 | 832 | 11,755 | 85.8 | 20.7 |
| 75% | Nose-forward cant | 1,438 | 1,099 | 15,525 | 113.4 | 29.4 |
| 50% | Straight / flip | 1,358 | 952 | 13,440 | 147.2 | 32.9 |
| 50% | Nose-forward cant | 1,789 | 1,280 | 18,080 | 198.0 | 47.5 |
| 25% | Straight / flip | 2,448 | 1,442 | 20,374 | 446.3 | 78.8 |
| 25% | Nose-forward cant | 3,439 | 2,055 | 29,023 | 635.8 | 119.4 |

These are net consumables only. An equal mass of ordinary matter is required to pair with the antimatter and is already included in departure mass, **not** in the working-mass volume. The illustrative working-mass density is 70.8 kg/m³ for liquid hydrogen ([IMO physical-property table](https://wwwcdn.imo.org/localresources/en/KnowledgeCentre/IndexofIMOResolutions/MSCResolutions/MSC.420%2897%29.pdf#page=8)). If the same working mass could be carried as a water-density liquid (1,000 kg/m³), the perfect-conversion working volume would instead be about **779 or 1,020 m³**. This compares densities, not propellant performance or compatibility. No ullage, tank, cryogenic equipment, containment, backup fuel, or new rear shield is included. No storage density is assigned to antimatter.

Even a completely filled cylinder 56 m long and 10 m in diameter is only **4,398 m³**: a generous bounding envelope, not Orion's internal volume. Liquid hydrogen would need 2.5–3.3 times this volume at perfect conversion, before the ordinary annihilation partner or any equipment. At 0.45c with the same assumptions, it still takes about **8,185 m³ and 44.8 t antimatter** (straight/flip), or **10,466 m³ and 57.3 t** (cant). Liquid hydrogen does not fit the existing silhouette even in this idealization. A denser working fluid changes the volume constraint, not the required relativistic jet energy.

## Reproduction and limits

For expelled working rest mass dW at 0.50c, its jet kinetic energy is (γₑ−1)dW c². Annihilating dA of antimatter plus the same ordinary mass supplies 2 dA c² before losses. Thus dA/dW=(γₑ−1)/(2η), where η is conversion efficiency. Total vehicle mass lost is dW+2dA, so effective axial momentum per unit lost rest energy corresponds to u/c = γₑ βₑ cos θ / [1+(γₑ−1)/η]. For each constant-attitude powered leg the mass ratio is exp[atanh(β_cruise)/(u/c)]. The total mass ratio is the product of the two legs; using only the brake leg gives the brake-onset reserve. Lower efficiency increases the required departure mass as well as the energy bill per tonne of exhaust. It is not sufficient to divide the 100%-row antimatter mass by η.

100% is the mathematical best case *for this working-mass architecture*, not a bound for all engine families. Lower efficiencies are hypothetical sensitivities, not predictions. See the [architecture trade](r5-propulsion-trade.md) and [radiation check](r5-drive-radiation.md) before treating any loss channel as acceptable.

## Exhaust speed sensitivity

Physical exhaust speed is not the ship's cruise speed. This control keeps cruise at 0.50c, efficiency at 50%, arrival mass at 112.45 t and the nose-forward cant at 35°. As above, unconverted energy is assumed to leave with zero net momentum in the ship frame. The main chart instead varies efficiency at fixed exhaust speed.

| Physical exhaust | Departure mass, t | Working mass, t (also m³ at 1,000 kg/m³) | Antimatter at departure, t | Working mass at brake onset, t | Antimatter at brake onset, t | Departure jet kinetic power, TW |
|---:|---:|---:|---:|---:|---:|---:|
| 0.50c | 1,789 | 1,280 | 198.0 | 307 | 47.5 | 140.9 |
| 0.65c | 1,153 | 637 | 201.4 | 179 | 56.5 | 125.2 |
| 0.866c | 930 | 273 | 272.6 | 82 | 82.3 | 157.9 |

The 0.65c row roughly halves the working volume at fixed density but needs more antimatter at brake onset. Liquid hydrogen would still require about 9,000 m³. At water-like density even an unobstructed 6 m circular barrel would need 22.5 m of length for the working mass alone. Neither proxy is usable tank capacity. At 50% conversion, non-jet power equals jet kinetic power. Allowing 33.2 MW of illustrative spare heat rejection in the 0.65c case would allow only about 0.27 ppm of the non-jet output to end up as onboard heat, before any jet interception. This is not a radiation dose estimate or a cooling closure.

At fixed efficiency the wet-mass optimum of this model maximizes γβ/[1+(γ−1)/η]; it occurs at β=√[1−(1−η)²]. At 50% this is 0.866c. That row minimizes total departure mass but increases both peak departure jet power and the supply of antimatter relative to the 0.65c row. It is not a propulsion recommendation.

## Dense working mass and external tank exposure

Use **1,000 kg/m³** as the working density for the next layout comparison, not as a decision to fly water or proof of engine compatibility. Interior or shield-shadowed modules are the first candidate; side pods outside the shield shadow are a separate exposed candidate. These are working-mass tanks only, not the energy source or its containment.

| Canted braking at 0.50c cruise | Net working volume at 1,000 kg/m³ | Length of each of two unobstructed Ø4 m cylinders |
|---|---:|---:|
| 0.50c exhaust, ideal conversion | 1,020 m³ | 40.6 m |
| 0.50c exhaust, 50% conversion diagnostic | 1,280 m³ | 50.9 m |
| 0.65c exhaust, 50% conversion diagnostic | 637 m³ | 25.4 m |

The last column is volume divided by total circular section, not fitted capacity: no endcaps, ullage, insulation, mounts, access, independent shielding, source inventory, or interference with radiators. The same two Ø4 m cylinders, 40 m each, carry only about 71 t of liquid hydrogen. External placement does not rescue that density without changing the overall size.

**Neutral does not mean immune.** Neutral tank contents do not receive the same magnetic deflection as free ions. Nevertheless, incoming fast ions can deposit energy in walls and contents and generate secondaries; neutral interstellar hydrogen is not swept aside by an ion-deflection field before interacting with material. Dust is a separate impact and erosion load. See [Hoang et al.](https://iopscience.iop.org/article/10.3847/1538-4357/aa5da6); [NIST PSTAR](https://physics.nist.gov/PhysRefData/Star/Text/PSTAR.html) covers proton stopping, not full secondary transport.

For scale only, at 0.50c hydrogen nuclei carry 145 MeV of kinetic energy in the ship frame. At a hypothetical 1 hydrogen nucleus/cm³ at rest in the ambient frame, the unshielded normal incident kinetic-energy flux is about 4 kW/m² in the ship frame. Two fully exposed Ø4 m cap projections would intercept about **0.10 MW** of incident kinetic power in that example. This is not tank heating, a route density measurement, or an impact probability; charged fraction, magnetic deflection, wall interactions and dust are not modeled. A perfectly aligned cylindrical side is nearly grazing, but cap projections do not vanish, and attitude, nearby scattering and secondaries expose additional surfaces. A 180° flip trades which end is exposed.

Next layout check: get *usable* protected volume from the loaded geometry first. Only use unshadowed pods as a controlled comparison with local protection, a lost-pod/isolation case that preserves enough propellant to stop, and a check for blocked radiator view. Compare the net mass and envelope cost to extending shield coverage; do not credit survival just because the tank is not carrying crew. No change to R5 shield diameter, pod geometry, or engine yet.

## Protected braking reserve: an analytic ceiling, not a fit

Consider the 0.65c physical-exhaust and 50% conversion diagnostic at unchanged 0.50c cruise and 35° cant. It needs approximately 637 m³ of working mass at departure but only 179 m³ at brake onset at 1,000 kg/m³. Those inventories are separate layout problems.

- **Two protected round tubes cannot carry this departure inventory in the toy geometry.** For a 5 m nose disk, 1° geometric shadow and 0.10 m radial guard, use R(x) = 4.9 − x tan(1°) as the shadow radius. With an illustrative central r = 2 m keep-out, two circular side tubes tapering to remain tangent to both radial limits have at most 518 m³ over the entire 56 m. Two constant tubes sized at the aft end give 325 m³. Both grant all stations and ignore real hardware and end caps. This bound applies only to the two-round-tube architecture under these assumptions and is not a bound for an annular or distributed tank system.
- **Four inter-fin reserve cells are worth screening, but they are not fitted.** The [R5 hot bay](r5-layout.md) runs x = 26.20–51.20 m. Four rounded capsules on alternate sector centrelines (57.5° + 90° × i), with axes at r = 3.003 m, Ø2.006 m, and 25 m capped length, yield about 69.2 m³ each at a hypothetical 90% fill, before walls and services. The thin radial planes have about 146 mm analytical clearance; the capsules are tangent to the central and shadow limits, so they have no spare radial tolerance. The 277 m³ total exceeds the 179 m³ diagnostic but does not fit the 307 m³ nominal brake reserve of the original 0.50c exhaust / 50% conversion row. Two cells hold only 138 m³.
- **A tank isolated with liquid trapped aboard is worse than a physical loss.** Three remaining cells offer at most 208 m³. If the fourth cell's working mass leaves the vehicle, that exceeds the 179 m³ nominal working-only requirement on paper. If its 69.2 t instead stays aboard unusable, that same requirement increases to about 289 m³: this scenario fails even before hardware. For four equal cells, the trapped case would need at least ~127 m³ per cell under the same retained-mass and propulsion assumptions. These are optimistic inventory screens, not fault tolerance: the tank body stays on the ship, and independent feeds, containment, energy-source reserve and history before the fault are not modeled.
- **Next geometry test:** use the unchanged no-pod scene as control. Check actual clashes, independent feeds, shadow tolerance, and hot-radiator direct sky by bank with the capsules present, whether full or empty. The trial adds approximately 5.67 m³ of departure working mass and 1.59 m³ of nominal brake working mass per additional retained tonne, so account for tank mass before claiming fit. No shield material, engine change, staging or new flight configuration is selected.

[Evaluated Blender screen](r5-reserve-pods.md): the inter-fin reserve variants clear visible meshes but fail direct-sky rejection and trapped-liquid isolation. Do not select this bay.
