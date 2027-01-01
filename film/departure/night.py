"""Dark-adapted camera, linked thermal fins and practical inspection lights."""

import bpy
from math import cos, sin, tau, radians, sqrt
from mathutils import Vector
from radiator_light import rgb
import sys
from pathlib import Path


def state(day):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "stern"))
    import telemetry

    m, h = telemetry.mission, telemetry.hot_return
    budget = m.model.load(h.OUT / "magnetic-budget.json")["wrap"]
    loop = h.hardware(m.model.load(h.OUT / "hot-return-fit.json"))
    ship = m.evaluate(brake_loop_t=loop["mass_t"], habitat_field=budget["cost"])
    rows = [
        r
        for r in m.flight(ship, "none", "brake", fault_fraction=0)["trace"]
        if r["phase"] == "departure"
    ]
    t = min(day / 365.25, rows[-1]["year"])
    a, b = next((x, y) for x, y in zip(rows, rows[1:]) if x["year"] <= t <= y["year"])
    q = (t - a["year"]) / (b["year"] - a["year"])
    temp = a["hot_K"] + (b["hot_K"] - a["hot_K"]) * q
    from math import tanh, cosh

    eta = 0.980665 * t * 365.25 * 86400 / 299792458
    au = (cosh(eta) - 1) * 299792458**2 / 0.980665 / 149597870700
    return temp, au, tanh(eta)


