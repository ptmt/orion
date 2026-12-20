"""Sensitivity studies. Every transport and human response parameter is hypothetical."""

import csv, json, random
from math import acos, sqrt, pi, exp, tan, radians
from itertools import product

if __package__:
    from .mission import OUT, model, GEOMETRY
else:
    from mission import OUT, model, GEOMETRY


def profiles():
    for speed, g in [(0.5, 0.1), (0.9, 0.1), (0.5, 0.7), (0.9, 0.7)]:
        spec = model.load()
        spec["mission"].update(cruise_c=speed, acceleration_g=g)
        legs = model.trajectory(spec)
        gamma = 1 / sqrt(1 - speed**2)
        for neutral in (0.1, 0.9):
            # For constant proper acceleration gamma rises linearly with distance.
            phases = {}
            for name in ("departure", "coast", "brake"):
                length = legs[name + "_ly"] * model.C * model.YEAR
                if legs["coast_ly"] < 0:
                    break
                gas = (
                    length
                    * 2e5
                    * 1.4
                    * 1.67262e-27
                    * model.C**2
                    * (gamma - 1)
                    * (1 if name == "coast" else 0.5)
                )
                phases[name] = dict(
                    neutral_J_m2=gas * neutral,
                    charged_J_m2=gas * (1 - neutral),
                    dust_J_m2=0.01 * gas,
                )
            yield dict(
                speed=speed,
                accel=g,
                neutral=neutral,
                legs=legs,
                reachable=bool(phases),
                incident=phases,
                grain_J={
                    str(kg): kg * (gamma - 1) * model.C**2 for kg in (1e-12, 1e-9, 1e-6)
                },
            )


def spacing():
    for x, angle in product((22, 100), (0.1, 0.5, 2)):
        shift = x * tan(radians(angle)) + 0.05
        area = pi * (3 + shift) ** 2
        # Compare an undersized equal-radius stop and the enlarged screen.
        overlap = 2 * 3**2 * acos(shift / 6) - shift * sqrt(36 - shift**2) / 2
        for transmission in (0.001, 0.1):
            flux = 59500 / (pi * 4.1**2)
            aft = pi * 9
            yield dict(
                spacing_m=x,
                angle_deg=angle,
                forward_m2=area,
                transmission=transmission,
                front_incident_W=flux * area,
                aft_W=flux * transmission * aft,
                equal_disk_aft_W=flux * (aft - overlap + overlap * transmission),
            )


def contacts():
    # Matched R1.6 example IDs only. Provisional material responses per first contact.
    path = OUT.parent / "r16/paired-example.jsonl"
    for line in path.read_text().splitlines():
        p = json.loads(line)
        mu = p["contact"]["cos_incidence_abs"] if p["contact"] else 1
        depth = {"front": 0.4, "magnet_hardware": 0.08}.get(p["outcome"], 0)
        intercepted = p["kinetic_mev"] * (1 - exp(-depth / max(mu, 1e-9)))
        yield dict(
            pair=p["source_id"],
            field=p["field"],
            outcome=p["outcome"],
            input_MeV=p["kinetic_mev"],
            local_MeV=0.7 * intercepted,
            secondaries_MeV=0.3 * intercepted,
            remaining_MeV=p["kinetic_mev"] - intercepted,
        )


def switching():
    # Linear crossfade or resistor dump. Flux linkage lambda_i = L I_i + M sum(I_j).
    for seconds, mode in product((1, 60, 600), ("transfer", "quench", "common bus")):
        rows = []
        for i in range(101):
            t = seconds * i / 100
            currents = [1e4 * (1 - i / 100), 1e4 * i / 100, 0, 0]
            slope = [-1e4 / seconds, 1e4 / seconds, 0, 0]
            if mode != "transfer":
                currents = [1e4 * exp(-t / seconds), 0, 0, 0]
                slope = [-currents[0] / seconds, 0, 0, 0]
            volts = [0.9 * v + 0.1 * sum(slope) for v in slope]
            rows.append(
                dict(
                    t=t,
                    volts=volts,
                    current_A=currents,
                    dump_W=0 if mode == "transfer" else currents[0] ** 2 / seconds,
                )
            )
        yield dict(
            mode=mode,
            seconds=seconds,
            available_spares=0 if mode == "common bus" else 3,
            max_induced_V=max(abs(x) for r in rows for x in r["volts"]),
            samples=rows[::10],
            dump_J=0 if mode == "transfer" else 0.5e8 * (1 - exp(-2)),
        )


def exposure(trace):
    # A transfer-coefficient sensitivity, never a crew dose estimate for flight.
    with (OUT.parent / "habitat-h2/columns.csv").open() as f:
        rows = [
            x
            for x in csv.DictReader(f)
            if x["sample"] in ("D4", "D2", "D1") or x["sample"].startswith("cot")
        ]
    for point, plug in product(rows, ("open", "closed")):
        water = float(point[f"water_{plug}_20cm_pct"]) / 100
        tank = float(point["aft_tank_hit_pct"]) / 100
        total = [0.0, 0.0, 0.0]
        for a, b in zip(trace, trace[1:]):
            dt = b["year"] - a["year"]
            fill = (a["working_t"] + b["working_t"]) / (2 * GEOMETRY[19.5]["capacity"])
            # Unit fields of 1 mGy/y in each channel. Independent coverage assumption.
            for i, mu in enumerate((0.5, 0.1, 0.25)):
                total[i] += dt * (1 - water * mu) * (1 - tank * fill * mu)
        yield dict(
            location=point["sample"],
            doors=plug,
            unit_field_mGy=dict(zip(("charged", "neutral", "secondary"), total)),
        )


