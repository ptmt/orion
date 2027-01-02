"""Surface and animate the same MPFB performers on the contact-solved meshes."""

import json
from functools import lru_cache
import bpy
import numpy as np
from mathutils import Matrix
from look import R, OUT, stock, rest, groom, FABRIC, HAIR, PEOPLE


@lru_cache
def base():
    return np.array(
        json.loads((R / "voyage5/crew.json").read_text())["parts"]["body"]["xyz"],
        dtype="f",
    ).reshape(-1, 3)


def material(name, color, rough=0.52, metal=0, tinted=False):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    bs = tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    if tinted:
        c = tree.nodes.new("ShaderNodeVertexColor")
        c.layer_name = "Tint"
        tree.links.new(c.outputs["Color"], bs.inputs["Base Color"])
    if name == "Flight twill":
        n = tree.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 1800
        n.inputs["Detail"].default_value = 2
        tree.links.new(
            tree.nodes.new("ShaderNodeTexCoord").outputs["Generated"], n.inputs[0]
        )
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.24
        bump.inputs["Distance"].default_value = 0.00044
        tree.links.new(n.outputs[0], bump.inputs["Height"])
        tree.links.new(bump.outputs[0], bs.inputs["Normal"])
        bs.inputs["Sheen Weight"].default_value = 0.16
    if name == "Retired hair cap":
        tree.links.new(
            tree.nodes.new("ShaderNodeBsdfTransparent").outputs[0],
            tree.nodes["Material Output"].inputs[0],
        )
    if name == "Eye film":
        bs.inputs["Coat Weight"].default_value = 0.57
        bs.inputs["Coat Roughness"].default_value = 0.075
    return m


