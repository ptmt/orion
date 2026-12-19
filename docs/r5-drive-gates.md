# Orion R5: drive architecture and thermal gate

**Fictional premise:** sealed, replaceable nonmagnetic energy cartridges can store and meter antimatter over the mission. Do not equate this to scaling a laboratory trap. The cartridge mass, standby power, coolant load, lifetime, fault response and storage temperature are open allocations. Cold reserve shielding coils are a different subsystem and cannot be booked as cartridge refrigeration. Independent isolation is a requirement, not proof that loss of power is benign.

In real experiments, CERN's [BASE transport trap](https://home.cern/press/media-kits/antimatter-transportation-media-kit/) confines small populations of charged antiprotons with electric and magnetic fields in vacuum. Neutral antihydrogen is different: [ALPHA](https://alpha.web.cern.ch/2-trapping-antihydrogen/) uses its weak magnetic moment and very cold atoms. Neither is evidence for mission-scale storage. Do not specify operating field, storage density, stockpile or containment hardware from these precedents.

The [ship model](ship-model.md) carries separate entries for cartridge storage, drive mass, shield cooling and electrical supply.

## Keep the engine separate from the energy source

For the film and geometry, show small isolated **energy cartridges**, separate bulk **ordinary working mass**, and a protected link to the aft acceleration and fore braking drive bays. Take a directed exhaust architecture as the first hypothesis, rather than assuming electrical conversion or a hot chamber brings its waste heat budget for free. Do not imply that fields steer gamma rays or neutral products. Track directed exhaust, escaping radiation/particles, absorbed heat in the ship (including secondary deposition), and auxiliary electricity as separate flows. Energy carried out of the engine but deposited on the vehicle is ship heat, not free exhaust. Mission supplies must keep power and cooling during coast with the main drive off.

```mermaid
flowchart LR
   C[Energy cartridges: fictional containment] --> D[Drive: conversion and momentum transfer unverified]
   P[Ordinary working mass] --> D
   D --> J[Directed jet: thrust and kinetic energy]
   D --> E[Escaping radiation or particles: transport open]
   D --> H[Absorbed heat: separate hot loop]
   C --> S[Standby power and heat: separate allocation]
```

## What 0.10 g means on the R5 hull

Use the [R5 730 m² candidate](r5-layout.md), 112.45 t diagnostic arrival mass, 35° fore cant, 0.50c ship cruise and 0.50c physical exhaust as the control. Thrust is ship-frame axial; power is **only jet kinetic power in the instantaneous ship frame**, not energy source input or electric demand.

| State | Axial thrust | Vehicle mass loss rate, including exhaust energy | Directed jet kinetic power |
|---|---:|---:|---:|
| Departure, aft drive | 1.265 MN | 8.44 g/s | **101.61 TW** |
| First braking at 0.50c | 0.422 MN | 3.43 g/s | **41.35 TW** |

The ideal balance uses `η = atanh(0.50)`, `Mbrake = Marrival exp(η/(βe cos 35°))`, `Mdepart = Mbrake exp(η/βe)`, and `−dM/dτ = Fjet/(βe c)` with `Fjet = Faxial / cos 35°` in braking. For a monoenergetic ideal jet, `Pjet = (−dM/dτ)c²(1 − √(1 − βe²))`. The mass loss rate includes both exhaust rest mass and its kinetic energy. It is not a cartridge consumption figure. Nothing here assumes a heat engine with impossible efficiency.

One ppm of jet kinetic power absorbed on board is **101.61 MW** on departure, compared with about **38.21 MW** modeled rejection and **5 MW** already held as an unallocated load. This is a deposition fraction relative to jet power, not a thermodynamic conversion efficiency. Energy that leaves as radiation still needs a transport/exposure model.

| R5 radiator state | Maximum total jet-referenced deposited heat allowed, after 5 MW allowance |
|---|---:|
| All hot blades on, departure | 0.327 ppm |
| Worst sector isolated, departure | 0.315 ppm |
| One interleaved bank lost, brake onset with prior 5% derating | 0.316 ppm |
| Bank plus adjacent blade arc lost, same conditions | **0.207 ppm** |

These ceilings use the existing view/temperature model without adding hardware mass or loads. The prior 0.25 ppm is an **assumption** inside normal and one-bank operation, not established hardware performance. It exceeds the compounded-fault ceiling; keep the earlier braking option from the R5 study. Do not use any of these ceilings as a measured engine specification.

## Scope of the first comparison

Holding arrival mass, 0.10 g, 0.50c cruise and 35° cant fixed, higher physical exhaust speed changes both the vehicle mass and the kinetic power:

| Physical exhaust | Departure/arrival mass ratio | Jet power at departure | Jet power at brake onset |
|---:|---:|---:|---:|
| 0.40c | 21.11× | 145.65 TW | 45.03 TW |
| **0.50c control** | **11.47×** | **101.61 TW** | **41.35 TW** |
| 0.60c | 7.64× | 84.17 TW | 41.13 TW |
| 0.80c | 4.59× | 75.94 TW | 46.66 TW |

Keep 0.50c as the control. Compare 0.60c next because it lowers departure power without raising initial braking power in this ideal model. 0.80c is not a universal improvement, and none of these figures demonstrates how to produce a directed jet. The **next go/no-go** is a source/jet/radiation/absorbed-heat ledger, separate for fore and aft operation. Until it closes, do not size the cartridges, label the drive viable or pick a fuel capacity. No change to the R5 Blender source.

[Phase and fault limits](r5-layout.md#loaded-reference-and-drive-cooling) · [Earlier conceptual systems layout](systems-layout.md).
