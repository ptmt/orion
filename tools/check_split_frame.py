"""Parametric screens for the split hull. SI units except tonnes, MW and m³."""

import csv
import json
from math import atanh, cos, exp, hypot, pi, sin, sqrt
from pathlib import Path
import sys

G = 0.980665
GAMMA = 1 / sqrt(1 - 0.65**2)
K = (GAMMA - 1) / 0.5
R = exp(atanh(0.5) * (1 + K) / (GAMMA * 0.65))
W = (R**2 - 1) / (1 + K)
HEAT = 0.25 * (GAMMA - 1) / (GAMMA * 0.65) * G * 299792458 / 1e9
# E, density, radial stock thickness, stepped. Material classes are sensitivities.
CASES = {
    "braced-Al10": (70e9, 2700, 0.010, True),
    "ring-Al10": (70e9, 2700, 0.010, True),
    "uniform-Al10": (70e9, 2700, 0.010, False),
    "stepped-Al10": (70e9, 2700, 0.010, True),
    "stepped-Al20": (70e9, 2700, 0.020, True),
    "stepped-steel5": (200e9, 7850, 0.005, True),
}

N = 12
ARM = 6.06
ENDS = [("fore", 18.21, -4.0, 1.2), ("aft", 40.8, 4.0, 1.8)]
BRACE_A = pi * (0.12**2 - 0.11**2)
BRACE_I = pi / 4 * (0.12**4 - 0.11**4)
RAIL_A = pi * (0.09**2 - 0.082**2)
RAIL_I = pi / 4 * (0.09**4 - 0.082**4)


def sections(length, case):
    E, rho, t, stepped = CASES[case]
    # Stay inside the narrowest radius in each interval, including transitions.
    for a, b, r in [
        (0, 18.21, 1.20),
        (18.21, 40.8, 0.75),
        (40.8, length - 4.8, 1.8),
        (length - 4.8, length, 0.9),
    ]:
        if not stepped:
            r = 0.75
        area = pi * (r * r - (r - t) ** 2)
        inertia = pi / 4 * (r**4 - (r - t) ** 4)
        if case in ("ring-Al10", "braced-Al10") and a == 18.21:
            area += N * RAIL_A
            inertia += N * (RAIL_I + RAIL_A * ARM**2 / 2)
            r = ARM + 0.09
        yield a, b, area * rho * (
            b - a
        ) / 1000, area, inertia / r, E * inertia, E * area


def critical(parts):
    # Constant compressive load, ideal pinned ends. Propagate y and y' for
    # y'' = -P y/EI. Find the fundamental
    # by stopping at the first zero in any interval. No step exceeds pi.
    low = 0.0
    high = min(pi * pi * ei / (b - a) ** 2 for a, b, _, _, _, ei, _ in parts)

    def crossed(p):
        y, slope = 0.0, 1.0
        for a, b, _, _, _, ei, _ in parts:
            k = sqrt(p / ei)
            c, s = cos(k * (b - a)), sin(k * (b - a))
            y, slope = c * y + s * slope / k, c * slope - s * k * y
            if y <= 0:
                return True
        return False

    for _ in range(60):
        p = (low + high) / 2
        if crossed(p):
            high = p
        else:
            low = p
    return high


def screen(q, case):
    L, C = q["L"], q["capacity"]
    parts = list(sections(L, case))
    stock = sum(s[2] for s in parts)
    disk = 0.2 * pi * (q["aft_disk_diameter_m"] / 2) ** 2
    # Increment over the old +40 t case. No credit for replacing unspecified
    # baseline hardware. Adapter and pickup mass is a sensitivity only.
    # Nine annular ties and two sets of radial transfer members.
    ties = (
        2700
        / 1000
        * (9 * 2 * pi * ARM * pi * (0.05**2 - 0.046**2) + 2 * N * (ARM - 0.75) * RAIL_A)
        if case == "ring-Al10"
        else 0
    )
    if case == "braced-Al10":
        ties = 2.7 * (
            2 * pi * ARM * (7 * pi * (0.05**2 - 0.046**2) + 2 * BRACE_A)
            + N * BRACE_A * sum(hypot(dx, ARM - r) for _, _, dx, r in ENDS)
        )
    extra = stock * 1.25 + ties + disk
    dry = q["base_dry_t"] + extra
    trapped = C / 24
    final = dry + trapped
    depart = final * R**2
    force = depart * 1000 * G
    sky = q["braced_sky"] if case == "braced-Al10" else q["sky_with_aft_fine"]
    assert not (q["guarded_mesh_pair_contacts"] or q["guarded_mesh_other_contacts"])
    assert q["guarded_core_gap_m"] > 0
    pcr = critical(parts)

    return dict(
        D=q["D"],
        crossed_members=len(q["member_contacts"]) if case == "braced-Al10" else "",
        sky_MW=sky["all_mw"],
        bank_capacity_MW=sky["bank_mw"],
        L=L,
        case=case,
        capacity_m3=C,
        spine_t=stock,
        pickups_t=stock * 0.25 + ties,
        disk_t=disk,
        dry_t=dry,
        departure_t=depart,
        force_MN=force / 1e6,
        shortening_mm=1000 * force * sum((b - a) / ea for a, b, *_, ea in parts),
        euler_MN=pcr / 1e6,
        euler_ratio=pcr / force,
        bay6_ratio=min(pi**2 * s[5] for s in parts) / 36 / force,
        single_m3=C - W * dry - (W + 1) * trapped,
        pair_m3=C - W * dry - (W + 1) * 2 * trapped,
        departure_MW=sky["all_mw"] - 5 - HEAT * depart,
        bank_MW=sky["bank_mw"] - 5 - HEAT * R * final,
        disk_diameter_m=q["aft_disk_diameter_m"],
        guard_mm=1000 * q["fore_residual_m"],
        core_gap_m=q["guarded_core_gap_m"],
        axis_m=q["cell_axis_m"],
    )


