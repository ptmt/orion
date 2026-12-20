"""D4 alternatives. Thicknesses in cm, from space to crew."""

STACKS = {
    "bare": [],
    "water": [("WATER", 20)],
    "poly": [("POLYETHYLENE", 20)],
    "glycerol": [("GLYCEROL", 20)],
    "al_out": [("Al", 1), ("WATER", 19)],
    "al_in": [("WATER", 19), ("Al", 1)],
    "mixed": [("Al", 1), ("WATER", 14), ("POLYETHYLENE", 5)],
    "tungsten": [("W", 0.5), ("WATER", 14.5), ("POLYETHYLENE", 5)],
    "extra": [("Al", 1), ("WATER", 20), ("POLYETHYLENE", 2)],
    "extra_water": [("WATER", 23)],
}
SOURCES = [
    ("proton", 145.15),
    ("proton", 200),
    ("proton", 1000),
    ("gamma", 1),
    ("gamma", 10),
    ("neutron", 10),
]

# NASA-STD-3001 Vol 1 Table 4.8-3, high-energy subset (MeV, protons/cm²/MeV)
# https://www.nasa.gov/reference/4-0-human-performance/
SPECTRUM = [
    (3.426e01, 1.641e08),
    (3.775e01, 1.298e08),
    (4.160e01, 1.022e08),
    (4.584e01, 8.008e07),
    (5.052e01, 6.136e07),
    (5.568e01, 4.700e07),
    (6.137e01, 3.600e07),
    (6.765e01, 2.754e07),
    (7.460e01, 2.103e07),
    (8.226e01, 1.603e07),
    (9.074e01, 1.219e07),
    (1.001e02, 9.237e06),
    (1.105e02, 6.966e06),
    (1.220e02, 5.234e06),
    (1.348e02, 3.908e06),
    (1.490e02, 2.902e06),
    (1.648e02, 2.134e06),
    (1.824e02, 1.560e06),
    (2.018e02, 1.131e06),
    (2.239e02, 8.074e05),
    (2.484e02, 5.714e05),
    (2.756e02, 4.006e05),
    (3.060e02, 2.773e05),
    (3.407e02, 1.862e05),
    (3.794e02, 1.230e05),
    (4.232e02, 8.060e04),
    (4.728e02, 5.236e04),
    (5.291e02, 3.367e04),
    (5.930e02, 2.141e04),
    (6.665e02, 1.337e04),
    (7.505e02, 8.141e03),
    (8.471e02, 4.859e03),
    (9.588e02, 2.856e03),
    (1.091e03, 1.633e03),
    (1.244e03, 9.199e02),
    (1.418e03, 5.152e02),
    (1.625e03, 2.802e02),
    (1.869e03, 1.486e02),
    (2.158e03, 7.696e01),
    (2.500e03, 3.891e01),
]


def spectrum_sampler():
    """Integrate each segment as a power law and invert its cumulative fluence."""
    import math
    from bisect import bisect_right

    edges = [0.0]
    segments = []
    for (a, y), (b, z) in zip(SPECTRUM, SPECTRUM[1:]):
        p = 1 + math.log(z / y) / math.log(b / a)
        edges.append(edges[-1] + a * y * ((b / a) ** p - 1) / p)
        segments.append((a, y, p))

    def sample(u):
        s = u * edges[-1]
        i = bisect_right(edges, s) - 1
        a, y, p = segments[i]
        return a * (1 + p * (s - edges[i]) / (a * y)) ** (1 / p)

    return edges[-1], sample


def shell(layers, densities):
    if __package__:
        from .habitat_columns import volume, interior
    else:
        from habitat_columns import volume, interior
    depth = mass = column = 0
    inner = volume(interior(0))
    for material, t in layers:
        depth += t
        previous = inner
        inner = volume(interior(depth / 100))
        rho = densities[material]
        column += t * rho
        mass += (
            (previous - inner)
            * rho
            * (1.05 if material in ("WATER", "GLYCEROL") else 1)
        )
    return dict(depth_cm=depth, inside_m3=inner, shelter_t=mass, column_g_cm2=column)


def absorb(row, fluence, density):
    # Uniform field over the 30 cm square, averaged over 15 cm of tissue.
    kg = 30 * 30 * 15 * density / 1000
    factor = fluence * 30 * 30 * 1.602176634e-13 * 1000 / kg
    return dict(row, mGy=factor * row["MeV"], mGy_se=factor * row["MeV_se"])


def report(directory):
    import json

    if __package__:
        from . import mission
    else:
        import mission
    output = {}
    for name, layers in STACKS.items():
        mono, solar = [
            json.loads((directory / (name + suffix + ".json")).read_text())
            for suffix in ("", "-solar")
        ]
        densities = mono["densities"]
        version = mono["version"]
        for run, sources in [(mono, SOURCES), (solar, [("proton", None)])]:
            if (
                run["name"] != name
                or [tuple(x) for x in run["layers"]] != layers
                or run["densities"] != densities
                or [(r["particle"], r["energy_MeV"]) for r in run["rows"]] != sources
                or run["version"] != version
            ):
                raise ValueError("inconsistent run " + name)
            fluence = spectrum_sampler()[0] if run is solar else 1e6
            if run["fluence_cm2"] != fluence:
                raise ValueError("unexpected source normalization")
            run["rows"] = [
                absorb(row, fluence, densities["TISSUE_SOFT_ICRP"])
                for row in run["rows"]
            ]
            for k in ("name", "layers", "densities", "version"):
                del run[k]
        design = shell(layers, densities)
        output[name] = dict(
            layers_cm=layers,
            version=version,
            densities_g_cm3=densities,
            **design,
            mono=mono,
            solar_tail=solar
        )
        if layers:
            r = mission.evaluate(shelter_t=design["shelter_t"])
            faults = {}
            for fault in ("none", "slot", "three fins"):
                run = mission.flight(r, fault)
                faults[fault] = dict(
                    stopped=run["stopped"],
                    first=run["first"],
                    min_hot_MW=min(
                        (x["hot_margin_MW"] for x in run["trace"]), default=None
                    ),
                )
            output[name].update(
                departure_t=r["phases"]["departure"]["mass_t"], faults=faults
            )
    return output


if __name__ == "__main__":
    import sys, json
    from pathlib import Path

    print(json.dumps(report(Path(sys.argv[1])), indent=2, allow_nan=False))
