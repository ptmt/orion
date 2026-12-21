"""Re-run the selected mission on measured exterior variants and explicit budgets.

Run after the Blender probe: python3 tools/exterior_integration.py
The named losses are separate flights, not simultaneous unless named as such.
"""
import json
from itertools import product
from pathlib import Path

import mission
import ship_model

OUT = Path(__file__).resolve().parents[1] / "docs/evidence/mission"


def thermal_case(geometry, wrap, extra_t, extra_kW, temperature_scale=1.0,
                 remaining_bank_fins=3):
    spec, ledger, kg, food = mission.inputs(cameras=86, retrofit=True)
    spec["hull"]["extra_retained_t"] += extra_t
    spec["thermal"]["other_warm_kW"] += extra_kW
    spec["thermal"]["warm_capacity_kW"] *= (
        geometry["warm_view"] / mission.GEOMETRY[19.5]["warm_view"]
    )
    spec["power"]["other_electric_kW"] += extra_kW
    ledger["exterior_trial"] = extra_t
    if wrap is not None:
        spec["hull"]["extra_retained_t"] += wrap["installed_t"]
        ledger["additional_windings"] = wrap["installed_t"]
        spec["thermal"]["other_warm_kW"] += wrap["control_kW"]
        spec["power"]["other_electric_kW"] += wrap["control_kW"]
    sky = geometry["sky"].copy()
    if remaining_bank_fins == 2:
        # All eight model fins have identical area and T(x); their integrated
        # powers differ only by the measured view factor. Lose the strongest
        # two on either bank, and report the weaker of the remaining pairs.
        fractions = sky["sky"]
        scale = sky["all_mw"]/sum(fractions)
        sky["damaged_bank_mw"] = .95*scale*min(
            sum(sorted(fractions[i::2])[:2]) for i in (0,1)
        )
    brake = ship_model.ForeBrake(spec["mission"]["acceleration_g"],20,full_pair_backup=True)
    r = ship_model.solve(spec, measured_sky=sky, fore_brake=brake,
                         temperature_scale=temperature_scale)
    spec["nonmagnetic_cartridges"]["required_combined_source_bay_m3"] = (
        2*r["phases"]["departure"]["antimatter_t"]
    )
    r = ship_model.solve(spec, measured_sky=sky, fore_brake=brake,
                         temperature_scale=temperature_scale)
    r.update(spec=spec,ledger_t=ledger,installation_kg=kg,food_t=food)
    r["services"] = mission.services(r,dict(cameras=86,retrofit=True))
    if wrap:
        r["winding_moment_t_m"] = wrap["additional_moment_t_m"]
    frame = mission.structure(r)

    def simulate(fault, phase, fraction):
        f = mission.flight(r,fault,inject=phase,fault_fraction=fraction)
        return dict(stops=f["stopped"],first=f["first"],year=f.get("year"),
                    hot_margin_MW=min((row["hot_margin_MW"] for row in f["trace"]),default=None))

    if remaining_bank_fins == 2:
        # This overrides the one bank + one fin capacity with the named
        # one bank + two fins stress case; do not rename other mission faults.
        label = "bank_plus_two_fins"
    else:
        label = "bank_plus_one_fin"
    return dict(
        extra_retained_t=extra_t, extra_electric_and_warm_kW=extra_kW,
        temperature_scale=temperature_scale, first_static_failure=r["failed"],
        departure_t=r["phases"]["departure"]["mass_t"],
        working_margin_m3=r["working_margin_m3"],
        rear_arm_ratio=frame["arm_ratio"], warm_margin_kW=r["auxiliary"]["warm_margin_kW"],
        power_margin_kW=r["auxiliary"]["supply_margin_kW"],
        hot=r["hot"],
        slot=simulate("slot","departure",.5),
        bus=simulate("bus","departure",.5),
        **{label: {phase+str(f): simulate("three fins",phase,f) for phase,f in
                   (("departure",0),("departure",.5),("coast",0),("brake",0))}},
    )


def main():
    geom = json.loads((OUT/"exterior-integration.json").read_text())
    wrap = json.loads((OUT/"magnetic-budget.json").read_text())["wrap"]["cost"]
    # One 350 kg lock is already in the 86-camera ledger. Start by charging
    # another 350 kg; the extra 5/20 t brackets are unallocated fit sensitivities.
    # 1/5 kW assume both locks together, not a component rating. No warm/cold credit.
    variants = {"baseline_retrofit":thermal_case(geom["thermal"]["baseline"],None,0,0)}
    for layout in ("near-axis","side"):
        if layout not in geom["opposed_pairs"]:
            continue
        variants[layout] = [thermal_case(geom["thermal"][layout],wrap,t,k,s,f)
                            for t,k in ((.35,1),(5,5),(20,5))
                            for s,f in ((1,3),(.97,3),(1,2))]
    (OUT/"exterior-integration-budget.json").write_text(json.dumps(variants,indent=2)+"\n")
    for k,v in variants.items():
        for r in v if isinstance(v,list) else [v]:
            print(k,r["extra_retained_t"],r["temperature_scale"],r["first_static_failure"],
                  r["hot"]["braking_three_fins"]["margin_MW"],r["slot"]["stops"],
                  r.get("bank_plus_one_fin",r.get("bank_plus_two_fins")))


if __name__ == "__main__":
    main()
