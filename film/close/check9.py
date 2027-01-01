"""Inspect packed texture maps and animated geometry in the three saved files."""

import sys
from pathlib import Path
import bpy
from math import degrees

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from inserts.check import check_cuts

out = here.parents[1] / "renders/voyage9"


def textures(names):
    for name in names:
        image = bpy.data.images[name]
        assert image.packed_file and image.size[0] >= 896, name
        assert image.colorspace_settings.name == "Non-Color", name
        print(name, image.size[:])


scene = check_cuts("base", [(1, "Base")], folder=out, size=(3072, 1728))
camera = scene.camera
assert not camera.animation_data and not camera.data.animation_data
assert abs(degrees(camera.data.angle_x) - 59) < 0.001
assert abs(camera.location.z - 1.62) < 1e-5
assert len(scene.objects["Ejecta"].data.vertices) > 300000
print("Locked camera", degrees(camera.data.angle_x))

scene = check_cuts("portrait", [(56, "Yan"), (120, "Ilya")], folder=out)
for name, begin, end, blink in [("Li Yan", 1, 56, 20), ("Ilya", 57, 120, 97)]:
    textures([name + " | Pigment", name + " | Skin relief"])
    actor = scene.objects[name]
    parts = actor.users_collection[0].objects

    def groom(prefix):
        return [o for o in parts if o.name.startswith(prefix) and not o.hide_render]

    brows = groom("Supercilium")
    hair = groom("Loose ends")
    assert len(brows) == 4 and len(hair) == 3 and not groom("Brow")
    assert len(groom("Cilia")) == 4
    assert sum(len(o.data.splines) for o in hair) > 7000
    assert sum(len(o.data.splines) for o in brows) > 900
    skin = groom("body")[0].data
    assert skin.attributes.get("Epidermis") and skin.shape_keys
    smile = skin.shape_keys.key_blocks["Half smile"]
    follow = hair[0].data.shape_keys.key_blocks["Settle"]

    def z(bone):
        return actor.pose.bones[bone].rotation_euler.z

    scene.frame_set(begin)
    head, eye, brow = z("head"), z("eye.L"), brows[0].location.z
    assert smile.value < 0.05
    scene.frame_set(begin + 15)
    assert abs(z("head") - head) < 0.025 and abs(z("eye.L") - eye) > 0.30
    assert brows[0].location.z > brow + 0.001
    scene.frame_set(blink)
    assert 0.56 < actor.pose.bones["orbicularis03.L"].rotation_euler.x < 0.66
    scene.frame_set(begin + 25)
    assert follow.value > 0.8
    scene.frame_set(begin + 41)
    assert follow.value < -0.4
    scene.frame_set(end)
    assert abs(z("head") - head) > 0.35 and smile.value > 0.71
    print(name, "expression and hair verified")

scene = check_cuts("awake", [(47, "First light")], folder=out)
textures(["Mara | Pigment", "Mara | Skin relief", "Iris fibres and capillaries"])
assert scene.objects["Waterline"].parent_bone == "orbicularis04.L"
tree = scene.objects["Cornea"].material_slots[0].material.node_tree
pupil = next(node for node in tree.nodes if node.type == "VALTORGB").color_ramp.elements[1]
upper = scene.objects["Mara"].pose.bones["orbicularis03.L"]
scene.frame_set(1)
assert pupil.position > 0.34 and upper.rotation_euler.x > 0.55
scene.frame_set(32)
assert upper.rotation_euler.x < 0.1
scene.frame_set(44)
assert pupil.position < 0.24 and upper.rotation_euler.x > 0.44
print("Mara focus and blink verified")
