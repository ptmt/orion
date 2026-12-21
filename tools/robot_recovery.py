"""Quasistatic recovery toward a lock at Orion's axial-to-radial turn."""
import json
from itertools import product
from math import hypot

if __package__:
    from .mission import OUT, installation, model
else:
    from mission import OUT, installation, model


def corner(mass, axial, drive, spacing, remaining):
    """Signed axes point toward the bow and radially inward, respectively.

    The follower's passive rail reacts only normal to its axial track.
    The leader is already on the radial track. Positive link load is tension.
    """
    if not 0 < remaining <= spacing:
        raise ValueError("Follower must still be on the axial segment")
    axial_force = mass * (axial + drive)
    radial_force = axial_force * (spacing - remaining) / remaining
    return dict(
        remaining_m=remaining,
        link_N=axial_force * hypot(remaining, spacing-remaining) / remaining,
        follower_rail_N=-radial_force,
        leader_anchor_N=hypot(mass*axial + axial_force, mass*drive + radial_force),
    )


def study():
    geometry = model.load(OUT / "robot-tow.json")
    rows = geometry["trials"]
    routes = {tuple(r["path"]) for r in rows}
    spacing = min(s for s in {r["spacing_m"] for r in rows}
                  if {tuple(r["path"]) for r in rows
                      if r["spacing_m"] == s and r["passes"]} == routes)
    mass = installation(48, 14)["robots"] / 14
    thrust = model.load()["mission"]["acceleration_g"] * 9.80665
    limit = 200
    cases = []
    for axial, drive in product((-thrust, thrust), (-.1, 0, .1)):
        straight = mass * abs(axial + drive)
        radial = mass * hypot(axial, drive)
        cases.append(dict(
            ship_axial_m_s2=axial, travel_accel_m_s2=drive,
            straight_pair_N=2*straight,
            straight_pair_margin_N=limit-2*straight,
            independent_peak_per_anchor_N=max(straight, radial),
            corner=[corner(mass, axial, drive, spacing, d)
                    for d in (spacing/2, .30, .10)],
        ))
    return dict(robot_kg=mass, spacing_m=spacing, anchor_limit_N=limit, cases=cases)


if __name__ == "__main__":
    (OUT / "robot-recovery.json").write_text(json.dumps(study(), indent=2)+"\n")
