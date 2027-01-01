"""Insert from frame 106 of descent.blend through frame 135, with the original keys."""

from shoot import cam, s, lamp, light, stage, save_only, OUT, bpy


def insert():
    from support import coords, ramp

    # Open the palm toward the camera side of the post. A tangent plane at
    # 26 mm protects the triangular mesh as well as the sampled vertices.
    keys = s.objects["rungs"].data.shape_keys.key_blocks
    for shape in keys:
        if shape.name == "Bind" or int(shape.name) < 30:
            continue
        v = coords(shape)
        x, y, z = v.T
        w = ramp((-2.27 - x) / 0.13) * ramp((-0.31 - y) / 0.22) * ramp((z - 1.03) / 0.156)
        # Keep the inside tips clear of horizontal rungs and move the
        # whole hand as one unit, easing off the correction at the elbow.
        dx, dy = -0.89, 0.456
        normal = dx * (x + 2.49) + dy * (y + 0.68)
        travel = max(0, 0.0265 - float(normal[w > 0.99].min()))
        x += w * dx * travel
        y += w * dy * travel
        shape.data.foreach_set("co", v.ravel())
    s.render.resolution_x, s.render.resolution_y = 1200, 500
    lamp("Ladder beacon.001", [(106, 18), (117, 6), (135, 22)])
    light(
        "Reflected repeater",
        (-2.87, -0.57, 2.38),
        (-2.5, -0.66, 1.66),
        4,
        (1, 0.25, 0.056),
        0.21,
        0.06,
    )
    light(
        "D4 floor guide",
        (-2.74, -0.08, 1.12),
        (-2.49, -0.55, 1.49),
        3.1,
        (0.19, 0.56, 1),
        0.115,
        0.35,
    )
    c = cam(
        "Fingers on rail",
        34,
        6.3,
        (106, (-2.762, -0.15, 2.05), (-2.50, -0.64, 1.88), (-2.5, -0.65, 1.916)),
        (115, (-2.745, -0.146, 1.997), (-2.50, -0.64, 1.828), (-2.499, -0.65, 1.822)),
        (127, (-2.726, -0.143, 1.744), (-2.50, -0.64, 1.551), (-2.49, -0.626, 1.551)),
        (135, (-2.706, -0.134, 1.56), (-2.50, -0.64, 1.41), (-2.5, -0.66, 1.416)),
    )
    s.camera = c
    s.frame_start, s.frame_end = 106, 135
    s.frame_set(106)
    if save_only("grip"):
        return
    if stage.args.proof:
        s.render.resolution_percentage = 52
        for f in stage.args.proof:
            s.frame_set(f)
            s.render.filepath = str(OUT / f"grip-{f}.png")
            bpy.ops.render.render(write_still=True)
    else:
        (OUT / "grip").mkdir(exist_ok=True)
        s.render.filepath = str(OUT / "grip" / "####")
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "grip.blend"), compress=True)
        bpy.ops.render.render(animation=True)
