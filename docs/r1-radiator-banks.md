# Orion R1: radiator reserve by flight phase

**Design question:** Can Orion still brake if a radiator circuit is punctured during cruise? More surface area alone cannot prevent one leak from draining both circuits. This check compares isolatable sectors with two separately fed banks on the [eight-blade / Ø8.60 m trial](r1-radiator-expansion.md). It does not change the Blender geometry.

| Fault injected into the model | Rejection | Departure, needs 29.16 MW | Brake onset, needs 14.83 MW |
|---|---:|---:|---:|
| All working | 32.41 MW | +3.25 MW | +17.57 MW |
| Worst single longitudinal sector isolated | 31.27 MW | +2.11 MW | +16.44 MW |
| Worst single blade isolated | 28.34 MW | −0.82 MW | +13.50 MW |
| One interleaved bank lost | 16.13 MW | −13.04 MW | +1.29 MW |
| One interleaved bank lost, with a further 5% derating | 15.32 MW | −13.84 MW | +0.49 MW |
| One interleaved bank lost and a two-neighbor blade arc unavailable | 12.09 MW | −17.07 MW | −2.74 MW |
| One contiguous bank lost and a two-neighbor blade arc unavailable | 8.10 MW | −21.06 MW | −6.73 MW |
| Shared dependency disables both banks | 0 MW credited | Fails | Fails |

The **0.10 g departure check** tolerates one isolated sector in this model, not an entire blade. The bank-loss model would cap departure at roughly **0.046 g** at unchanged instantaneous mass and fixed auxiliary load. At **0.10 g brake onset**, one bank alone could reject enough heat before installation debits: less propellant remains than at departure. A bank loss **plus** adjacent blade damage no longer closes at 0.10 g, even with alternating blades. The corresponding instantaneous canted-braking sensitivity is **0.072 g**; that is not a stopping-distance or safe-arrival result. There is no modeled probability for any fault.

## Routing hypothesis

Number the blades around the hull from 0 to 7. Interleaving A/B keeps two adjacent blade losses from taking more than one live blade after either bank is isolated. Contiguous 4+4 banks may be easier to physically separate, but the same two-blade arc can take two live blades. Keep interleaving as a routing trial, not a selection: it is only useful if the runs and feeds can stay sufficiently separated. Compare both in the cutaway.

```mermaid
flowchart LR
    Hot[Hot source] --> XA[Isolatable heat exchanger A]
    Hot --> XB[Isolatable heat exchanger B]
    XA --> RA[Inventory and pump A]
    XB --> RB[Inventory and pump B]
    RA -->|Shielded supply A| VA[Dual-line sector isolation A]
    RB -->|Shielded supply B| VB[Dual-line sector isolation B]
    VA <-->|Supply and return to sectors| BA[Blades 0 · 2 · 4 · 6]
    VB <-->|Supply and return to sectors| BB[Blades 1 · 3 · 5 · 7]
    VA -->|Shielded return A| XA
    VB -->|Shielded return B| XB
```

Draw the vulnerable jumpers outside the protected trunk, put isolation boundaries on both supply and return, and flag common hot-side, power, controls and co-routed trunk cuts. Do not credit crossfeed. [NASA's ISS leak investigation](https://ntrs.nasa.gov/citations/20220003097) documents stopping a leak by isolating both connecting jumpers and their radiator; it supports drawing the isolation boundary, not the feasibility of Orion's fluid, valves or materials.

## Calculation and limits

Use the [pinned R1 area ledger](https://github.com/ptmt/orion/blob/f40bd06b65ffd8c261dad1965e784cb2fd0a7407/docs/evidence/r1-radiator-expansion/result.json). Keep its direct-sky weights and uniform 1200 K base. Apply a separable **radial** surface-temperature sensitivity: 1200 K at the blade root, falling linearly to 1150 K at the tip, with the same fractional-width profile at every longitudinal station. With no fine radial sky weights in the stored ledger, assume those weights are independent of temperature across the width. The mean fourth-power factor is `(1 + r + r² + r³ + r⁴) / 5 = 0.90487625`, where `r = 1150 / 1200`. This is a separate, explicit profile calculation, not the earlier report's approximate gradient debit. Failed panels stay in the model as geometric obstructions at unchanged carried mass; no reradiation is credited.

The R1 drive assumption gives `Q_brake = 5 + (Q_departure − 5) / (3 cos 35°)` in MW: brake-start mass is one third of departure mass and canted thrust costs a cosine factor. At unchanged mass and fixed auxiliary load, the conditional proper-acceleration ceiling is `0.10 g × clamp((Q_available − 5)/(Q_required − 5), 0, 1)`. The first combined fault is injected as any two adjacent blade positions, not as measured dust or fragmentation geometry.

A 5% debit leaves **0.49 MW** for the intact bank at brake onset, before the installed mass, pumping heat, material/conduction limits, isolation transients or reduced flow. At the assumed trajectory and drive losses, each added arrival tonne adds **~0.092 MW** of brake-onset heat before new pump loads. Next gate: place the independent supply/return runs, weigh them and check the worst common cut and the required braking distance if heat forces thrust down.

```js
// c = the eight-blade / 8.6 m entry from the pinned ledger's "cases"
const sum = xs => xs.reduce((s, x) => s + x, 0);
const r = 1150 / 1200;
const f = sum([0, 1, 2, 3, 4].map(i => r ** i)) / 5;
const scale = c.heat.all_MW * f / sum(c.sky_fine);
const sectors = c.sky_fine_by_sector.map(xs => xs.map(x => scale * x));
const blades = sectors.map(sum);
const all = sum(blades);
const quarterOut = all - Math.max(...sectors.flat());
const bladeOut = all - Math.max(...blades);
function survivingBank(a, arcLength = 0) {
  const b = blades.map((_, i) => i).filter(i => !a.includes(i));
  return Math.min(...[a, b].flatMap(bank => blades.map((_, first) => {
    const arc = Array.from({length: arcLength}, (_, k) => (first + k) % 8);
    return sum(bank.filter(i => !arc.includes(i)).map(i => blades[i]));
  })));
}
const alternating = [0, 2, 4, 6];
const contiguous = [0, 1, 2, 3];
// survivingBank(alternating), survivingBank(alternating, 2),
// survivingBank(contiguous, 2) reproduce the bank cases above.
```
