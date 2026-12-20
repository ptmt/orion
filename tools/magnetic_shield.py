"""Exploratory habitat toroids. SI units with x increasing from bow to stern."""

from math import pi, log, sqrt
from pathlib import Path
import json

OUT = Path(__file__).resolve().parents[1] / "docs/evidence/mission"
# Station limits and radii of meridional winding centerlines.
ZONES = {
    "fore": (14.3, 17.7, 1.55, 8.6),
    "barrel": (18, 37.6, 7.3, 8.6),
    "aft": (41.45, 44.95, 2.1, 4.5),
    "wide_aft": (41.45, 44.95, 2.1, 8.6),
}
LAYOUTS = {
    "off": (),
    "barrel": ("barrel",),
    "wrap": ("fore", "barrel", "aft"),
    "wide": ("fore", "barrel", "wide_aft"),
}
COILS = 12
MU0 = 4 * pi * 1e-7
# Equal magnitude of B*r in each toroid, T m. Opposite end polarities
# bend incoming positive axial particles outward at the respective entrances.
BR = 12.0
SIGN = {"fore": -1, "barrel": 1, "aft": 1, "wide_aft": 1}


def stock(name):
    x0, x1, a, b = ZONES[name]
    return dict(
        winding_m=2 * COILS * (x1 - x0 + b - a),
        MA_turn_per_coil=2 * pi * BR / (MU0 * COILS * 1e6),
        peak_ideal_T=BR / a,
        energy_GJ=pi * (x1 - x0) * BR**2 * log(b / a) / (MU0 * 1e9),
        peak_pressure_MPa=(BR / a) ** 2 / (2 * MU0 * 1e6),
    )


def wires(active, polarity=1):
    """Keep inactive coils as obstacles. Use positive circulation for positive B_phi."""
    from math import cos, sin, radians

    for name in LAYOUTS["wrap"]:
        x0, x1, a, b = ZONES[name]
        current = (
            SIGN[name] * polarity * stock(name)["MA_turn_per_coil"] * 1e6
            if name in active
            else 0
        )
        for i in range(COILS):
            az = radians(15 + i * 360 / COILS)
            path = [
                (x, r * cos(az), r * sin(az))
                for x, r in ((x0, a), (x1, a), (x1, b), (x0, b))
            ]
            for p, q in zip(path, path[1:] + path[:1]):
                yield *p, *q, current


def rays(n):
    from random import Random
    from math import sin, cos

    rng = Random(72)
    # Equal areas on a 20 m impact disk, started on a 32 m boundary sphere.
    # +/-X beams give separate checks for cold axial streams.
    for group in ("bow", "side", "stern", "axial_bow", "axial_stern"):
        for i in range(n):
            mu = {
                "bow": 0.5 + 0.5 * rng.random(),
                "side": rng.random() - 0.5,
                "stern": -0.5 - 0.5 * rng.random(),
                "axial_bow": 1.0,
                "axial_stern": -1.0,
            }[group]
            a = rng.random() * 2 * pi
            s = sqrt(1 - mu * mu)
            u = (mu, s * cos(a), s * sin(a))
            v = (-s, mu * cos(a), mu * sin(a))
            w = (0, -sin(a), cos(a))
            r = 20 * sqrt((i + 0.5) / n)
            b = rng.random() * 2 * pi
            p = [
                r * (cos(b) * v[j] + sin(b) * w[j]) - sqrt(32**2 - r * r) * u[j]
                for j in range(3)
            ]
            p[0] += 29.5
            yield group, (*p, *u)


def run(exe, active, rays, step, polarity=1):
    import subprocess

    parts = list(wires(active, polarity))
    lines = [(len(parts), step), *parts, *rays]
    data = "".join(" ".join(map(str, row)) + "\n" for row in lines)
    codes = subprocess.run(
        [exe], input=data, text=True, capture_output=True, check=True
    ).stdout
    if len(codes) != len(rays) or set(codes) - set("HEWU"):
        raise ValueError("invalid trace")
    return codes


def counts(off, on):
    return dict(
        habitat=on.count("H"),
        winding=on.count("W"),
        escaped=on.count("E"),
        unresolved=on.count("U"),
        new_crossings=sum(a != "H" and b == "H" for a, b in zip(off, on)),
        avoided_crossings=sum(a == "H" and b != "H" for a, b in zip(off, on)),
    )


