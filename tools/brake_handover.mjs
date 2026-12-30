// Reduced-order Orion brake-loop screen. Run: node tools/brake_handover.mjs
const flow = 47.42, cp = 4200, tau = 54.768;
const pairPumpKW = 6.0934; // trial cubic source-side demand at nominal pair flow
const routineKW = 5.327, rescueKW = 8.36;
const pairFlowCap = budget => Math.min(1, Math.cbrt(budget / pairPumpKW));
const H = flow * cp, duty = H * 200, ceiling = 1500;
const UA = H * Math.log(5), k = duty / 1250 ** 4;
const firstFront = 10 + 2 * (tau - 2.5);
const roundTrip = 10 + 2 * (2 * tau - 2.5);
function run({scenario, preheat, finC, returnStart = 1300, shed = 0, pumpBudgetKW = Infinity, startup = 0, trialFlowCap = 1, N = 64, dt = 0.1}) {
  const cellC = H * tau / N;
  const bank = (s, r, panel) => ({
    s: Array(N).fill(s), r: Array(N).fill(r), panel,
  });
  const banks = [
    ...(scenario === "loss" ? [] : [bank(1500, 1300, 1250)]),
    bank(preheat, returnStart, 1000),
  ];
  const inventory = () => banks.reduce((total, b) => total +
    finC * (b.panel - 1300) + cellC *
    [...b.s, ...b.r].reduce((sum, T) => sum + T - 1300, 0), 0);
  const start = inventory();
  const load = duty - shed;
  let rejected = 0, unmet = 0, peak = 0, at = null, pumpKJ = 0, peakPumpKW = 0, flowSeconds = 0;
  const duration = 360; // onboard seconds
  if (N * dt > tau) throw Error("unstable pipe step");
  const advect = (p, entry, f) => {
    const factor = f * dt * N / tau;
    for (let i = N - 1; i >= 0; --i) p[i] += factor * ((i ? p[i - 1] : entry) - p[i]);
  };
  for (let j = 0; j < Math.round(duration / dt); ++j) {
    const t = (j + 0.5) * dt;
    const finalRamp = scenario === "hold" ? roundTrip : firstFront;
    const spare = scenario === "loss" ? 1 :
      0.5 * Math.min(t / 10, 1) + 0.5 * Math.min(Math.max(0, t - finalRamp) / 10, 1);
    // For abrupt loss, grant a healthy spare pair but cap its aggregate flow.
    // The startup ramp and power budget are imposed sensitivities, not a pump curve.
    const lossFlow = Math.min(pairFlowCap(pumpBudgetKW), trialFlowCap) *
      (startup ? Math.min(t / startup, 1) : 1);
    const fractions = banks.length === 1 ? [lossFlow] : [1 - spare, spare];
    const pumpKW = pairPumpKW * fractions.reduce((sum, f) => sum + f ** 3, 0);
    if (scenario === "loss" && pumpKW > pumpBudgetKW + 1e-8) throw Error("power cap exceeded");
    pumpKJ += dt * pumpKW;
    peakPumpKW = Math.max(peakPumpKW, pumpKW);
    flowSeconds += dt * fractions.reduce((sum, f) => sum + f, 0);
    const capacity = banks.map((b, i) => H * fractions[i] * Math.max(0, ceiling - b.r[N-1]));
    const total = capacity.reduce((a, b) => a + b, 0);
    const accepted = Math.min(load, total);
    const residual = load - accepted;
    unmet += dt * residual;
    peak = Math.max(peak, residual);
    let net = 0;
    for (const [i, b] of banks.entries()) {
      const f = fractions[i], h = H * f, out = b.s[N-1], ret = b.r[N-1];
      const q = total ? accepted * capacity[i] / total : 0;
      const intoPanel = h ? h * (-Math.expm1(-UA / h)) * (out - b.panel) : 0;
      const rad = k * b.panel ** 4;
      net += rad;
      b.panel += dt * (intoPanel - rad) / finC;
      if (h) {
        advect(b.s, ret + q / h, f);
        advect(b.r, out - intoPanel / h, f);
      }
    }
    rejected += dt * net;
    if (t <= 300 && t + dt > 300)
      at = {netMW: net/1e6, spareReturnK: banks.at(-1).r[N-1]};
  }
  const stored = inventory() - start;
  const imbalance = load*duration - rejected - unmet - stored;
  if (Math.abs(imbalance) > 10) throw Error("energy accounting failed");
  return {scenario, preheat, returnStart, finC, shed, pumpBudgetKW, startup, trialFlowCap,
    peakPumpKW, pumpKJ, flowSeconds, peakMW:peak/1e6, unmetGJ:unmet/1e9,
    radiatedGJ:rejected/1e9, storedGJ:stored/1e9, at, imbalanceJ:imbalance};
}
const cases = [
  {scenario:"staged", preheat:1300, finC:6e6},
  {scenario:"staged", preheat:1400, finC:6e6},
  {scenario:"hold", preheat:1400, finC:6e6},
  {scenario:"loss", preheat:1400, finC:6e6},
  {scenario:"loss", preheat:1400, finC:6e6, shed:10e6},
  {scenario:"loss", preheat:1400, finC:2e6, shed:10e6},
  {scenario:"loss", preheat:1400, finC:12e6, shed:10e6},
  {scenario:"loss", preheat:1400, returnStart:1400, finC:6e6},
  {scenario:"loss", preheat:1400, returnStart:1400, finC:6e6, shed:10e6},
  // Abrupt loss of old pair, both paths of spare pair assumed healthy.
  ...[routineKW, rescueKW].flatMap(pumpBudgetKW =>
    [1300, 1400].flatMap(returnStart =>
      [0, 10e6].map(shed => ({scenario:"loss", preheat:1400, finC:6e6,
        returnStart, shed, pumpBudgetKW, startup:10})))),
  {scenario:"loss", preheat:1400, finC:6e6, returnStart:1300, pumpBudgetKW:routineKW, startup:0},
  {scenario:"loss", preheat:1400, finC:6e6, returnStart:1300, pumpBudgetKW:routineKW, startup:30},
  {scenario:"loss", preheat:1400, finC:6e6, returnStart:1300, pumpBudgetKW:rescueKW, startup:10, trialFlowCap:0.8},
];
for (const opts of cases) {
  const a = run(opts), b = run({...opts, N:128, dt:0.05});
  if (Math.abs(b.unmetGJ - a.unmetGJ) > 0.05 ||
      Math.abs(b.radiatedGJ - a.radiatedGJ) > 0.05) throw Error("pipe refinement changed result");
  console.log(JSON.stringify({...b, coarseUnmetDeltaGJ:b.unmetGJ-a.unmetGJ,
    coarseRadiatedDeltaGJ:b.radiatedGJ-a.radiatedGJ}));
}
