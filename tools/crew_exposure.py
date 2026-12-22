"""Illustrative exposure during D4 rescue. Rates are inputs, not transport results."""
import json
from math import isfinite

if __package__:
    from . import crew_radiation, medical_support, mission
else:
    import crew_radiation, medical_support, mission


def burst(case, years, *, duration_min, outside_mSv_min, open_mSv_min,
          sealed_mSv_min, background_mSv_day, prior_mSv, probe_minutes):
    """Integrate excess over background from alarm through the end of one burst."""
    patients = case["patients"]
    if len(prior_mSv) != len(patients):
        raise ValueError("one prior dose per person required")
    if duration_min <= 0 or any(not isfinite(x) or x < 0 for x in (
            duration_min, outside_mSv_min, open_mSv_min, sealed_mSv_min,
            background_mSv_day, *probe_minutes)):
        raise ValueError("invalid exposure scenario")
    # Keep charging the open rate until the scheduled seal completes.
    seal = case["reseal_min"]
    rows = []
    for p, prior in zip(patients, prior_mSv):
        arrival = p["berth_min"]
        outside = duration_min if arrival is None else min(duration_min, arrival)
        sealed = 0 if arrival is None else max(0, duration_min - seal)
        opened = duration_min - outside - sealed
        event = outside * outside_mSv_min + opened * open_mSv_min + sealed * sealed_mSv_min
        total = background_mSv_day * years * 365.25 + event
        finish = p["finish_min"]
        rows.append(dict(
            crew_id=p["crew_id"], prior_mSv=prior, outside_min=outside,
            open_D4_min=opened, sealed_D4_min=sealed, burst_mSv=event,
            mission_mSv=total,
            career_margin_mSv=crew_radiation.budget(years, prior, total)["remaining_mSv"],
            enhanced_at_minutes_if_successful=[
                t for t in probe_minutes
                if finish is not None and medical_support.enhanced(t - finish)
            ],
        ))
    return dict(case=case["case"], reseal_min=seal, crew=rows)


def study():
    years = mission.evaluate()["onboard_years"]
    assumptions = dict(duration_min=60, outside_mSv_min=4, open_mSv_min=2,
                       sealed_mSv_min=1, background_mSv_day=0.1,
                       prior_mSv=[0] * medical_support.CREW,
                       probe_minutes=[75, 12*60, 30*60, 50*60])
    return dict(status="hypothetical sensitivity only", selected_onboard_years=years,
                assumptions=assumptions, career_limit_mSv=crew_radiation.CAREER_MSV,
                cases=[burst(case, years, **assumptions)
                       for case in medical_support.study()["cases"]])


if __name__ == "__main__":
    (mission.OUT / "crew-exposure.json").write_text(json.dumps(study(), indent=2) + "\n")
