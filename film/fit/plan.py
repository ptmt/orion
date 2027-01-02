"""One-based camera ranges shared by Blender and the film edit."""

SHOTS = {
    "table": [
        ("hall", 84, "Ground fit check"),
        ("pickup", 44, "Sector A07"),
        ("register", 54, "Exposed seat"),
        ("flush", 46, "Closing the joint"),
    ],
    "driver": [("torque", 84, "The last turn")],
    "survey": [
        ("datum", 44, "Optical tracker"),
        ("upright", 76, "Vertical survey"),
        ("report", 72, "Release for transport"),
    ],
}


def spans(unit):
    first = 1
    for name, count, label in SHOTS[unit]:
        yield name, first, first + count - 1, label
        first += count
