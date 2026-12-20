"""Orion radiation audit. Geometric range and budget screens cannot certify crew dose."""

from math import isfinite, sqrt

if __package__:
    from . import habitat_columns as columns
else:
    import habitat_columns as columns

# NASA-STD-3001 Vol 1 Rev C §4.8, used as comparison criteria.
NASA = "https://www.nasa.gov/reference/4-0-human-performance/"
CAREER_MSV = 600
GCR_FREE_SPACE_MSV_DAY = 1.3
SPE_MSV = 250
NUCLEAR_MSV_YEAR = 20

# Selected projected ranges in liquid water, converted from mm to cm.
# https://www.hep.ucl.ac.uk/pbt/wiki/Proton_ranges (NIST PSTAR)
RANGE_CM = {145: 14.87, 150: 15.77, 170: 19.61, 175: 20.62, 200: 25.96, 250: 37.94}


def budget(years, prior_mSv=0, other_mSv=0):
    """Residual headroom, with equality at the career boundary disallowed."""
    if years <= 0 or any(
        not isfinite(v) or v < 0 for v in (years, prior_mSv, other_mSv)
    ):
        raise ValueError("invalid exposure or duration")
    remaining = CAREER_MSV - prior_mSv - other_mSv
    return dict(
        remaining_mSv=remaining,
        headroom=remaining > 0,
        mean_rate_must_be_below_mSv_day=max(0, remaining) / (365.25 * years),
    )


def path_screen(point, rays):
    """Count water paths shorter than each projected proton range. No scattering model."""
    paths = [columns.jacket(point, v) for v in columns.directions(rays)]
    return dict(
        noseward_cm=round(100 * columns.jacket(point, (-1, 0, 0))[0], 5),
        short_path_pct={
            state: {
                str(energy): round(
                    100 * sum(100 * p[index] + 1e-8 < length for p in paths) / rays, 4
                )
                for energy, length in RANGE_CM.items()
            }
            for state, index in (("closed", 0), ("both_open", 2))
        },
    )


def audit(r, rays=10000):
    if rays < 1:
        raise ValueError("positive ray count required")
    years = r["onboard_years"]
    beta = r["spec"]["mission"]["cruise_c"]
    days = {
        leg: r["legs"][leg + "_years"] * 365.25
        for leg in ("departure", "coast", "brake")
    }
    reference = {}
    # Constant effective dose rates for scale only. These are not measurements.
    for rate in (0.1, 0.5, 1.3):
        totals = {phase: duration * rate for phase, duration in days.items()}
        reference[str(rate)] = dict(
            phase_mSv=totals,
            mission_mSv=sum(totals.values()),
            exceeds_or_equals_career_limit=sum(totals.values()) >= CAREER_MSV,
        )
    water_t = columns.volume(columns.OUTER) - columns.volume(columns.SHELTER_INNER)
    if abs(r["ledger_t"]["shelter"] - 1.05 * water_t) > 1e-8:
        raise ValueError("shelter geometry differs from mission ledger")
    return dict(
        status="unverified",
        crew=r["spec"]["mission"]["crew"],
        mission_days=sum(days.values()),
        benchmark=NASA,
        career_limit_mSv=CAREER_MSV,
        zero_prior_all_sources=budget(years),
        reference_SPE_limit_mSv=SPE_MSV,
        GCR_free_space_design_limit_mSv_day=GCR_FREE_SPACE_MSV_DAY,
        nuclear_analogy_limit_mSv=NUCLEAR_MSV_YEAR * years,
        constant_rate_sensitivities_mSv_day=reference,
        cruise_stationary_proton_MeV=938.272 * (1 / sqrt(1 - beta * beta) - 1),
        water_t=water_t,
        rays_per_point=rays,
        projected_range_cm={str(e): v for e, v in RANGE_CM.items()},
        range_source="https://www.hep.ucl.ac.uk/pbt/wiki/Proton_ranges",
        geometry={name: path_screen(p, rays) for name, p in columns.samples()},
        # No normalized field, phantom or personal exposure histories are available.
        missing_evidence=[
            "Prior spaceflight dose and occupancy by crewmember",
            "Galactic ion spectra along the trajectory and reference solar event transport",
            "Neutral and charged interstellar fluxes and shield cascades",
            "Aft and fore converter emission spectra, angles, leakage and secondary production",
            "Validated material and magnetic transport through changing inventory and penetrations",
            "Organ absorbed doses, NASA effective dose and short-term organ limits",
        ],
        mission_effective_dose_mSv=None,
    )
