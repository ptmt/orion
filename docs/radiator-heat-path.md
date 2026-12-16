# Orion R1: radiator materials start with the heat path

![Functional section showing the exchanger, supply and return, tube-to-fin interface and emitting face](evidence/radiator-heat-path/Orion-Heat-Path.svg)

This sensitivity carries over the [35° phase-coupled departure case](integration-r1.md#first-linked-test-heat-during-acceleration-and-braking): **28.21 MW**, including a provisional 5 MW allowance. It is not a requirement for each source to reject at one temperature. Keep the **275 m²** footprint, previous sky view and emissivity, and subtract 1.1% for the drawn seams. The ship silhouette and material selections are unchanged.

## Fin surface versus coolant

Scale the prior capacity by active area, seam loss and the area average of `(T/1200 K)^4`. For a linear root-to-tip gradient, average the fourth power over the emitting width; do not take the fourth power of the mean temperature. Sky weight is held uniform for this check, not newly ray-traced.

| Blades operating | Assumed surface drop | Root / tip needed for 28.21 MW |
|---|---:|---:|
| Four | 0 K | 1253 / 1253 K |
| Four | 50 K | 1277 / 1227 K |
| Four | 100 K | 1302 / 1202 K |
| Three of four equal blades | 50 K | 1371 / 1321 K |

A **1250 K root** with a 50 K drop rejects **25.83 MW**: **2.38 MW short**. A coolant at 1250 K would have less margin again because the exchanger, evaporator and bonded joint each need a temperature difference. The capillary, bond and wall limits are not solved. The three-blade case tests full load after a failure, not a requirement to keep full thrust; throttling is a separate response that would change the flight profile.

## Compare assemblies, then screen materials

1. **Distributed elements**: keep supply and return inboard; divide the blade into isolatable coolant sectors feeding short transverse heat pipes at the fin roots. This limits the span of a local thermal failure only if a failed element does not drain the shared loop. The four nominal 25 m blades have sixteen visual tiles each. Merely allocating power by tapered tile area gives roughly **0.37–0.51 MW per tile** at modeled departure, not one working pipe per tile. [JPL's 100-pipe sodium radiator](https://ntrs.nasa.gov/citations/19720032209) delivered 43 kW against 50 kW intended because the pipes ran colder than expected. That is an assembly precedent, not a candidate rating at Orion temperatures.
2. **Direct-fed panels**: compare enclosed flow passages bonded directly to a conductive emitting face. Remove the heat-pipe evaporator interface, but check pressure drop, the consequences of a leak, expansion at joints and loss of a sector. Do not select operating pressure, useful life or metal from the current drawing.

As a heat-transport material reference, a [single molybdenum/lithium pipe rejected 1 kW at 1450 K](https://ntrs.nasa.gov/api/citations/20000090511/downloads/20000090511.pdf#page=3). [NASA's carbon-carbon fin prototype](https://ntrs.nasa.gov/citations/20020082957) is a lighter face and joint precedent, not a demonstration of the same high-temperature assembly. Keep the SiC render material visual only. Screen the full stack: coolant compatibility, enclosure and joint limits, thermal cycling, startup, load direction during acceleration and braking, emissivity over life, and areal mass with plumbing and supports. The next geometry to fit is the inboard supply and return in **one** section, against the existing +20 mm hull-envelope test and the shadow budget.

## Do not hide cold loads in the hot-loop allowance

Split the 5 MW line into source temperature and destination. At the same emissivity and view, a diagnostic **1 MW at 350 K** would need about **1581 m²** of emitting area; even at 500 K it takes about **380 m²**. These are unit sensitivities, not a habitat load estimate. Moving 1 MW from a 350 K source to a 1277 K sink takes **at least 2.65 MW** of work in an ideal reversible heat pump, before practical losses; the sink then rejects both. Keep cryogenic, cabin and hot-drive budgets separate until the transfer is explicit.

[Reproduced data](evidence/radiator-heat-path/result.json).

```sh
python3 tools/check_radiator_heat_path.py
```
