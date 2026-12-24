"""Stage the linked ship for the animatic, with one control per assembly step."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ship_library import COILS, link_ship


def stage(shot, hot=False):
    groups = link_ship(shot.s)
    root = shot.add(bpy.data.objects.new("Ship", None))
    parts = {}
    shades = dict(
        shield=0.16,
        frame=0.30,
        brake=0.42,
        habitat=0.72,
        tanks_a=0.55,
        tanks_b=0.44,
        systems=0.30,
        radiators=0.12,
        drive=0.22,
    )
    finishes = {name: shot.mat(grey) for name, grey in shades.items()}
    if hot:
        finishes["radiators"] = shot.mat((1, 0.079, 0.009), glow=1.18)
    for name in shades:
        parts[name] = shot.add(bpy.data.objects.new("ship_" + name, None))
        parts[name].parent = root

    stations = []
    for key, group in groups.items():
        for obj in group.objects:
            if key == "01":
                name = "shield" if obj.name == "Forward geometric screen" else "frame"
            elif key == "04":
                name = "tanks_b" if obj.name.endswith("B") else "tanks_a"
            else:
                name = {
                    "02": "brake",
                    "03": "habitat",
                    COILS: "habitat",
                    "05": "systems",
                    "06": "radiators",
                    "07": "drive",
                }[key]
            stations.extend((obj.matrix_world @ Vector(p)).x for p in obj.bound_box)
            obj.parent = parts[name]
            if key != COILS:
                for slot in obj.material_slots:
                    slot.link = "OBJECT"
                    slot.material = finishes[name]
    return (
        root,
        parts,
        {"length_m": max(stations) - min(stations), "aft": max(stations)},
    )
