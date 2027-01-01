"""Both cameras at native playback speed, aligned at the start of each passage."""

from cut13 import ROOT, CACHE, OUT, MASTER, old, CUT
import sys

sys.path.insert(0, str(ROOT / "film/coverage"))
from compare import compare

compare(
    [
        ("clamp", "tandem", "06B  /  THE APPROACH", 144),
        ("apron", "rise13", "FROM THE SURFACE", 156),
        ("track", "scope13", "OPTICAL TRACK", 168),
        ("orbit", "flight13", "OVER THE HIGHLANDS", 202),
        ("landing", "landing", "LAST RUNG", 64),
        ("reach12", "reach13", "D4  /  THE CALL", 146),
        ("railB1", "rail13", "B1  /  THE PUMP", 39),
        ("armB1", "arm13", "B1  /  THE LINE", 57),
    ],
    OUT / "Orion-camera-compare.mp4",
    cache=CACHE,
    previous=old.MASTER,
    current=MASTER,
    cuts=(old.CUT, CUT),
    version=13,
)
