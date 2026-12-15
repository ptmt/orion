"""Exact source weights for Orion's idealized flight, before material transport."""
from dataclasses import dataclass
import argparse
from bisect import bisect_right
import json
import math

from compare_dust_profiles import CASES, compare

from simulate_dust_flight import D, LY

PATH_LY = D/LY
# Piecewise uniform medium [end fraction, H/cm^3].
UNIFORM = ((1., .20),)
PATCH_BEFORE = ((.30, .15), (.50, .40), (1., .15))
PATCH_AFTER = ((.50, .15), (.70, .40), (1., .15))


@dataclass(frozen=True)
class Piece:
    phase: str
    face: str
    start_ly: float
    end_ly: float
    start_MeV: float
    end_MeV: float
    H_column_m2: float

    def fold(self, energies, values):
        """Column times mean of a piecewise-linear response on occupied support."""
        lo, hi = sorted((self.start_MeV, self.end_MeV))
        if lo < energies[0] or hi > energies[-1]:
            raise ValueError("Response grid does not cover the occupied source")

        def at(e):
            i = min(bisect_right(energies, e) - 1, len(energies) - 2)
            f = (e - energies[i]) / (energies[i+1] - energies[i])
            return values[i] + f * (values[i+1] - values[i])

        if hi == lo:
            return self.H_column_m2 * at(lo)
        edges = [lo, *(e for e in energies if lo < e < hi), hi]
        integral = sum((b-a)*(at(a)+at(b))/2 for a,b in zip(edges, edges[1:]))
        return self.H_column_m2 * integral / (hi-lo)


def pieces(profile, medium=UNIFORM, flip_at_braking=False, display_cuts=()):
    if (not medium or medium[-1][0] != 1 or
        any(not math.isfinite(end) or not math.isfinite(n) or n < 0
            or not prior < end <= 1
            for prior, (end, n) in zip([0., *(p[0] for p in medium[:-1])], medium))):
        raise ValueError("Expected increasing medium boundaries through path end")
    if any(not math.isfinite(x) or not 0 <= x <= PATH_LY for x in display_cuts):
        raise ValueError("Display boundaries must lie on the flight")
    bounds = [(end*PATH_LY, n) for end, n in medium]
    edges = [*(x for x, _ in bounds), *display_cuts]
    phases = profile["phase_ledgers"]
    peak = profile["peak_H_MeV"]
    x0 = 0.
    for i, data in enumerate(phases):
        phase = data["phase"]
        x1 = PATH_LY if i == len(phases)-1 else x0+data["distance_ly"]
        face = "aft" if flip_at_braking and phase == "braking" else "fore"
        cuts = sorted({x0, x1, *(x for x in edges if x0 + 1e-12 < x < x1 - 1e-12)})

        def energy(x):
            f = min(1., max(0., (x-x0)/(x1-x0)))
            if phase == "coast":
                return peak
            return peak*(f if phase == "acceleration" else 1-f)

        for a,b in zip(cuts, cuts[1:]):
            n = next(n for end,n in bounds if (a+b)/2 < end)
            yield Piece(phase, face, a, b, energy(a), energy(b), (b-a)*LY*n*1e6)
        x0 = x1


def fold_by_phase_face(source, energies, values):
    if (len(energies) < 2 or len(energies) != len(values)
        or any(not math.isfinite(x) for x in [*energies, *values])
        or any(b <= a for a,b in zip(energies, energies[1:]))):
        raise ValueError("Expected a finite, strictly increasing response grid")
    groups = {}
    for p in source:
        groups.setdefault((p.phase, p.face), []).append(p.fold(energies, values))
    return {k:math.fsum(v) for k,v in groups.items()}


def self_check():
    knots = (0.,113.,350.,600.,800.,1100.,1250.)
    kernel = (1.,1.,.8,.4,.7,.9,1.)  # synthetic, not a shield response
    results = {}
    for case in CASES:
        p = compare(*case)
        src = list(pieces(p, flip_at_braking=True))
        cnt = fold_by_phase_face(src, knots, (1.,)*len(knots))
        ene = fold_by_phase_face(src, knots, knots)
        for ph in p["phase_ledgers"]:
            name = ph["phase"]
            k = (name,"aft" if name == "braking" else "fore")
            assert math.isclose(cnt[k], ph["H_nuclei_m2"], rel_tol=1e-12)
            factor = 1. if name == "coast" else .5
            assert math.isclose(ene[k], cnt[k]*p["peak_H_MeV"]*factor, rel_tol=1e-12)
        coarse = fold_by_phase_face(src, knots, kernel)
        quarterly = [s for s in p["snapshots"] if s["marker"] == "quarterly"]
        six_month = [s for s in quarterly if math.isclose(s["ship_years"]*2, round(s["ship_years"]*2), abs_tol=1e-10)]
        sampled = [
            list(pieces(p, flip_at_braking=True, display_cuts=[s["distance_ly"] for s in cadence]))
            for cadence in (quarterly, six_month)
        ]
        for sequence in sampled:
            refined = fold_by_phase_face(sequence, knots, kernel)
            assert all(math.isclose(coarse[k], refined[k], rel_tol=1e-12) for k in coarse)
        for snapshot in six_month:
            x = snapshot["distance_ly"]
            left, right = [
                math.fsum(q.fold(knots, kernel) for q in seq if q.end_ly <= x+1e-12)
                for seq in sampled
            ]
            assert math.isclose(left, right, rel_tol=1e-12)
        results[case[0]] = [
            dict(phase=k[0], face=k[1], H_nuclei_m2=cnt[k], H_incident_MeV_m2=ene[k])
            for k in cnt
        ]

    nominal = compare(*CASES[0])
    def patch(medium, flip):
        return fold_by_phase_face(pieces(nominal, medium, flip), knots, kernel)
    a, b = patch(PATCH_BEFORE, True), patch(PATCH_AFTER, True)
    assert math.isclose(a[("acceleration","fore")],b[("braking","aft")],rel_tol=1e-12)
    assert math.isclose(b[("acceleration","fore")],a[("braking","aft")],rel_tol=1e-12)
    assert math.isclose(sum(patch(PATCH_BEFORE, False).values()),
                        sum(patch(PATCH_AFTER, False).values()),rel_tol=1e-12)
    try:
        fold_by_phase_face(pieces(compare(*CASES[-1])), (0.,1200.),(1.,1.))
    except ValueError:
        pass
    else:
        raise AssertionError("Narrow grid must reject the unresolved 0.90c source")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-check", action="store_true", required=True,
                        help="run analytic and synthetic closure checks")
    parser.parse_args()
    print(json.dumps(dict(status="passed", phase_face_closure=self_check(),
                          material_response_simulated=False), indent=2, allow_nan=False))