def study(exe, n=1024):
    # q/p in (tesla metre)^-1 from rigidity in GV.
    proton = 0.938272 * 0.5 / sqrt(1 - 0.5**2)
    species = {
        "proton_0.5c": proton,
        "alpha_0.5c": 3.72738 * 0.5 / sqrt(0.75) / 2,
        "10_GV": 10,
    }
    samples = list(rays(n))
    groups = list(dict.fromkeys(group for group, _ in samples))
    baseline = run(exe, (), [(*row, 0) for group, row in samples], 0.06)
    result = dict(
        samples_per_group=n,
        rigidity_GV=species,
        off={
            g: counts(baseline[i * n : (i + 1) * n], baseline[i * n : (i + 1) * n])
            for i, g in enumerate(groups)
        },
        traces={},
    )
    for label, active, polarity in [
        ("barrel", LAYOUTS["barrel"], 1),
        ("wrap", LAYOUTS["wrap"], 1),
        ("reverse", LAYOUTS["wrap"], -1),
    ]:
        result["traces"][label] = {}
        for name, gv in species.items():
            batch = [(*row, 0.299792458 / gv) for group, row in samples]
            on = run(exe, active, batch, 0.12, polarity)
            result["traces"][label][name] = {
                group: counts(baseline[i * n : (i + 1) * n], on[i * n : (i + 1) * n])
                for i, group in enumerate(groups)
            }
            if label == "wrap" and name == "proton_0.5c":
                fine = run(exe, active, batch, 0.06, polarity)
                result["half_step_changed"] = sum(a != b for a, b in zip(fine, on))
                result["fine"] = {
                    group: counts(
                        baseline[i * n : (i + 1) * n], fine[i * n : (i + 1) * n]
                    )
                    for i, group in enumerate(groups)
                }
            print(
                label,
                name,
                [v["habitat"] for v in result["traces"][label][name].values()],
                flush=True,
            )
    return result


def field_at(point, active):
    """Independent endpoint formulation of the finite-segment integral, tesla."""
    from math import dist

    B = [0.0] * 3
    for *ends, current in wires(active):
        a, b = ends[:3], ends[3:]
        u = [p - x for p, x in zip(point, a)]
        v = [p - x for p, x in zip(point, b)]
        la, lb = dist(point, a), dist(point, b)
        factor = (
            1e-7
            * current
            * (la + lb)
            / (la * lb * (la * lb + sum(i * j for i, j in zip(u, v))))
        )
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            B[i] += factor * (u[j] * v[k] - u[k] * v[j])
    return B


def installation(label):
    """Increment above the reserved nose system, with separate warm controls."""
    if __package__:
        from . import mission
    else:
        import mission
    active = LAYOUTS[label]
    fit = mission.model.load(OUT / "magnetic-fit.json")
    for zone in active:
        row = fit["zones"][zone]
        if row["contacts"] or row["shadow_m"] < 0.15:
            raise ValueError("blocked winding envelope: " + zone)
        if abs(stock(zone)["winding_m"] - row["winding_m"]) > 1e-6:
            raise ValueError("rerun the magnetic fit")
    mass = {z: stock(z)["winding_m"] * 0.025 for z in active}
    # Charge 5 t electronics / dump package at the habitat midpoint.
    price = dict(
        **fit["scenarios"][label],
        diameter_m=fit["diameter_m"],
        installed_t=sum(mass.values()) + 5,
        additional_moment_t_m=sum(
            m * ((ZONES[z][0] + ZONES[z][1]) / 2 - 50) for z, m in mass.items()
        )
        + 5 * (29.5 - 50),
        control_kW=2,
    )
    result = mission.evaluate(habitat_field=price)
    energy = sum(stock(z)["energy_GJ"] for z in active)
    return dict(
        cost=price,
        ideal_stored_GJ=energy,
        ideal_60s_discharge_MW=energy * 1000 / 60,
        crew_point_T={
            name: sqrt(sum(x * x for x in field_at(p, active)))
            for name, p in mission.habitat_budget.columns.samples()
        },
        ship=mission.summary(result),
        auxiliary=result["auxiliary"],
        failures={
            fault: mission.flight(result, fault)["first"] for fault in mission.FAULTS
        },
    )


def write_budget():
    (OUT / "magnetic-budget.json").write_text(
        json.dumps(
            {label: installation(label) for label in ("barrel", "wrap")},
            indent=2,
            allow_nan=False,
        )
        + "\n"
    )


if __name__ == "__main__":
    import subprocess, tempfile

    write_budget()
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "trace"
        subprocess.run(
            [
                "c++",
                "-std=c++17",
                "-O3",
                str(Path(__file__).with_name("trace_habitat.cpp")),
                "-o",
                exe,
            ],
            check=True,
        )
        result = study(exe)
        (OUT / "magnetic-trace.json").write_text(json.dumps(result, indent=2) + "\n")
