"""One-time preparation of the clothed Mara mesh from CC0 MPFB data.

Usage: python3 film/performance/pack.py /path/to/mpfb2/src/mpfb/data
The movie builds from the resulting small, self-contained rig file offline.
"""

from collections import defaultdict
import gzip
import json
from pathlib import Path
import sys

source = Path(sys.argv[1])
vertices, faces = [], defaultdict(list)
for line in (source / "3dobjs/base.obj").read_text().splitlines():
    if line.startswith("v "):
        vertices.append(list(map(float, line.split()[1:])))
    elif line.startswith("g "):
        group = line[2:]
    elif line.startswith("f "):
        faces[group].append([int(k.split("/")[0]) - 1 for k in line.split()[1:]])
with gzip.open(source / "targets/macrodetails/caucasian-female-young.target.gz", "rt") as f:
    for line in f:
        i, *delta = line.split()
        vertices[int(i)] = [a + float(b) for a, b in zip(vertices[int(i)], delta)]
vertices = [(x / 10, -z / 10, y / 10) for x, y, z in vertices]
rig = source / "rigs/standard"
bones = json.loads((rig / "rig.default.json").read_text())
weights = json.loads((rig / "weights.default.json").read_text())["weights"]


def joint(d):
    if d["strategy"] == "CUBE":
        ids = {i for face in faces[d["cube_name"]] for i in face}
    elif d["strategy"] == "VERTEX":
        ids = [d["vertex_index"]]
    else:
        ids = d["vertex_indices"]
    return [round(sum(x) / len(x), 6) for x in zip(*(vertices[i] for i in ids))]


# Retain the joint centres, folding twist and facial helper weights into
# the nearest animated joint. Leave the garment surface separate from skin.
def driver(name):
    stem, _, side = name.partition(".")
    for limb in ("upperarm", "lowerarm", "upperleg", "lowerleg"):
        if stem.startswith(limb):
            return limb + "01." + side
    if stem.startswith("metacarpal"):
        return "wrist." + side
    if stem in ("neck02", "neck03"):
        return "neck01"
    if stem in (
        "root",
        "spine01",
        "spine03",
        "head",
        "jaw",
        "neck01",
        "eye",
        "foot",
        "wrist",
        "orbicularis03",
        "orbicularis04",
    ) or stem.startswith("finger"):
        return name
    return driver(bones[name]["parent"])


bind = defaultdict(dict)
for name, data in weights.items():
    key = driver(name)
    for i, weight in data:
        bind[i][key] = bind[i].get(key, 0) + weight
joints = {}
for key in sorted({driver(n) for n in bones}):
    b = bones[key]
    parent = b["parent"]
    while parent and driver(parent) == key:
        parent = bones[parent]["parent"]
    joints[key] = [joint(b["head"]), driver(parent) if parent else ""]
for side in ("L", "R"):
    joints["eye." + side][1] = "head"
    for lid in ("orbicularis03.", "orbicularis04."):
        joints[lid + side][1] = "head"
    for i in range(1, 6):
        key = f"finger{i}-3.{side}"
        joints[f"tip{i}.{side}"] = [joint(bones[key]["tail"]), key]

parts = {}
for name in (
    "body",
    "helper-tights",
    "helper-upper-teeth",
    "helper-lower-teeth",
    "helper-l-eyelashes-2",
    "helper-r-eyelashes-2",
):
    polygons = faces[name]
    if name == "body":
        polygons = [
            f
            for f in polygons
            if all(vertices[i][2] > 0.506 or abs(vertices[i][0]) > 0.365 for i in f)
        ]
    ids = sorted({i for f in polygons for i in f})
    index = {i: n for n, i in enumerate(ids)}
    parts[name] = dict(
        vertices=[[round(a, 6) for a in vertices[i]] for i in ids],
        faces=[[index[i] for i in f] for f in polygons],
        weights=[{k: round(v, 5) for k, v in bind[i].items() if v > 0.0001} for i in ids],
    )
out = Path(__file__).with_name("mara.json.gz")
out.write_bytes(
    gzip.compress(
        json.dumps(dict(joints=joints, parts=parts), separators=(",", ":")).encode(), mtime=0
    )
)
