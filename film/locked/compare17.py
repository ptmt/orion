"""Synchronized comparison. All action starts land on the same frame."""

from cut17 import CACHE, CUT, MASTER, OUT, ROOT, prev
import sys

sys.path.insert(0, str(ROOT / "film/coverage"))
from compare import compare

compare(
    [
        ("raise15", "bow17", "BOW   /   OPTICS", 168),
        ("stow15", "shut17", "RETURN", 96),
        ("tandem", "bay17", "TANK 06B", 144),
        ("flight16", "limb17", "LUNAR PASS", 202),
        ("grip13", "grip17", "HANDRAIL", 25),
        ("reach13", "reach17", "CALL STATION", 146),
        ("rail13", "rail17", "BERTH B1", 39),
        ("arm13", "arm17", "DELIVERY LINE", 57),
    ],
    OUT / "Orion-camera-compare.mp4",
    cache=CACHE,
    previous=prev.MASTER,
    current=MASTER,
    cuts=(prev.CUT, CUT),
    version=17,
)