def setup(k):
    s, cam, carrier = k.s, k.cam, k.carrier
    day = {"alone": 72, "burn": 1878, "stern": 1944, "depart": 1944}[k.take]
    peak, au, beta = state(day)
    print("Exposure reference", day, peak, au, beta, flush=True)
    s["peak_K"] = peak
    s["distance_flown_AU"] = au
    # Unit scene-linear white corresponds to 85 cd/m². Earth-orbit reference
    # 126 klx normal to the Sun. Keep a weak direct contribution on day 72.
    if day == 72:
        k.sun.data.energy = 126000 / 85 / au**2
        k.sun.data.angle = radians(0.533) / au
        k.sun.rotation_euler = Vector((1, 0, 0)).to_track_quat("Z", "Y").to_euler()
        k.sun.data.color = (1, 0.94, 0.87)
    else:
        bpy.data.objects.remove(k.sun, do_unlink=True)
    s.view_settings.exposure = {"alone": 0, "burn": 1.65, "stern": 2.75, "depart": 2.3}[
        k.take
    ]
    # The coasting observer retains its sky as Orion recedes. Aberrate the
    # directions only. The star field is an exposure reference, not a catalog.
    for v in k.sky.data.vertices:
        x, y, z = v.co
        r = v.co.length
        v.co = Vector(
            (x - beta * r, y * sqrt(1 - beta**2), z * sqrt(1 - beta**2))
        ) * (9 / (1 - beta * x / r))
    k.sky.data.materials[0] = k.mat(
        "Point sources", (0.67, 0.78, 1), glow=2.1 / (2**s.view_settings.exposure)
    )
    for bank in "AB":
        m = bpy.data.materials["Thermal faces " + bank].copy()
        t = m.node_tree
        t.animation_data_clear()
        for stop in t.nodes["Color Ramp"].color_ramp.elements:
            stop.color = (*rgb(peak * (1 - stop.position * 50 / 1300)), 1)
        p = t.nodes["Principled BSDF"]
        t.links.new(
            t.nodes["Bump"].inputs["Height"].links[0].from_socket,
            p.inputs["Emission Strength"],
        )
        for ob in s.objects:
            if (
                ob.name.startswith("Radiator fin ")
                and ob.data.materials[1].name == "Thermal faces " + bank
            ):
                ob.material_slots[1].material = m
    assert (
        sum(
            ob.name.startswith("Radiator fin ")
            and ob.material_slots[1].material.name.startswith("Thermal faces")
            for ob in s.objects
        )
        == 8
    )
    for o in s.objects:
        if o.name.startswith("Aft fiducial"):
            o.data.materials[0] = k.mat("Marker", (1, 0.29, 0.05), glow=0.8)
    if k.take == "alone":
        k.look((-15, -141, 24), (59, 0, 0), 37, -0.108)
    elif k.take == "burn":
        k.look((89, -57, 8), (63, 0, 0), 36, -0.148)
    elif k.take == "stern":
        k.look((150, -19, 7), (100, 0, 0), 37, 0.08)
    else:
        k.look((178, -76, 16), (18, 2, -5), 32)
        for f in (1, k.length):
            carrier.location.x = -110 * (f - 1) / 24
            carrier.keyframe_insert("location", frame=f)
        k.linear(carrier)
    if k.take != "depart":
        # The blue outlet is a visual convention. Only its immediate lip glows.
        glow = k.mat("Powered annulus", (0.15, 0.55, 1), glow=1.1)
        for i in range(72):

            def lip(j):
                return (114.7, 2.52 * cos(tau * j / 72), 2.52 * sin(tau * j / 72))

            k.bar("Outlet", lip(i), lip(i + 1), 0.067, glow, carrier)
            if i % 12 == 0:
                data = bpy.data.lights.new("Lip spill", "POINT")
                data.color = (0.19, 0.47, 1)
                data.energy = 1.25
                data.shadow_soft_size = 0.12
                k.obj("Lip spill", data, (115.05, *lip(i)[1:]), carrier)

    # A split clamp around the cartridge housing in the 400 mm gap.
    # No member passes through the cartridge volume or either tank.
    def collar(i):
        return Vector((61.1, 4.841 * cos(tau * i / 192), 4.841 * sin(tau * i / 192)))

    for i in range(192):
        k.bar("Service collar", collar(i), collar(i + 1), 0.0595, k.steel, carrier)
    # Radial mounts terminate at the centreline of the collar.
    for i in (0, 2, 4, 6, 8, 10):
        theta = radians(i * 30)
        radial = Vector((0, cos(theta), sin(theta)))
        base = Vector((61.1, 0, 0))
        centre = base + radial * 8.35
        k.bar("Lamp support", base + radial * 4.841, centre, 0.048, k.steel, carrier)
        for sign in (-1, 1):
            name = f'Tank {i:02} {"A" if sign<0 else "B"}'
            axis = (
                Vector((sign * 4, 0, 0))
                - radial * 0.67
                + Vector((0, -sin(theta), cos(theta))) * 0.32
            ).normalized()
            a = centre + axis * 0.22
            k.bar("Lamp shroud", centre, a, 0.142, k.dark, carrier)
            glass = k.mat(name + " | diffuser", (0.48, 0.72, 1))
            face = k.bar("Lamp face", a, a + axis * 0.026, 0.109, glass, carrier)
            face.visible_diffuse = face.visible_glossy = False
            light = bpy.data.lights.new(name, "SPOT")
            light.color = (0.48, 0.72, 1)
            light.spot_size = radians(65)
            light.spot_blend = 0.77
            light.shadow_soft_size = 0.06
            ob = k.obj(name, light, a + axis * 0.12, carrier)
            ob.rotation_euler = axis.to_track_quat("-Z", "Y").to_euler()

    # Each pair of frame numbers delimits a local circuit transition.
    starts = {
        "alone": (19, 38, 53, 70, 89),
        "burn": (1, 1, 1, 18, 42),
        "stern": (1, 1, 1, 24, 43),
        "depart": (1, 1, 1, 1, 1),
    }
    for ob in [o for o in s.objects if o.type == "LIGHT" and o.data.type == "SPOT"]:
        if ob.name.startswith("Bow"):
            bank = 0
        elif ob.name.startswith("Tank"):
            bank = 3 if ob.name.endswith("A") else 4
        else:
            bank = 1 if "18.21" in ob.name else 2
        power = (4400, 3600, 2800, 1550, 1550)[bank] / 2 ** (
            s.view_settings.exposure * 0.74
        )
        strength = (
            bpy.data.materials[ob.name + " | diffuser"]
            .node_tree.nodes["Principled BSDF"]
            .inputs["Emission Strength"]
        )
        start = starts[k.take][bank]
        keys = [(1, 1)] if start == 1 else [(start - 1, 0), (start + 3, 1)]
        for f, z in keys:
            ob.data.energy = power * z
            ob.data.keyframe_insert("energy", frame=f)
            strength.default_value = 2.7 * z
            strength.keyframe_insert("default_value", frame=f)
        if start > 1:
            k.linear(ob.data)
            k.linear(bpy.data.materials[ob.name + " | diffuser"].node_tree)
