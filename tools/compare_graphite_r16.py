"""Diagnostic overlay with EXFOR C0171011; no experimental rebin or fit claim."""
import argparse
from bisect import bisect_left
from collections import defaultdict
import hashlib
import json
from pathlib import Path

EXFOR_SHA256 = "e43166e07a3ef3aae55390233c928896dcc461b631fba70856c03c8c4452b421"


def measured(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != EXFOR_SHA256:
        raise ValueError(f"Expected pinned C0171 entry; unexpected SHA-256 {digest}")
    lines = path.read_text().splitlines()
    start = next(i for i, line in enumerate(lines) if line.split()[:2] == ["SUBENT", "C0171011"])
    data = next(i for i in range(start, len(lines)) if lines[i].split()[:3] == ["DATA", "4", "293"])
    if (lines[data+1].split() != ["ANG","E","DATA","ERR-T"]
            or lines[data+2].split() != ["ADEG","MEV","P/IN/MEVSR","P/IN/MEVSR"]
            or lines[data+296].split()[0] != "ENDDATA"):
        raise ValueError("Unexpected EXFOR table shape or units")
    rows = defaultdict(list)
    for line in lines[data+3:data+296]:
        angle, mev, value, error = map(float, line.split())
        rows[angle].append((mev, value, error))
    assert set(rows) == {7.5, 30., 60., 150.}
    assert all(all(a[0] < b[0] for a,b in zip(v,v[1:])) for v in rows.values())
    return rows


def interpolated_average(points, lo, hi):
    """Trapezoids on the published midpoints, not measured event counts."""
    x = [r[0] for r in points]
    if lo < x[0] or hi > x[-1]:
        return None

    def value(at):
        j = bisect_left(x, at)
        if at == x[j]:
            return points[j][1]
        a, b = points[j-1:j+1]
        return a[1] + (b[1]-a[1])*(at-a[0])/(b[0]-a[0])

    xy = [(lo,value(lo)), *[(u,v) for u,v,_ in points if lo < u < hi], (hi,value(hi))]
    return sum((b[0]-a[0])*(a[1]+b[1])/2 for a,b in zip(xy,xy[1:]))/(hi-lo)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("exfor",type=Path)
    p.add_argument("runs", type=Path, nargs="+")
    args = p.parse_args()
    obs = measured(args.exfor)
    out = {"source":"EXFOR C0171011", "sha256":EXFOR_SHA256,
           "comparison":"MC bin average vs piecewise-linear interpolation of centers, only over measured support",
           "warning":"Not exact experimental rebinning; no propagated EXFOR covariance or goodness of fit.",
           "measured": {str(angle): {"rows":len(pts), "min_mev":pts[0][0], "max_mev":pts[-1][0]}
                        for angle,pts in obs.items()}, "runs":{}}
    for path in args.runs:
        results = []
        data = json.loads(path.read_text())
        for s in data["spectra"]:
            angle, lo, hi = (s[k] for k in ("theta_deg", "low_mev", "high_mev"))
            experimental = interpolated_average(obs[angle],lo,hi)
            if experimental is None or experimental <= 0.:
                continue
            # A zero-count bin is retained, but its sample SE is not a confidence limit.
            results.append(dict(theta_deg=angle, low_mev=lo, high_mev=hi,
                                measured_interpolated=experimental,
                                simulated=s["yield_per_primary_sr_mev"], count=s["neutrons"],
                                mc_sample_se=s["sample_se_per_primary_sr_mev"],
                                mc_to_exp=s["yield_per_primary_sr_mev"]/experimental))
        out["runs"][path.stem] = results
    print(json.dumps(out, indent=2, allow_nan=False, sort_keys=True))


if __name__=="__main__":
    main()