def phases(row, loss):
    # Healthy inventory depletes equally. The departure row assumes the
    # trapped share was segregated from launch. A single slot is at 15 degrees.
    C = row["capacity_m3"]
    z = loss * C / 24
    base = row["dry_t"] + z
    parts = list(sections(row["L"], row["case"]))
    for name, p in [("launch", 2), ("brake", 1), ("half", 0.5), ("end", 0)]:
        mass = base * R**p
        healthy = (mass - base) / ((24 - loss) * (1 + K))
        lateral = row["axis_m"] * (z - loss * healthy)
        torque = 1000 * G * lateral
        # Screen both signs of axial reaction and of bending. Peak axial
        # and eccentric loads are imposed together on the smallest section.
        stress = max(
            mass * 1000 * G / a + abs(torque) / mod for _, _, _, a, mod, *_ in parts
        )
        yield dict(
            D=row["D"],
            L=row["L"],
            case=row["case"],
            lost=loss,
            phase=name,
            total_t=mass,
            working_t=z + healthy * (24 - loss),
            source_t=healthy * (24 - loss) * K,
            y_m=lateral * cos(pi / 12) / mass,
            z_m=lateral * sin(pi / 12) / mass,
            torque_MNm=torque / 1e6,
            axial_MN=mass * G / 1000,
            edge_MPa=stress / 1e6,
            capacity_ok=healthy <= C / 24 + 1e-8,
        )


def cuts(row):
    """Illustrative distribution for the 115 m layout. Aggregate the two rings by bay."""
    assert row["L"] == 115 and row["case"] == "braced-Al10"
    C = row["capacity_m3"]
    parts = list(sections(115, row["case"]))
    nose = 0.2 * pi * (row["D"] / 2) ** 2
    skins = 0.05 * C
    residual = (
        row["dry_t"]
        - nose
        - row["disk_t"]
        - skins
        - row["spine_t"]
        - row["pickups_t"]
        - 40
    )
    assert residual > 0
    # Deliberately move the entire undetailed source between two stations.
    for source_x in [29.5, 110.2]:
        for phase in phases(row, 1):
            fluid = phase["working_t"]
            z = C / 24
            healthy = (fluid - z) / 23
            for trapped_bay in ["A", "B"]:
                loads = [
                    (0, "nose", nose),
                    (29.5, "H1 increment", 40),
                    (18.21, "forward pickup", row["pickups_t"] / 2),
                    (40.8, "aft pickup", row["pickups_t"] / 2),
                    (51, "A", skins / 2 + 12 * healthy),
                    (71.2, "B", skins / 2 + 12 * healthy),
                    (110.2, "unplaced dry", residual),
                    (source_x, "source", phase["source_t"]),
                    (115, "aft disk", row["disk_t"]),
                ]
                loads.extend(((a + b) / 2, "frame", m) for a, b, m, *_ in parts)
                loads = sorted(
                    (x, n, m + (z - healthy if n == trapped_bay else 0))
                    for x, n, m in loads
                )
                mass = sum(m for _, _, m in loads)
                assert abs(mass - phase["total_t"]) < 1e-7
                cm = sum(x * m for x, _, m in loads) / mass
                for x, name, m in loads:
                    forward = sum(mm for xx, _, mm in loads if xx <= x)
                    yield dict(
                        D=row["D"],
                        phase=phase["phase"],
                        trapped=trapped_bay,
                        source_x=source_x,
                        station_m=x,
                        item=name,
                        mass_t=m,
                        cm_x_m=cm,
                        aft_push_MN=G * forward / 1000,
                        fore_push_MN=G * (mass - forward) / 1000,
                        aft_pull_MN=-G * forward / 1000,
                    )