def pigment(id):
    # Local globe coordinates from the 56 x 40 spherical rest mesh.
    j = np.arange(2337)
    a = j % 57 * 2 * np.pi / 56
    lat = (j // 57) * np.pi / 40
    x = -np.cos(a) * np.sin(lat)
    y = np.cos(lat)
    r = np.hypot(x, y)[:, None]
    ray = np.arctan2(y, x)[:, None]
    colour = np.array(
        [
            (0.135, 0.059, 0.022),
            (0.116, 0.055, 0.022),
            (0.066, 0.029, 0.012),
            (0.053, 0.102, 0.085),
        ][id]
    )
    iris = colour * (
        1 + 0.18 * np.sin(ray * 52 + r * 14) + 0.13 * np.cos(ray * 31 - r * 21)
    )
    iris = np.where(r < 0.148, 0.003, np.where(r > 0.303, iris * 0.37, iris))
    return np.where(r > 0.37, np.array([0.36, 0.312, 0.294]) * (1 - 0.37 * r), iris)


@lru_cache
def corrective(id):
    # Subtract the old bind variant, preserving animated eyelids and jaw.
    original = base().copy()
    x, y, z = original.T.copy()

    def ease(t):
        f = np.clip(t, 0, 1)
        return f * f * (3 - 2 * f)

    chin = (1 - ease((z - 0.60) / 0.054)) * ease((z - 0.54) / 0.055)
    original[:, 0] *= 1 + chin * (0.205 if id == 1 else -0.049)
    near = (z > 0.54) & (y < -0.085)
    nose = np.exp(-((z - 0.656) ** 2 + x * x) / 0.00037)
    original[near, 1] += (-0.0017 if id == 1 else 0.0035) * nose[near] - 0.002 * chin[
        near
    ] * ease((-y[near] - 0.1) / 0.032)
    original[near, 0] *= 1 + (0.08 if id == 1 else -0.05) * nose[near]
    delta = np.load(OUT / f"fine{id}.npy") - original
    delta[z < 0.55] = 0
    return delta


def surface(mesh, sections):
    coords = np.zeros((len(mesh.vertices), 3), "f")
    tint = mesh.color_attributes["Tint"]
    cs = np.empty((len(coords), 4), "f")
    tint.data.foreach_get("color", cs.ravel())
    indices = np.zeros(len(mesh.polygons), "i")
    mesh.materials.clear()
    local = {}
    j = 0
    for id, kind, start, n, face, count in sections:
        if kind == "skin":
            j = 0
        part = cs[start : start + n, :3]
        if kind == "skin":
            coords[start : start + n] = (
                np.load(OUT / f"fine{id}.npy") if id in (1, 3) else base()
            )
            mat = stock(id)
        elif kind == "cloth":
            stripe = part[:, 0] / np.maximum(
                0.001, part[:, 0] + part[:, 1] + part[:, 2]
            )
            suit = np.linalg.norm(part, axis=1)
            mask = (suit > 0.047) & (
                np.max(part, axis=1) / np.maximum(0.00001, np.min(part, axis=1)) > 2.8
            )
            mask &= stripe > 0.2 if id != 1 else stripe < 0.1
            if id == 2:
                mask = (stripe > 0.36) & (suit > 0.1)
            if mask.any():
                part[mask] = (
                    np.array(FABRIC[id]) * (suit[mask] / np.median(suit[mask]))[:, None]
                )
            mat = material("Flight twill", (0, 0, 0), 0.78, tinted=True)
        elif (id == 3 and 21 <= j <= 23) or (id in (1, 2) and j in [12, 13]):
            mat = material("Retired hair cap", (0, 0, 0))
        elif kind in ("cap", "bun", "brows"):
            mat = material(
                PEOPLE[id] + " | Fibre", tuple(0.46 * c for c in HAIR[id]), 0.59
            )
        elif kind == "eye":
            part[:] = pigment(id)
            mat = material("Eye film", (1, 1, 1), 0.124, tinted=True)
        else:
            mat = material("Suit fittings", (0, 0, 0), 0.38, 0.22, True)
        if mat.name not in local:
            local[mat.name] = len(mesh.materials)
            mesh.materials.append(mat)
        indices[face : face + count] = local[mat.name]
        j += 1
    assert face + count == len(indices)
    tint.data.foreach_set("color", cs.ravel())
    mesh.polygons.foreach_set("material_index", indices)
    rest(mesh, coords)


def place_head(s, id, keys, attached=None):
    anchor = bpy.data.objects.new(PEOPLE[id] + " | Scalp", None)
    s.collection.objects.link(anchor)
    anchor.rotation_mode = "QUATERNION"
    previous = None
    for i, matrix in keys:
        loc, q, scale = matrix.decompose()
        if previous is not None and q.dot(previous) < 0:
            q.negate()
        previous = q.copy()
        anchor.location = loc
        anchor.rotation_quaternion = q
        anchor.scale = scale
        for key in ["location", "rotation_quaternion", "scale"]:
            anchor.keyframe_insert(key, frame=i)
    if attached is not None:
        anchor.parent = attached
    groom(s, id, anchor)


def finish_legacy(s):
    groups = json.loads((OUT / "motion/legacy.json").read_text())
    for o in list(s.objects):
        if o.name not in ("lower", "rungs", "refuge", "reach"):
            continue
        if o.name == "refuge":
            surface(o.data, groups)
            # The four sleeping heads remain anchored on the pillows.
            bind = base()
            mask = bind[:, 2] > 0.713
            inv = np.linalg.pinv(np.column_stack([bind[mask], np.ones(mask.sum())]))
            packed = np.empty((len(o.data.vertices), 3), "f")
            o.data.vertices.foreach_get("co", packed.ravel())
            for id, kind, start, n, *_ in groups:
                if kind != "skin":
                    continue
                m = inv @ packed[start : start + n][mask]
                place_head(s, id, [(1, Matrix(np.vstack([m.T, [0, 0, 0, 1]])))], o)
            continue
        subset = [g[:] for g in groups if g[0] == 3]
        offset, tri = subset[0][2], subset[0][4]
        for g in subset:
            g[2] -= offset
            g[4] -= tri
        surface(o.data, subset)
        # Reconstruct the scalp transform on the baked ladder and reach takes.
        # Fit on the rigid cranium, away from brows, lips and eyelids.
        bind = base()
        mask = bind[:, 2] > 0.713
        A = np.column_stack([bind[mask], np.ones(mask.sum())])
        inv = np.linalg.pinv(A)
        # These performances carry the pre-transfer head inside shape keys.
        for key in o.data.shape_keys.key_blocks:
            data = np.empty((len(o.data.vertices), 3), "f")
            key.data.foreach_get("co", data.ravel())
            local = inv @ data[: len(bind)][mask]
            data[: len(bind)] += corrective(3) @ local[:3]
            key.data.foreach_set("co", data.ravel())

        def transforms():
            packed = np.empty((len(o.data.vertices), 3), "f")
            for f in range(s.frame_start, s.frame_end + 1):
                s.frame_set(f)
                ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
                ev.data.vertices.foreach_get("co", packed.ravel())
                m = inv @ packed[: len(bind)][mask]
                yield f, Matrix(np.vstack([m.T, [0, 0, 0, 1]]))

        place_head(s, 3, transforms(), o)
