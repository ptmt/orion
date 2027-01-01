"""D1 and D6 at 24 fps. Cut to the exterior ignition after Mara looks up."""

BEFORE = [("desks22", 60), ("taps22", 36), ("yan22", 42), ("optics22", 42), ("mara22", 36)]
AFTER = [("lens22", 60), ("home22", 60)]
BREAK = sum(n for _, n in BEFORE)
FRAMES = BREAK + sum(n for _, n in AFTER)
CONTACT = (71, 82)
STARTS = {}
first = 1
for name, length in BEFORE + AFTER:
    STARTS[name] = first
    first += length