def connections(row):
    parts = list(sections(row["L"], row["case"]))
    a = parts[1][3]
    for phase in phases(row, 1):
        for factor in (1, 5, 10):
            # Two-axis circular section, a rail aligned with the bending plane.
            force = phase["axial_MN"] * 1e6 * factor
            moment = abs(phase["torque_MNm"]) * 1e6 * factor
            per = RAIL_A * (force / a + moment * ARM / (parts[1][5] / 70e9))
            arm = ARM - 0.75
            checks = {}
            for name, _, dx, r in ENDS:
                length = hypot(dx, ARM - r)
                axial = per * length / abs(dx)
                hoop = per * (ARM - r) / abs(dx) / (2 * sin(pi / N))
                checks.update(
                    {
                        name + "_brace_kN": axial / 1000,
                        name
                        + "_brace_ratio": pi**2 * 70e9 * BRACE_I / length**2 / axial,
                        name + "_ring_MPa": hoop / BRACE_A / 1e6,
                    }
                )
            yield dict(
                **checks,
                D=row["D"],
                phase=phase["phase"],
                g=factor / 10,
                axial_MN=force / 1e6,
                torque_MNm=moment / 1e6,
                edge_MPa=phase["edge_MPa"] * factor,
                euler_ratio=row["euler_MN"] * 1e6 / force,
                rail_kN=per / 1000,
                rail3_ratio=pi**2 * 70e9 * RAIL_I / 9 / per,
                rail6_ratio=pi**2 * 70e9 * RAIL_I / 36 / per,
                spoke_root_MPa=per * arm * 0.09 / RAIL_I / 1e6,
                spoke_tip_m=per * arm**3 / (3 * 70e9 * RAIL_I),
            )


def bounds(row, q):
    """First-order sensitivities. Hold the full structural mass even at zero coupling."""
    assert row["case"] == "braced-Al10"
    L = row["L"]
    charged = list(sections(L, row["case"]))
    bare = list(sections(L, "stepped-Al10"))

    def ratio(share):
        parts = charged.copy()
        segment = list(parts[1])
        segment[5] = bare[1][5] + share * (segment[5] - bare[1][5])
        parts[1] = tuple(segment)
        return critical(parts) / 1e6 / row["force_MN"]

    lo, hi = 0.0, 1.0
    for _ in range(50):
        share = (lo + hi) / 2
        if ratio(share) < 2:
            lo = share
        else:
            hi = share
    C = row["capacity_m3"]
    bank = q["braced_sky"]["damaged_bank_mw"]
    brake_load = row["bank_capacity_MW"] - row["bank_MW"]
    area = pi * (row["D"] / 2) ** 2
    jet = HEAT * row["departure_t"] / 0.25
    return dict(
        D=row["D"],
        L=L,
        uncoupled=ratio(0),
        quarter=ratio(0.25),
        half=ratio(0.5),
        full=ratio(1),
        share_for_2=hi if ratio(1) >= 2 else None,
        retained_headroom_t=row["single_m3"] / W,
        max_trapped_t=(C - W * row["dry_t"]) / (W + 1),
        three_fin_MW=bank,
        three_fin_margin_MW=bank - brake_load,
        one_ppm_margin_MW=row["sky_MW"] - 5 - jet,
        departure_jet_TW=jet,
        jet_ppm_limit=(row["sky_MW"] - 5) / jet,
        gas_peak_kW=59.5 * (row["D"] / 8.2) ** 2,
        incident_dust_GJ=1.769 * area,
        reverse_full_nose_diameter_m=row["D"]
        + 2 * (0.15 + L * sin(pi / 180) / cos(pi / 180)),
    )


def write(path, rows):
    with path.open("w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        out.writeheader()
        for row in rows:
            out.writerow(
                {k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()}
            )


def run(src, dest):
    data = json.loads(src.read_text())
    rows = [screen(q, c) for q in data for c in CASES]
    dest.mkdir(parents=True, exist_ok=True)
    # Keep a small test fixture, omitting raw per-fin samples and unsplit controls.
    keys = (
        "D",
        "L",
        "capacity",
        "single_trapped_margin_m3",
        "base_dry_t",
        "cell_axis_m",
        "aft_disk_diameter_m",
        "fore_residual_m",
        "guarded_mesh_pair_contacts",
        "guarded_mesh_other_contacts",
        "guarded_core_gap_m",
        "member_contacts",
    )
    compact = []
    for q in data:
        entry = {k: q[k] for k in keys}
        for field in ("sky_with_aft_fine", "braced_sky"):
            entry[field] = {k: v for k, v in q[field].items() if k != "sky"}
        compact.append(entry)
    (dest / "inputs.json").write_text(json.dumps(compact, indent=2) + "\n")
    write(dest / "frames.csv", rows)
    write(dest / "bounds.csv", [bounds(screen(q, "braced-Al10"), q) for q in data])
    write(
        dest / "phases.csv",
        [
            p
            for r in rows
            if r["case"] in ("braced-Al10", "stepped-Al10") and r["D"] in (16, 17, 19)
            for loss in (0, 1, 2)
            for p in phases(r, loss)
        ],
    )
    trial = next(r for r in rows if r["D"] == 19 and r["case"] == "braced-Al10")
    write(dest / "stations.csv", list(cuts(trial)))
    write(dest / "connections.csv", list(connections(trial)))
    return rows


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