def optics():
    for radius, temp, range_m in product((1e-5, 1e-3, 0.1), (285, 1250), (1e4, 1e6)):
        # Bolometric, unresolved gray target at 100 K against stray hull radiation.
        ratio = (100 / temp) ** 4 * pi * (radius / range_m) ** 2 / 1e-12
        yield dict(
            radius_m=radius,
            background_K=temp,
            range_m=range_m,
            signal_background=ratio,
            warning_s=range_m / (0.5 * model.C),
        )


def rooms():
    for mode, night, gravity, failure in product(
        ("dark", "live", "simulated"),
        (True, False),
        (-1, 1),
        ("normal", "freeze", "wireless", "isolated"),
    ):
        watts = {"dark": 5, "live": 130, "simulated": 200}[mode] * (0.4 if night else 1)
        age = 5 if failure in ("freeze", "isolated") else 0.1
        yield dict(
            mode=mode,
            night=night,
            gravity=gravity,
            failure=failure,
            stale=mode == "live" and age > 1,
            wired_required=failure in ("wireless", "isolated"),
            panel_W=watts,
            waste_W=watts,
            crew_recognition=None,
            glare=None,
            comfort=None,
            errors=None,
            verified_access=None,
        )


def fleet(
    n,
    patrol,
    rate,
    travel,
    charge,
    blocked,
    *,
    cameras=48,
    stock=40,
    seed=438,
    bypass=False,
):
    rng = random.Random(seed)
    horizon = 15 * 365.25 * 24
    # Fit the 6/5/3 split at 14. One heavy unit disabled from launch.
    inspectors, arms, heavy = {8: (3, 3, 2), 11: (5, 4, 2), 14: (6, 5, 3)}[n]
    free = [0.0] * min(inspectors, arms)
    spares = stock
    delays = []
    stranded = 0
    offline_until = [0.0] * cameras
    t = 0
    while True:
        t += rng.expovariate(rate * cameras / (365.25 * 24))
        if t >= horizon:
            break
        target = rng.randrange(cameras)
        if offline_until[target] > t:
            continue
        cut = blocked and target % 6 == 0
        if not spares or (cut and not bypass):
            stranded += 1
            offline_until[target] = horizon
            delays.append(horizon - t)
            continue
        i = min(range(len(free)), key=free.__getitem__)
        ready = max(free[i], t + (1 if patrol else 8))
        journey = travel * (2 if cut else 1)
        finish = ready + journey + 2
        free[i] = finish + journey + charge
        offline_until[target] = finish
        if finish > horizon:
            stranded += 1
        else:
            spares -= 1
        delays.append(min(finish, horizon) - t)
    return dict(
        robots=n,
        patrol=patrol,
        rate=rate,
        travel_h=travel,
        recharge_h=charge,
        blocked=blocked,
        events=len(delays),
        stranded=stranded,
        spares_used=stock - spares,
        max_delay_h=max(delays, default=0),
        unavailable_h=sum(delays),
        two_heavy_recovery=heavy - 1 >= 2,
    )


def replacement_trials(cameras):
    """Paired event streams for the service retrofit, 15 years per seed."""
    for stock, (blocked, bypass) in product(
        (40, 120, 160), ((False, False), (True, False), (True, True))
    ):
        rows = [
            fleet(
                14,
                True,
                0.08,
                0.5,
                1,
                blocked,
                cameras=cameras,
                stock=stock,
                seed=seed,
                bypass=bypass,
            )
            for seed in range(100)
        ]
        yield dict(
            stock=stock,
            blocked=blocked,
            bypass=bypass,
            missions_with_stranded=sum(r["stranded"] > 0 for r in rows),
            worst_stranded=max(r["stranded"] for r in rows),
            peak_spares_used=max(r["spares_used"] for r in rows),
            mean_unavailable_camera_hours=sum(r["unavailable_h"] for r in rows)
            / len(rows),
        )


def exchanges():
    for gravity, job, blocked in product(
        (-1, 1), ("cartridge", "tow", "rear shield"), (False, True)
    ):
        payload = {"cartridge": 6, "tow": 90, "rear shield": 350}[job]
        force = payload * (0.980665 * gravity + 0.1)
        sequence = (
            ["anchor", "isolate", "capture", "replace", "test", "return"]
            if job == "cartridge"
            else ["anchor", "capture", "release brake", "tow", "dock"]
        )
        failure = (
            "no second layer"
            if job == "rear shield"
            else (
                "rail blocked"
                if blocked
                else "anchor overload" if abs(force) > 200 else None
            )
        )
        yield dict(
            job=job,
            gravity=gravity,
            blocked=blocked,
            force_N=force,
            first=failure,
            sequence=[] if failure else sequence,
        )


def trials(trace):
    return dict(
        profiles=list(profiles()),
        spacing=list(spacing()),
        contacts=list(contacts()),
        switching=list(switching()),
        exposure=list(exposure(trace)),
        optics=list(optics()),
        rooms=list(rooms()),
        exchanges=list(exchanges()),
        fleet=[
            fleet(*v)
            for v in product(
                (8, 11, 14),
                (False, True),
                (0.02, 0.08),
                (0.5, 4),
                (1, 8),
                (False, True),
            )
        ],
    )
