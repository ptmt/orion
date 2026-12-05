"""Export matched charged-particle first contacts for a material-transport solver."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trace_r1 as r1
import compare_r12 as r12
import trace_r15 as r15

SCHEMA = "orion.first_contact.v1"
OUTCOMES_WITH_CONTACT = {"front", "interceptor", "catcher", "support", "magnet_hardware"}


def inputs(pair, cases):
    for beta, species, current, tag, y, z in cases:
        yield dict(pair=pair, beta=beta, species=species, nominal_ma_turn=current,
                   ray=tag, field_free_yz_at_x0_m=[y, z])


def ray_id(source):
    # JSON array identifier: layout, step and field state are deliberately absent.
    return json.dumps([source[k] for k in ("pair", "beta", "species", "nominal_ma_turn", "ray")],
                      separators=(",", ":"), allow_nan=False)


def kinetic_mev(species, beta):
    s = math.sqrt(1 - beta**2)
    return r1.SPECIES[species][0] * r1.C**2 / r1.E / 1e6 * beta**2 / (s * (1 + s))


def contact_record(loc, direction, normal, face):
    d = np.asarray(direction, dtype=float)
    n = np.asarray(normal, dtype=float)
    if not (np.isclose(np.linalg.norm(d), 1, atol=1e-6, rtol=0)
            and np.isclose(np.linalg.norm(n), 1, atol=1e-6, rtol=0)):
        raise ValueError(f"Non-unit direction or mesh normal on face {face}")
    n /= np.linalg.norm(n)
    return {"position_m": list(loc), "direction": d.tolist(), "mesh_normal": n.tolist(),
            "mesh_triangle": int(face), "cos_incidence_abs": min(1., abs(float(d @ n)))}


def run(args, stream, scene_hash):
    r12.self_test()
    wires, bvh, objects = r12.geometry(args.layout)
    for pair, w in wires.items():
        r15.parity(w)
    r1.field = r15.field
    subset = None if args.subset is None else set(json.loads(args.subset.read_text()))
    seen = set()
    for pair, w in wires.items():
        for heading in r12.HEADINGS:
            cases = [c for c in r12.sample(heading) if r1.SPECIES[c[1]][1]]
            matched = [(c, s, ray_id(s)) for c, s in zip(cases, inputs(pair, cases))]
            matched = [m for m in matched if subset is None or m[2] in subset]
            if not matched:
                continue
            seen.update(rid for _, _, rid in matched)
            for field_on in (False, True):
                hits = {}
                active_cases = [(be, sp, ma if field_on else 0., *rest)
                                for (be, sp, ma, *rest), _, _ in matched]

                def observe(i, loc, d, n, face):
                    hits[i] = contact_record(loc, d, n, face)

                end = r1.trace(pair, w, bvh, objects, args.step, args.start, sample=active_cases,
                               initialize=r12.initial_conditions, upstream=r12.UPSTREAM,
                               after_origin=240., contact_observer=observe)
                for i, ((_, source, rid), row) in enumerate(zip(matched, end, strict=True)):
                    outcome, obj, *point = row[5:]
                    hit = hits.get(i)
                    if (hit is not None) != (outcome in OUTCOMES_WITH_CONTACT):
                        raise RuntimeError(f"Missing/unexpected contact for {rid}, {outcome}")
                    result = {"schema": SCHEMA, "source_id": rid, "source": source, "layout": args.layout,
                              "scene_sha256": scene_hash, "near_step_m": args.step, "launch_x_m": args.start,
                              "field": "same" if field_on else "off",
                              "active_ma_turn": source["nominal_ma_turn"] if field_on else 0.,
                              "kinetic_mev": kinetic_mev(source["species"], source["beta"]),
                              "outcome": outcome, "object": obj, "endpoint_m": point, "contact": hit}
                    stream.write(json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n")
        stream.flush()
    if subset is not None and seen != subset:
        raise ValueError(f"Unknown input IDs: {sorted(subset - seen)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout", choices=("spaced", "compact"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--subset", type=Path, help="JSON array of source ID strings")
    parser.add_argument("--step", type=float, default=.25)
    parser.add_argument("--start", type=float, default=-320.)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if not (0 < args.step <= .25 and math.isfinite(args.start) and args.start < r12.UPSTREAM):
        parser.error("Use step in (0,.25] and finite start upstream of −120 m")
    import bpy
    with Path(bpy.data.filepath).open("rb") as scene:
        scene_hash = hashlib.file_digest(scene, "sha256").hexdigest()
    pending = args.output.with_name(args.output.name + ".pending")
    try:
        with pending.open("w") as stream:
            run(args, stream, scene_hash)
        pending.replace(args.output)
    finally:
        pending.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
