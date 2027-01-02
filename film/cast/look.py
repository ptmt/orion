"""One set of packed skin atlases and one camera pipeline for all units."""

from pathlib import Path
import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
R = HERE.parents[1] / "renders"
OLD = R / "voyage24"
OUT = R / "voyage25"
OUT.mkdir(exist_ok=True)
PEOPLE = ("Mara", "Ilya", "Crew 04", "Li Yan")
FABRIC = [
    (0.49, 0.093, 0.025),
    (0.021, 0.097, 0.171),
    (0.53, 0.39, 0.19),
    (0.238, 0.023, 0.042),
]
HAIR = [
    (0.026, 0.013, 0.008),
    (0.023, 0.011, 0.007),
    (0.007, 0.004, 0.003),
    (0.105, 0.031, 0.013),
]
DYE = [(1, 0.98, 0.95), (0.76, 0.71, 0.64), (0.39, 0.313, 0.273), (1.05, 1.04, 1.01)]


def stock(person):
    label = PEOPLE[person]
    if existing := bpy.data.materials.get(label + " | Flight skin"):
        return existing
    source = OLD / ("portrait.blend" if person in (1, 3) else "awake.blend")
    name = ("Mara" if person == 2 else label) + " | Complexion"
    if Path(bpy.data.filepath) == source:
        mat = bpy.data.materials[name]
    else:
        with bpy.data.libraries.load(str(source)) as (_, dst):
            dst.materials = [name]
        mat = dst.materials[0]
    mat.name = label + " | Flight skin"
    tree = mat.node_tree
    bs = tree.nodes["Principled BSDF"]
    bs.inputs["Subsurface Weight"].default_value = 0.24
    bs.inputs["Subsurface Scale"].default_value = 0.00175
    color = bs.inputs["Base Color"]
    dye = tree.nodes.new("ShaderNodeMixRGB")
    dye.blend_type = "MULTIPLY"
    dye.inputs[0].default_value = 1
    dye.inputs[2].default_value = (*DYE[person], 1)
    tree.links.new(color.links[0].from_socket, dye.inputs[1])
    tree.links.new(dye.outputs[0], color)
    return mat


def rest(mesh, p):
    # The same rest-space atlas follows armature deformation and point caches.
    uv = mesh.attributes.get("Epidermis") or mesh.attributes.new(
        "Epidermis", "FLOAT_VECTOR", "POINT"
    )
    coords = np.zeros_like(p, dtype="f")
    coords[:, 0] = np.clip(0.5 + p[:, 0] * 5, 0.002, 0.998)
    coords[:, 1] = np.clip((p[:, 2] - 0.571) * 5, 0.002, 0.998)
    coords[(p[:, 2] < 0.55) | (p[:, 1] > -0.052), :2] = (0.885, 0.64)
    uv.data.foreach_set("vector", coords.ravel())


def actor(body, person):
    mesh = body.data
    p = np.empty(len(mesh.vertices) * 3, "f")
    mesh.vertices.foreach_get("co", p)
    if person in (1, 3) and mesh.shape_keys is None:
        neutral = np.load(OUT / f"head{person}.npy")
        keep = neutral[:, 2] > 0.55
        p.reshape((-1, 3))[keep] = neutral[keep]
        mesh.vertices.foreach_set("co", p)
    mesh.materials[0] = stock(person)
    rest(mesh, p.reshape((-1, 3)))


def setup(s, proof=False, hero=False):
    r = s.render
    r.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "METAL"
    cy = s.cycles
    cy.device = "GPU" if any(dev.use for dev in prefs.devices) else "CPU"
    cy.samples = 4 if proof else (10 if hero else 7)
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.055
    cy.adaptive_min_samples = 3
    cy.use_denoising = True
    cy.denoising_prefilter = "FAST"
    cy.use_animated_seed = False
    cy.max_bounces = 4
    cy.diffuse_bounces = 2
    cy.glossy_bounces = 2
    cy.sample_clamp_indirect = 4
    r.resolution_x, r.resolution_y = (768, 320) if proof else (1920, 800)
    r.resolution_percentage = 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1
    r.fps = 24
    r.fps_base = 1
    r.use_persistent_data = True
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    r.image_settings.compression = 15
    r.use_overwrite = False
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    bpy.context.preferences.filepaths.save_version = 0


