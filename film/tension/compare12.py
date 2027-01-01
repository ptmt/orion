"""Synchronise on the hand, call, calendar and first blink. Both rows play at 24 fps."""

from cut12 import prev, MASTER, CUT, OUT, CACHE
import sys

sys.path.insert(0, str(prev.ROOT / "film/coverage"))
from compare import compare

compare(
    [
        ("landing", "landing", "LAST RUNG", 64),
        ("bracing", "reach12", "D4  /  THE CALL", 135),
        ("localB", "localB", "RESCUE", 76),
        ("berths", "berths", "B1  /  INTENSIVE CARE", 138),
        ("logD4", "weeks12", "MISSION DAYS", 116),
        ("wake", "wake", "FIRST LIGHT", 156),
    ],
    OUT / "Orion-emergency-compare.mp4",
    cache=CACHE,
    previous=prev.MASTER,
    current=MASTER,
    cuts=(prev.CUT, CUT),
    version=12,
)
