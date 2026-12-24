"""One external Blender library for the flight hardware in every film set."""

from pathlib import Path

SHIP = Path(__file__).resolve().parents[1] / "models/current/Orion.blend"
HULL = tuple(f"{i:02}" for i in range(1, 8))
COILS = "Trial   Habitat windings"


def link_ship(scene, groups=HULL, *, finishes=False, path=SHIP):
    """Override object transforms for staging. Meshes stay in the library.

    The windings travel with the pressure shell, including on partial builds.
    Use collection hierarchy overrides so Blender can resync added objects.
    """
    import bpy

    keys = set(groups)
    if "03" in keys:
        keys.add(COILS)
    with bpy.data.libraries.load(str(path), link=True) as (source, target):
        names = [
            name
            for name in source.collections
            if name[:2] in keys or name == COILS and COILS in keys
        ]
        if (
            len(names) != len(keys)
            or {n if n == COILS else n[:2] for n in names} != keys
        ):
            raise ValueError(f"Expected {sorted(keys)} in {path}, found {names}")
        target.collections = sorted(names)

    parts = {}
    materials = {}
    for original in target.collections:
        scene.collection.children.link(original)
        group = original.override_hierarchy_create(
            scene, bpy.context.view_layer, do_fully_editable=True
        )
        scene.collection.children.unlink(original)
        key = original.name if original.name == COILS else original.name[:2]
        parts[key] = group
        if finishes and key != COILS:
            for obj in group.objects:
                for slot in obj.material_slots:
                    mat = slot.material
                    if not mat:
                        continue
                    if mat not in materials:
                        local = mat.copy()
                        local.name = mat.name
                        materials[mat] = local
                    slot.link = "OBJECT"
                    slot.material = materials[mat]
    bpy.context.view_layer.update()
    return parts


def link_shield(scene):
    group = link_ship(scene, ("01",))["01"]
    shield = group.objects["Forward geometric screen"]
    for obj in group.objects:
        if obj != shield:
            obj.hide_render = obj.hide_viewport = True
    return shield
