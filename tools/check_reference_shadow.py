"""Check ideal first-hit geometric shadow for the committed Orion film geometry.

This is not a particle-transport calculation. It tests a solid reference disk
at x=0, without seams or material effects, against every flow azimuth at
each tilt angle. Blender world-space vertices are used, not bounding boxes.
"""
import math
import sys
import bpy

PREFIXES = {
    "Cool radiator panels": ("COOL | ",),
    "Hot wings and mounts": ("Emitter surface", "Panel backing seam",
                             "Longitudinal radiator header", "Panel standoff"),
    "Aft adapter (review not flight)": ("Inclined adapter leg", "Inboard clevis envelope",
                                       "Aft rail node envelope", "Candidate receiving cross-frame edge"),
}
group = sys.argv[sys.argv.index("--")+1]
assert group in ("film", "joint")
s = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
keys = list(PREFIXES)[:2] if group=="film" else list(PREFIXES)[2:]
print("Group | 0 deg margin | 0.4 deg margin | 1 deg margin | 2 deg margin | onset")
for name in keys:
    points = []
    objects = [ob for ob in s.objects if ob.type=="MESH" and not ob.hide_render
               and ob.name.startswith(PREFIXES[name])]
    assert objects, name
    for ob in objects:
        evaluated = ob.evaluated_get(dg)
        mesh = evaluated.to_mesh()
        for v in mesh.vertices:
            p = evaluated.matrix_world @ v.co
            if p.x <= 0:
                raise ValueError(f"{ob.name}: reference disk must be forward of all tested vertices")
            points.append((p.x,math.hypot(p.y,p.z)))
        evaluated.to_mesh_clear()
    limit = min(math.degrees(math.atan2(4.10-r,x)) for x,r in points)
    vals = [4.10-max(r+x*math.tan(math.radians(a)) for x,r in points) for a in (0,.4,1,2)]
    print(name, len(objects), "|", " | ".join(f"{v:+.3f} m" for v in vals), "|", f"{limit:.3f} deg")
