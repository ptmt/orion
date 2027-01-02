"""Frame counts for the three freight sets. Frame numbers are local to each set."""

SETS = {
    "pack": [
        ("tie", 44, "Launch restraint"),
        ("stack", 62, "Four sectors on a pallet"),
    ],
    "orbit": [
        ("ascent", 72, "Upper stage"),
        ("shell", 68, "Fairing separation"),
        ("coast", 64, "Payload release"),
        ("unfold", 60, "Freighter in orbit"),
    ],
    "yard": [
        ("arrival", 74, "Approach to the yard"),
        ("berth", 54, "Capture collar"),
        ("reach", 60, "Grapple engagement"),
        ("free", 40, "Restraint release"),
        ("extract", 62, "Pallet clearance"),
        ("traverse", 66, "Transfer across the bow"),
        ("locate", 54, "A07 over the gap"),
        ("joint", 54, "Seating against the carrier"),
        ("lock", 48, "Captive fastener"),
        ("clearance", 50, "Tool withdrawal"),
        ("middle", 56, "Outer rows in progress"),
        ("rim", 62, "Last perimeter panel"),
        ("built", 80, "Bow complete"),
    ],
}


def spans(unit):
    start = 1
    for name, count, label in SETS[unit]:
        yield name, start, start + count - 1, label
        start += count
