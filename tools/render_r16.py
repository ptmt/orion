"""Render one actual matched R1.6 ray in Blender; optionally assemble the comparison.

Run in Blender with -- <paired-example.jsonl> <output-directory>.
Then run with system Python: render_r16.py --assemble <output-directory>.
"""
import json
from pathlib import Path
import sys

CASE = '["A",0.9,"He+",30.0,"+y:r4.5-1"]'
W, H = 1120, 365


def blender(reference, output):
    import bpy
    from mathutils import Vector

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import compare_r12 as r12
    import trace_r1 as r1

    rows = {r["field"]:r for r in map(json.loads, reference.read_text().splitlines())
            if r["source_id"] == CASE}
    if set(rows) != {"off","same"} or any(
        r["layout"] != "compact" or r["near_step_m"] != .25 or r["launch_x_m"] != -320.
        for r in rows.values()
    ):
        raise ValueError("Missing canonical compact paired example")

    wires, bvh, objects = r12.geometry("compact")
    s = bpy.context.scene
    points = {}
    for mode, last in rows.items():
        source = last["source"]
        tag = source["ray"]
        case = [(source["beta"], source["species"], last["active_ma_turn"],
                 tag, *source["field_free_yz_at_x0_m"])]
        path = []
        out, = r1.trace("A", wires["A"], bvh, objects, .25, -320., sample=case,
                        initialize=r12.initial_conditions, upstream=r12.UPSTREAM,
                        after_origin=240., observer=lambda _, p: path.append(tuple(p)))
        if out[5:7] != (last["outcome"], last["object"]) or (
            max(abs(a-b) for a,b in zip(out[7:], last["endpoint_m"])) > 1e-6
        ):
            raise RuntimeError(f"Trace no longer matches R1.6: {out}")
        points[mode] = [p for i,p in enumerate(path) if p[0] >= -9 and (i == 0 or p != path[i-1])]

    for c in s.collection.children:
        if c.name.startswith("09"):
            c.hide_render = True

    def emission(name, color, strength):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nodes = m.node_tree.nodes
        e = nodes.new("ShaderNodeEmission")
        e.inputs[0].default_value = (*color, 1)
        e.inputs[1].default_value = strength
        m.node_tree.links.new(e.outputs[0], nodes.get("Material Output").inputs[0])
        return m

    def curve(name, vertices, radius, mat, cyclic=False):
        data = bpy.data.curves.new(name, "CURVE")
        data.dimensions = "3D"
        data.bevel_depth = radius
        data.bevel_resolution = 2
        spline = data.splines.new("POLY")
        spline.points.add(len(vertices)-1)
        for p, xyz in zip(spline.points, vertices):
            p.co = (*xyz,1)
        spline.use_cyclic_u = cyclic
        o = bpy.data.objects.new(name, data)
        s.collection.objects.link(o)
        o.data.materials.append(mat)
        return o

    import math
    rings = emission("Payload plane reference", (.11,.42,.68), 1.65)
    curve("Protected radius 3 m at x=22 m",
          [(22,3*math.cos(j*math.tau/96),3*math.sin(j*math.tau/96)) for j in range(96)],
          .035, rings, True)
    cd = bpy.data.cameras.new("Matched R1.6 frame")
    cd.type = "ORTHO"
    cd.ortho_scale = 35.6
    cam = bpy.data.objects.new(cd.name, cd)
    s.collection.objects.link(cam)
    target=Vector((7.2,0.,0.))
    cam.location = target + Vector((-1.4,-24.,36.))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z","Y").to_euler()
    s.camera = cam
    s.render.engine = "CYCLES"
    s.cycles.samples = 48
    s.cycles.use_denoising = False
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W,H,100
    s.render.film_transparent = True
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    s.render.threads_mode = "FIXED"
    s.render.threads = 4

    for mode, color in (("off",(1.,.28,.045)),("same",(.06,.68,1.))):
        mat=emission(mode,color,3.8)
        line=curve(mode,points[mode],.066,mat)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.175, location=rows[mode]["endpoint_m"])
        endpoint=bpy.context.object
        endpoint.name=f"{mode} / {rows[mode]['outcome']}"
        endpoint.data.materials.append(mat)
        s.render.filepath=str(output/f"{mode}.png")
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(line,do_unlink=True)
        bpy.data.objects.remove(endpoint,do_unlink=True)


def assemble(output):
    from PIL import Image, ImageDraw, ImageFont

    canvas = Image.new("RGB",(W,962),"#0d141e")
    draw=ImageDraw.Draw(canvas)
    normal="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    bold="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

    def label(x,y,t,size,color="#eef4fa",strong=False):
        draw.text((x,y),t,font=ImageFont.truetype(bold if strong else normal,size),fill=color)

    label(30,18,"ORION  /  R1.6                                      BLENDER · ТРАССИРОВКА",14,"#7da3bf",True)
    label(30,40,"Один луч, два исхода",31,strong=True)
    label(30,82,"He⁺ · 0,9c · компактная компоновка · пара A · 30 МА·виток при включении",17,"#9eb1c5")

    for mode,y,color,title,summary in (
        ("off",122,"#ffab69","01   БЕЗ ПОЛЯ","Попадание в подвод к блоку C"),
        ("same",517,"#79ddff","02   С ПОЛЕМ","Пересечение плоскости внутри защиты"),
    ):
        draw.rounded_rectangle((18,y,W-19,y+380),radius=15,fill="#121f2b",outline="#263a4d")
        panel=Image.open(output/f"{mode}.png").convert("RGBA")
        canvas.paste(panel,(0,y+14),panel)
        label(34,y+10,title,15,color,True)
        label(35,y+348,summary,17,color,True)
        label(W-226,y+348,"Плоскость x = 22 м",15,"#a5bace")

    label(30,923,"Кольцо: радиус 3 м  ·  Линии показывают траектории до первого контакта или пересечения.",15,"#aabed0")
    label(30,943,"Это геометрическая проверка, не расчёт прохождения материала или дозы.",13,"#8299af")
    canvas.save(output/"orion-r16-pair.webp",quality=88,method=6)


if __name__ == "__main__":
    if "--assemble" in sys.argv:
        assemble(Path(sys.argv[-1]))
    else:
        reference, output = map(lambda s: Path(s).resolve(), sys.argv[sys.argv.index("--")+1:])
        output.mkdir(parents=True,exist_ok=True)
        blender(reference,output)
