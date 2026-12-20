"""Paired magnetic trials with isotropic monoenergetic interstellar particles."""

from concurrent.futures import ThreadPoolExecutor
from math import sqrt, pi, sin, cos
from random import Random
import json
import sys

if __package__:
    from . import magnetic_shield as field
else:
    import magnetic_shield as field

# GeV per nucleon and positive nuclear charge
SPECIES = {
    "p1": (1, 1, 0.938272, 1),
    "He1": (4, 2, 3.72738, 1),
    "Fe1": (56, 26, 52.09, 1),
    "p10": (1, 1, 0.938272, 10),
}
N = 16384


def boost(spec, mu, beta=0.5):
    a, z, m, t = spec
    e = m + a * t
    p = sqrt(e * e - m * m)
    gamma = 1 / sqrt(1 - beta**2)
    px = gamma * (p * mu + beta * e)
    ps = sqrt(px * px + p * p * (1 - mu * mu))
    # Lorentz-invariant d³p/E, times speed, relative to original flux
    return px / ps, ps / z, ps / p


def batch(spec, n):
    rng = Random(311)
    for _ in range(n):
        mu, gv, w = boost(spec, rng.uniform(-1, 1))
        a, b = rng.random() * 2 * pi, rng.random() * 2 * pi
        c, s = cos(a), sin(a)
        h = sqrt(1 - mu * mu)
        u = (mu, h * c, h * s)
        v = (-h, mu * c, mu * s)
        r = 32 * sqrt(rng.random())
        x, y, d = r * cos(b), r * sin(b), sqrt(32**2 - r * r)
        pos = [
            o + x * i + y * j - d * k
            for o, i, j, k in zip((29.5, 0, 0), v, (0, -s, c), u)
        ]
        yield (*pos, *u, 0.299792458 / gv), w


def compare(off, on, weights):
    result = field.counts(off, on)
    den = sum(w for w, x in zip(weights, off) if x == "H")
    ratio = sum(w for w, x in zip(weights, on) if x == "H") / den
    residual = sum(
        (w * ((y == "H") - ratio * (x == "H"))) ** 2
        for w, x, y in zip(weights, off, on)
    )
    result.update(
        entry_ratio=ratio, paired_se=sqrt(residual * len(off) / (len(off) - 1)) / den
    )
    return result


def study(exe, step=0.12):
    def trial(key):
        name, mult = key
        rows, _ = zip(*batch(SPECIES[name], N))
        return field.run(exe, field.LAYOUTS["wrap"] if mult else (), rows, step, mult)

    keys = [(name, mult) for name in SPECIES for mult in (0, 1, 3)]
    with ThreadPoolExecutor(6) as pool:
        traces = dict(zip(keys, pool.map(trial, keys)))
    out = {}
    for name, spec in SPECIES.items():
        weights = [w for row, w in batch(spec, N)]
        off = traces[name, 0]
        out[name] = dict(
            rays=N,
            off=field.counts(off, off),
            cases={
                str(mult): compare(off, traces[name, mult], weights) for mult in (1, 3)
            },
        )
    return out


if __name__ == "__main__":
    print(json.dumps(study(sys.argv[1], *map(float, sys.argv[2:])), indent=2))
