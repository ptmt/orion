"""Frame-matched coverage before and after the new photography."""

from cut11 import CACHE, CUT, MASTER, OUT, old
import sys

sys.path.insert(0, str(old.ROOT / "film/coverage"))
from compare import compare

compare(
    [
        ("dose", "pulseD4", "RADIATION ALERT", 125),
        ("lower", "shaft", "DECK 2", 71),
        ("rungs", "landing", "MED BAY ACCESS", 227),
        ("backup", "localB", "RESCUE", 67),
        ("refuge", "berths", "INTENSIVE CARE", 263),
    ],
    OUT / "Orion-emergency-compare.mp4",
    cache=CACHE,
    previous=old.MASTER,
    current=MASTER,
    cuts=(old.CUT, CUT),
    version=11,
)
