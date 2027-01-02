"""Blender sets and first exposed source frames. Shots within a set are consecutive."""

SETS = {
    "release": (21, 1, "release21"),
    "ignite": (21, 49, "drive23"),
    "alone": (21, 1, "alone21"),
    "burn": (21, 1, "burn21"),
    "stern": (21, 1, "stern21"),
    "depart": (21, 1, "depart21"),
    "tank": (17, 1, "bay17 id17 seat17"),
    "transfer": (2, 1, "pair"),
    "valve": (4, 1, "valve"),
    "limb": (10, 1, "limb"),
    "flight": (17, 1, "limb17 hull17 course17"),
    "boom": (17, 1, "bow17 lift17 glass17 shut17 park17"),
    "inspection": (19, 1, "miss19"),
    "approach": (10, 1, "inbound reverse guide secure"),
    "orbit": (28, 1, "ascent shell coast unfold"),
    "yard": (
        28,
        1,
        "arrival berth reach free extract traverse locate joint lock clearance middle rim built",
    ),
}

SCOUTS = ("escort", "unlock", "launch", "extend", "wing", "sweep", "slew")
SETS.update({f"scout_{shot}": (None, 1, shot) for shot in SCOUTS})


def source_path(name):
    from exposure import ROOT, WORK

    version = SETS[name][0]
    directory = WORK / "sets" if version is None else ROOT / f"renders/voyage{version}"
    return directory / f"{name}.blend"


LUNAR = ("outpost18", "pane18", "prime20")

# Every picture edit must classify additions before reusing a previous reel.
RETAINED = set("""
hall pickup register flush torque datum upright report wave tie stack
desks22 taps22 yan22 optics22 mara22 gravity23 lens22 home23 watch yanview ilyaview
speck second stone solve hazard pulse plume crust recoil update clear near earth orbits wind
optics climb gym ward mess lake memory ladder glasses pulseD4 power shelter react shaft brace
run pause dizzy ilya spoon stumble mara landing grip17 door reach17 send17 fall17 wrist17 sent17
localB lift haul cot berths rail17 meter weeks12 arm17 wake awake povB1 return console
""".split())

# Cut 29 has its own edit. These are interiors, instrument displays and
# recorded messages. Keep the two Cut 28 exterior manifests independent.
CREW_INSERTS = {
    "hello", "transferMap", "tube", "passage", "hatch", "seal",
    "school", "link", "nav", "flight", "replay", "crossed",
    "sister", "sun", "open",
}

# Cut 30. New interior cameras and the half-second blackout at the wrist impact.
REPLY_INTERIORS = {"still", "signal", "find", "wait", "place", "offer", "listen", "reply"}
REPLY_INSERTS = REPLY_INTERIORS | {"black"}
