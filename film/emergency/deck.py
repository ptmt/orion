"""Rebuild the six-deck interior from the ship's quantised triangle cache."""

import struct, zlib
import numpy as np
from set11 import *

clean()
navy = paint("Insulated casing", (0.022, 0.036, 0.058), 0.52, 0.36, 103)
metal = paint("Brushed frame", (0.32, 0.4, 0.51), 0.77, 0.31, 110)
rubber = paint("Edge seal", (0.009, 0.014, 0.019), 0.1, 0.6)
white = paint("Bone", (0.61, 0.7, 0.8), 0.23, 0.42, 97)
amber = paint("Egress amber", (1, 0.19, 0.024), glow=5)
cold = paint("Backup strip", (0.31, 0.81, 1), glow=4)
printmat = paint("Legend", (0.75, 0.88, 0.94), glow=0.46)
orange = paint("Anodised handhold", (0.72, 0.13, 0.018), 0.29, 0.38, 150)
diffuser = paint("D4 service lights", (0.37, 0.69, 1), glow=2.1)


def surface(name, xyz, faces, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(xyz.tolist(), [], faces.reshape(-1, 3).tolist())
    mesh.materials.append(mat)
    mesh.update()
    return obj(name, mesh, (0, 0, 0))


def deck(level, offset=0):
    mats = {
        "Brushed alloy": metal,
        "Carbon": navy,
        "Water jacket": paint("Water", (0.017, 0.09, 0.18), 0.37),
        "Diffuser": diffuser,
        "Porcelain": white,
        "Marigold": orange,
        "Vermilion": paint("Locator", (0.56, 0.03, 0.012)),
        "Deck": paint("Floor", (0.09, 0.128, 0.183), 0.34, 0.5, 86),
        "Lettering": printmat,
        "Telemetry": cold,
        "Sand textile": paint("Restraint", (0.53, 0.31, 0.12), 0.05, 0.7, 155),
        "Stone": paint("Wall", (0.18, 0.22, 0.31), 0.28),
        "Spruce": paint("Cross", (0.03, 0.2, 0.16)),
    }
    data = zlib.decompress((ROOT / "renders/gamma/build/ascent.bin").read_bytes())
    p = 0
    while p < len(data):
        tag, n, m = struct.unpack_from("<32sII", data, p)
        tag = tag.strip(b"\0").decode()
        p += 40
        if tag[0] == "@":
            p += n * m * 3
            continue
        if tag[0] == str(level) and not tag.endswith("archive"):
            xyz = np.frombuffer(data, "<i2", 3 * n, p).reshape(3, n).cumsum(axis=1, dtype=np.int16).T
            xyz = xyz[:, [0, 2, 1]] * [0.0005, -0.0005, 0.0005]
            xyz[:, 2] += offset - 3 * (4 - level)
            faces = np.frombuffer(data, "<i2", m, p + 6 * n).cumsum(dtype=np.uint16)
            assert faces.max() < n
            surface("D" + tag, xyz, faces, mats.get(tag[1:], navy))
        p += 6 * n + 2 * m + 4 * n * tag.endswith("archive")


def cast(take, start=1):
    path = stage.OUT / "poses" / take
    poses = sorted(path.glob("*.xyz"))

    def xyz(file):
        points = np.fromfile(file, "<f4").reshape(-1, 3)
        if take == "lower":
            points[:, 2] -= 6
        if take == "reach":
            points[:, 2] = np.maximum(points[:, 2], 0.002)
        return points

    suit = paint("Crew textile", (0.25, 0.3, 0.4), 0, 0.62, 260)
    tree = suit.node_tree
    color = tree.nodes.new("ShaderNodeVertexColor")
    color.layer_name = "Tint"
    tree.links.new(color.outputs["Color"], tree.nodes["Principled BSDF"].inputs["Base Color"])
    base = xyz(poses[0])
    actor = surface(take, base, np.fromfile(path / "faces.bin", "<u4"), suit)
    tint = actor.data.color_attributes.new(name="Tint", type="FLOAT_COLOR", domain="POINT")
    tint.data.foreach_set("color", np.fromfile(path / "rgba.bin", "<f4"))
    actor.data.polygons.foreach_set("use_smooth", np.ones(len(actor.data.polygons), dtype=bool))
    actor.shape_key_add(name="Bind")
    if take == "refuge":
        x, y, z = base.T
        for id, (side, top, period) in enumerate(
            [(-1, False, 93), (1, False, 108), (-1, True, 97), (1, True, 88)]
        ):
            breath = actor.shape_key_add(name=f"Breath {id+1}")
            lift = (
                np.exp(-(((side * x - 2.11) / 0.28) ** 2) - ((y - 3.13) / 0.22) ** 2)
                * np.clip((z - 0.9 - 1.16 * top) * 8, 0, 1)
                * ((z > 1.5) == top)
            )
            raised = base.copy()
            raised[:, 2] += 0.007 * lift
            breath.data.foreach_set("co", raised.ravel())
            for frame in range(1, 270, 5):
                key(breath, frame, value=0.45 - 0.41 * cos(frame * tau / period + id * 1.6))
    else:
        times = [int(p.stem) - int(poses[0].stem) + start for p in poses]
        for j in range(1, len(times)):
            pose = actor.shape_key_add(name=poses[j].stem)
            pose.data.foreach_set("co", xyz(poses[j]).ravel())
            key(pose, times[j - 1], value=0)
            key(pose, times[j], value=1)
            if j + 1 < len(times):
                key(pose, times[j + 1], value=0)
    return actor


def egress():
    for s in (-1, 1):
        for j in range(6):
            solid(None, cold, (-2.2 + s * 0.58, j * 0.1 - 0.28, 0.036), (0.019, 0.06, 0.018), 0.003)
    light("Guide wash", (-2.96, 0.17, 0.26), (-2.19, -0.4, 1.05), 8, (0.18, 0.62, 1), 0.1, 0.54)
    light("Ladder beacon", (-1.78, -0.95, 2.44), (-2.22, -0.51, 1.26), 25, (1, 0.175, 0.038), 0.2, 0.07)


def gate():
    for s in (-1, 1):
        x = -2.2 + 0.52 * s
        solid(None, navy, (x, 1.121, 1.24), (0.078, 0.072, 1.54), 0.014)
        solid(None, cold, (x, 1.08, 1.24), (0.018, 0.016, 1.37), 0.006)
    solid(None, rubber, (-2.2, 1.02, 2.17), (0.896, 0.062, 0.216), 0.014)
    text(None, cold, (-2.2, 0.985, 2.17), "D4   /   MED BAY", 0.087)
    light("Bay door", (-2.22, 1.048, 2.22), (-2.22, 1.65, 0.6), 13, (0.27, 0.85, 1), 0.74, 0.054)
