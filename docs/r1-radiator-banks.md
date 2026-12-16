# Orion R1: radiator reserve by flight phase

**Design question:** Can Orion still brake if a radiator circuit is punctured during cruise? More surface area alone cannot prevent one leak from draining both circuits. This check compares isolatable sectors with two separately fed banks on the [eight-blade / Ø8.60 m trial](r1-radiator-expansion.md). It does not change the Blender geometry.

| Fault injected into the model | Rejection | Departure, needs 29.16 MW | Brake onset, needs 14.83 MW |
|---|---:|---:|---:|
| All working | 32.95 MW | +3.79 MW | +18.12 MW |
| Worst single longitudinal sector isolated | 31.79 MW | +2.63 MW | +16.96 MW |
| Worst single blade isolated | 28.81 MW | −0.35 MW | +13.98 MW |
| One interleaved bank lost | 16.40 MW | −12.77 MW | +1.56 MW |
| One interleaved bank lost, with a further 5% derating | 15.58 MW | −13.59 MW | +0.74 MW |
| One interleaved bank lost and a two-neighbor blade arc unavailable | 12.30 MW | −16.86 MW | −2.53 MW |
| One contiguous bank lost and a two-neighbor blade arc unavailable | 8.24 MW | −20.92 MW | −6.59 MW |
| Shared dependency disables both banks | 0 MW credited | Fails | Fails |

The **0.10 g departure check** tolerates one isolated sector in this model, not an entire blade. The bank-loss model would cap departure at roughly **0.047 g** at unchanged instantaneous mass and fixed auxiliary load. At **0.10 g brake onset**, one bank alone could reject enough heat before installation debits: less propellant remains than at departure. A bank loss **plus** adjacent blade damage no longer closes at 0.10 g, even with alternating blades. The corresponding instantaneous canted-braking sensitivity is **0.074 g**; that is not a stopping-distance or safe-arrival result. There is no modeled probability for any fault.

## How much earlier must Orion brake?

![The 4.37 light-year course with nominal and fault-limited braking segments. Only the contiguous-bank fault requires braking before the ship reaches 0.50c.](r1-radiator-braking.svg)

Keep the [4.37 ly reference flight](cruise-and-aberration.md), 0.50c peak speed and 0.10 g proper-acceleration cap. After nominal acceleration, only **2.871 ly** remain, including both coast and braking. This test assumes the listed fault is known before braking, the remaining circuit delivers its steady rated rejection immediately, and drive and auxiliary losses follow the same model at reduced thrust.

| Fault at brake command | Steady rejection | Distance to stop from 0.50c | Earlier than nominal |
|---|---:|---:|---:|
| Nominal or one alternating bank lost (even with 5% derating) | ≥15.576 MW | 1.499 ly | None |
| Alternating bank lost + two adjacent blades unavailable | 12.297 MW | 1.603 ly | 0.104 ly, about 76 days of planned coast in the departure frame |
| Same combined fault, 5% less rejection | 11.682 MW | 1.674 ly | 0.176 ly, about 128 days of planned coast in the departure frame |
| Contiguous bank lost + two adjacent blades unavailable | 8.238 MW | 3.066 ly | Does not fit, even with no coast |

The first alternating combined-fault case starts braking at **0.074 g** but regains **0.10 g at 0.403c** as it burns propellant. Holding the initial lower acceleration for the whole burn would overestimate stopping distance. The contiguous case needs **0.194 ly** more than the entire post-acceleration route. The earlier command points are positions on the trajectory, not time allowances from impact. If a fault occurs later, recompute from the actual speed, mass and remaining distance. This is not a verified arrival capability.

The same ideal effective-exhaust model gives the instantaneous mass fraction `exp((η − η₀) / u)`, where `η₀ = atanh(0.50)`, `η` is rapidity and `u = 0.50 cos(35°)`. The available acceleration fraction is `min(1, R exp((η₀ − η) / u))`, where `R = (Qavailable − 5)/(Qbrake − 5)` and the powers are in MW. If `Qavailable ≤ 5`, credit no powered stop. Integrate `(c²/(0.10 g)) sinh(η)` divided by this fraction over `0 ≤ η ≤ η₀` to obtain distance. Midpoint integration at 2,000 and 100,000 steps agrees to less than one millionth of a light-year across the table and reproduces the nominal stop.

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

Use the [pinned R1 area ledger](https://github.com/ptmt/orion/blob/f40bd06b65ffd8c261dad1965e784cb2fd0a7407/docs/evidence/r1-radiator-expansion/result.json). Keep its direct-sky weights and uniform 1200 K base. Apply a separable **radial** surface-temperature sensitivity: 1200 K at the blade root, falling linearly to 1150 K at the tip, with the same fractional-width profile at every longitudinal station. With no fine radial sky weights in the stored ledger, assume those weights are independent of temperature across the width. The mean fourth-power factor is `(1 + r + r² + r³ + r⁴) / 5 = 0.92006715`, where `r = 1150 / 1200`. This reproduces the earlier report's gradient debit. Failed panels stay in the model as geometric obstructions at unchanged carried mass; no reradiation is credited.

The R1 drive assumption gives `Q_brake = 5 + (Q_departure − 5) / (3 cos 35°)` in MW: brake-start mass is one third of departure mass and canted thrust costs a cosine factor. At unchanged mass and fixed auxiliary load, the conditional proper-acceleration ceiling is `0.10 g × clamp((Q_available − 5)/(Q_required − 5), 0, 1)`. The first combined fault is injected as any two adjacent blade positions, not as measured dust or fragmentation geometry.

A 5% debit leaves **0.74 MW** for the intact bank at brake onset, before the installed mass, pumping heat, material/conduction limits, isolation transients or reduced flow. At the assumed trajectory and drive losses, each added arrival tonne adds **~0.092 MW** of brake-onset heat before new pump loads. Next gate: place the independent supply/return runs, weigh them and check the worst common cut and the required braking distance if heat forces thrust down.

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
