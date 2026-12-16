# Orion R5: momentum, deposition and crew exposure

**Finding:** an off-hull annihilation point does not close the compact R5 design by itself. Moving the source outside removes a hot chamber but it does not remove neutral radiation, particle showers or radiation returning through the vehicle. This is a feasibility rejection of one explicit source/geometry case, not a proof against all engines and not a radiation safety assessment.

## How thrust is generated

Proton–antiproton annihilation does not put all its energy into an aimable jet. Even a free-pair at-rest reaction produces charged and neutral pions. Neutral pions promptly produce gamma photons. Charged pions can transfer momentum through fields attached to the ship; those fields experience the opposite reaction when the particles are turned to leave preferentially aft. Some charged pions decay in flight to muons and neutrinos; whether any given daughter escapes, hits hardware or reaches the crew is a transport problem. Symmetric uncollimated radiation carries energy away but gives no net mean thrust. Photons and neutrons are not bent by an ordinary magnetic nozzle. See the [CERN antiproton data discussion](https://cds.cern.ch/record/2903234/files/CERN-EP-2024-182.pdf#page=3), [Particle Data Group](https://pdg.lbl.gov/2025/tables/rpp2025-tab-mesons-light.pdf), and the [beamed-core concept calculation](https://arxiv.org/abs/1205.2281). The latter is not a flown engine.

Two different models must not be merged:

- **Direct charged-product jet.** If the charged particles carry fraction `f_ch` of source power as total relativistic energy, then the ideal momentum inequality is `Fjet ≤ Psource f_ch <β cos θ>/c` where the average is energy weighted and θ is from the exhaust axis. For illustration only, `f_ch = 0.60` and perfect alignment at β = 0.90 would still require **at least 0.70 PW** for 1.265 MN instantaneous axial thrust. This is not a measured branching-energy fraction or a trajectory closure. The R5 0.50c working-mass rocket ledger cannot be reused as the exhaust law of this direct engine.
- **Accelerated ordinary working mass.** Preserve R5's illustrative 0.50c exhaust and **101.61 TW of jet kinetic power** at departure (41.35 TW at brake onset). A source must transfer that energy to the jet and dispose of the rest. An intermediate absorption/conversion device might use some neutral energy, but energy deposited in hardware is not thrust; any losses conducted into that hardware must be rejected. No working conversion device is assumed. The calculation below is a trial for this branch, not for the direct-product bound above.

## An explicit neutral-power control

Use 40% of source power as directed jet kinetic energy and a separate 40% as prompt gamma power, leaving 20% for other products. **These are sensitivity inputs, not measured energy branching ratios.** They imply a 254 TW source and **102 TW of gamma power** at departure, or 103 TW source and 41 TW gamma at brake onset. The historical pion multiplicities are counts, not these fractions.

For an isotropic point source viewed down the normal of a radius-3 m disk at distance d, its intercepted fraction is `fΩ = (1 − d / √(d² + 3²)) / 2`. This is a conditional solid-angle control, not a computed view of the actual fore or aft R5 source. Off-axis placement, smaller projected area, occlusion and real spectrum can change it. The disk is a reference ship cross-section, not a tissue phantom.

| Distance to reference disk | Fraction incident on disk | Incident photons, before attenuation | Heat if only 1% of that power deposits in the ship |
|---:|---:|---:|---:|
| 20 m | 0.553% | 562 GW | 5.62 GW |
| 30 m | 0.248% | 252 GW | 2.52 GW |

The R5 hot blades have **33.21 MW** available after the existing 5 MW allowance at all-on departure. At nominal braking after one bank is lost only **13.06 MW** remains after that allowance. The previous 0.25 ppm allowance was a target, not a calculated coupling. In the 30 m control, even spending every hot watt on the gamma channel permits deposition of only **0.013% of the photons' incident energy**; piston, manifold, propellant and secondary heat would make it lower. If the disk absorbed all the incoming gamma power and distance were the sole lever, this idealized thermal limit alone would put it **about 2.6 km away**. This is a scaling comparison, not a recommended separation and not a crew-dose threshold. A block that intercepts the radiation can protect the crew only if one independently closes where the resulting heat and secondaries go.

## Crew and hardware do not share one radiation number

| Component | Physics / first control | Do not credit |
|---|---|---|
| Prompt gamma and secondary electrons/positrons | Remove direct sight lines first; map photon showers, scattered/backscattered energy and deposition in aft and fore blocks separately. Screen initial photon coefficients with [NIST XCOM](https://pml.nist.gov/PhysRefData/Xcom/Text/intro.html), then use coupled transport across real geometry. | Magnetic bending of photons, or treating a single attenuation length as a crew shielding result. |
| Charged pions, muons and other charged products | Track field interactions, decay and out-of-cone tracks, power absorbed in the drive and guide structures, and the penetrating muon component separately. | Perfect capture, or assuming a particle that leaves the source also leaves the vehicle. |
| Neutrons and hadronic fragments | Track creation in containment, nozzle and shielding from particle interactions, then transport backward and sideways. A hydrogen-rich layer is a comparison for moderation, not a proven stack or an all-energy solution. | Magnetic deflection of neutrons, or ignoring secondary gamma/neutron fields after adding material. |
| Neutrinos | Count escapes in energy accounting; weakly interacting, not an ordinary shield load. Assess the source spectrum/geometry before making an absolute exposure claim. | Trying to close the heat ledger by assigning neutrino power to a coolant loop. |
| External radiation, gas and dust | Preserve separate environmental and propulsion histories; include braking/coast, galactic cosmic rays, solar particles and material-generated secondaries. See [NASA radiation brief](https://www.nasa.gov/wp-content/uploads/2023/03/radiation-protection-technical-brief-ochmo.pdf). | Assuming the offset engine or nose shield solves every direction. |

Report energy deposited by compartment as watts for heat and separately report absorbed dose in a tissue model (Gy), with spectrum/type-dependent radiation weighting where appropriate. `1 Gy = 1 J/kg`; direct heat totals and outgoing power cannot establish a permissible crew dose. Do not select thickness or claim a protected crew without source spectrum/angles, transport through housing, service penetrations, crew locations, exposed time and separate heat rejection for the absorbing material. Test fore braking with fore sources and normal acceleration with aft sources rather than mirroring a cartoon.

**Recommendation for R5:** reject an isotropic point source sitting just off the 56 m hull as a solved engine. Keep the two branches shown, with the direct-jet branch requiring a new exhaust and mass ledger. The most useful next calculation is source-to-vehicle solid angle and deposition by component for the actual aft and forward placements, followed by coupled photon/hadron transport or a change to the mission/fictional propulsion premise. Storage alone is not the only open assumption. No change to the Blender prototype.

```js
const gamma_MW = 101.605291 * 1e6;
const f = (d, r = 3) => (1 - d / Math.hypot(d, r)) / 2;
const budget_MW = 38.207641 - 5;
for (const d of [20, 30]) {
  const incident_MW = gamma_MW * f(d);
  console.log(d, incident_MW, .01 * incident_MW, budget_MW / incident_MW);
}
```

[Drive and storage gate](r5-drive-gates.md) · [R5 radiator model and capacities](r5-layout.md).