def shoot(s, name, ranges, preview, proof):
    s.frame_start, s.frame_end = ranges[0][0], ranges[-1][1]
    if proof:
        for i in preview:
            s.frame_set(i)
            s.render.filepath = str(OUT / "proofs" / f"{name}-{i:04d}.png")
            bpy.ops.render.render(write_still=True)
        return
    s.render.filepath = str(OUT / name / "####")
    s.frame_set(s.frame_start)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / (name + ".blend")), compress=True)
    for a, b in ranges:
        s.frame_start, s.frame_end = a, b
        bpy.ops.render.render(animation=True)


def crown(s, parent, hair):
    """Continue Ilya's fringe back to the part exposed when he looks down."""
    rng = np.random.default_rng(108)
    curves = bpy.data.curves.new("Crown", "CURVE")
    curves.dimensions = "3D"
    curves.bevel_depth = 0.00022
    curves.bevel_resolution = 0
    curves.materials.append(hair)
    for _ in range(780):
        x = rng.uniform(-0.057, 0.055)
        height = rng.normal(0, 0.0016)
        sweep = rng.uniform(0.002, 0.009)
        lock = curves.splines.new("POLY")
        lock.points.add(14)
        for i, p in enumerate(lock.points):
            t = i / 14
            u = 0.018 * (1 - t) ** 2 + x * (2 * t - t * t)
            p.co = (
                u + sweep * np.sin(3.14 * t),
                -0.035 - 0.079 * t + 0.013 * (x / 0.057) ** 2 * t,
                0.818 + height + 0.007 * np.sin(4.4 * t) - 0.016 * t**4
                - 0.008 * (u / 0.057) ** 2,
                1,
            )
            p.radius = 1 - 0.9 * t**6
    obj = bpy.data.objects.new("Crown", curves)
    s.collection.objects.link(obj)
    obj.parent = parent
    if parent.type == "ARMATURE":
        obj.parent_type = "BONE"
        obj.parent_bone = "head"
        obj.location = -parent.data.bones["head"].tail_local


def groom(s, person, parent):
    """Reuse the portrait hair curves in their original bind coordinates."""
    from mathutils import Matrix

    file = OLD / ("portrait.blend" if person in (1, 3) else "awake.blend")
    collection = PEOPLE[person] if person in (1, 3) else "MARA   /   D3"
    if person == 2:
        file = OLD / "decks.blend"
        collection = "Crew 04"
    with bpy.data.libraries.load(str(file)) as (_, dst):
        dst.collections = [collection]
    for o in list(dst.collections[0].objects):
        if o.hide_render or not o.name.startswith(
            ("Undercoat", "Loose ends", "Whiskers", "Comb", "Coil", "Crop", "Strands")
        ):
            continue
        if person == 2 and o.name.startswith("Coil"):
            continue
        if person == 1 and o.name.startswith("Undercoat"):
            crown(s, parent, o.data.materials[0])
        s.collection.objects.link(o)
        o.parent = parent
        o.matrix_parent_inverse = Matrix.Identity(4)
        o.parent_type = "OBJECT"
        o.matrix_basis = Matrix.Identity(4)
        if parent.type == "ARMATURE":
            o.parent_type = "BONE"
            o.parent_bone = "head"
            o.location = -parent.data.bones["head"].tail_local
    bpy.data.collections.remove(dst.collections[0])


def coiffure(s, rig, person):
    if person not in [1, 3]:
        return
    for o in rig.users_collection[0].objects:
        if o.name.startswith(("Bob", "Crop", "Strands", "Fringe", "Loose ends")):
            o.hide_render = True
    groom(s, person, rig)
