"""Fictional Orion medical logistics. No dose-response or clinical predictions."""
import json
from math import ceil

if __package__:
    from . import mission
else:
    import mission

CREW = 4
CARRIERS = 3
DISPATCH_MIN = 1
RETRIEVAL_MIN = 6
TRANSFER_MIN = 3
RESEAL_MIN = 1
TARGET_MIN = 21
KITS = 64
CYCLE_MIN = 60
WINDOW_MIN = 24 * 60
RESET_MIN = 72 * 60


def payload():
    # Quantity, kg each, packed m³ each, standby and peak kW each.
    items = {
        "rescue_carriers": (CARRIERS, 90, .35, .05, .75),
        "berth_modules": (CREW, 45, .15, .025, .8),
        "monitor_controllers": (2, 12, .04, .05, .1),
        "reserve_module": (1, 45, .15, 0, 0),
        "storage": (2, 30, .30, .1, .2),
        "repair_kits": (KITS, 2, .008, 0, 0),
        "powered_entries": (2, 60, .12, .025, .8),
    }
    fields = ("installed_kg", "packed_m3", "standby_kW", "peak_kW")
    totals = {key: round(sum(row[0]*row[i] for row in items.values()), 4)
              for i, key in enumerate(fields, 1)}
    years = mission.model.load()["mission"]["stores_years"]
    return dict(**totals, routine_crew_hours=ceil(years*365.25/7)*.5,
                full_crew_cycles=KITS//CREW)


def enhanced(elapsed_min):
    """One finite benefit after a successful fictional cycle."""
    return 0 <= elapsed_min < WINDOW_MIN


def rescue(name, *, online_min=0, carriers=CARRIERS, entries=2, kits=KITS,
           previous_finish=None):
    # Pickups run in parallel outside the trunks. Reserve a single exclusive
    # slot for trunk travel, docking and clearing the return path.
    ready = [DISPATCH_MIN] * carriers if entries else []
    aisle_free = 0
    patients = []
    for person in range(1, CREW+1):
        row = dict(crew_id=person, berth_min=None, start_min=None, finish_min=None,
                   exposure_mSv=None, cancer_outcome=None, tissue_outcome=None,
                   fit_for_duty=None)
        patients.append(row)
        if not ready:
            row["status"] = "access blocked"
            continue
        carrier = min(range(len(ready)), key=ready.__getitem__)
        pickup = ready[carrier]
        transfer = max(pickup + RETRIEVAL_MIN, aisle_free)
        berth = transfer + TRANSFER_MIN
        ready[carrier] = aisle_free = berth
        row.update(carrier=carrier+1, pickup_start_min=pickup,
                   transfer_start_min=transfer, berth_min=berth)
        if online_min is None or not kits:
            row["status"] = "monitor only"
            continue
        start = max(online_min, berth)
        if previous_finish is not None:
            start = max(start, previous_finish+RESET_MIN-CYCLE_MIN)
        kits -= 1
        row.update(status="cycle scheduled", start_min=start,
                   finish_min=start+CYCLE_MIN,
                   benefit_end_min=start+CYCLE_MIN+WINDOW_MIN)
    reseal = aisle_free + RESEAL_MIN if ready else None
    return dict(case=name, carriers=carriers, entries=entries, crew_operators=0,
                reseal_min=reseal, meets_target=reseal is not None and reseal <= TARGET_MIN,
                kits_left=kits, patients=patients)


def study():
    budget = payload()
    result = mission.evaluate(medical=budget)
    aux = result["auxiliary"]
    return dict(
        payload=budget,
        timing_min=dict(dispatch=DISPATCH_MIN, retrieval=RETRIEVAL_MIN,
                        transfer=TRANSFER_MIN, reseal=RESEAL_MIN, target=TARGET_MIN),
        single_trunk_sealed_min_by_carrier_count={
            str(n): rescue("sizing", carriers=n, entries=1)["reseal_min"]
            for n in range(1, CREW+1)
        },
        limits=dict(enhanced_min=WINDOW_MIN, minimum_finish_interval_min=RESET_MIN),
        ship=dict(electric_kW=aux["known_electric_kW"], warm_kW=aux["known_warm_kW"],
                  emergency_margin_kW=result["services"]["emergency_kW"]-aux["known_electric_kW"],
                  warm_margin_kW=aux["warm_margin_kW"],
                  fluid_margin_m3=result["working_margin_m3"], failed=result["failed"]),
        after_cycle=[dict(hour=h, enhanced=enhanced(h*60)) for h in (0, 12, 24, 48, 71)],
        cases=[rescue("available"), rescue("48 h outage", online_min=48*60),
               rescue("permanent loss", online_min=None), rescue("one carrier", carriers=1),
               rescue("one trunk", entries=1),
               rescue("one trunk and one carrier lost", entries=1, carriers=CARRIERS-1), rescue("closed plugs", entries=0),
               rescue("last two kits", kits=2),
               rescue("repeat after 30 h", previous_finish=-30*60, kits=KITS-CREW)],
    )


if __name__ == "__main__":
    (mission.OUT/"medical-support.json").write_text(json.dumps(study(), indent=2)+"\n")
