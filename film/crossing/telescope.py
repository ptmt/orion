"""Carry the rightward crossing through the telescope's optical path."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/motion"))
from pass_optics import scope, sky

if __name__ == "__main__":
    sky.out = ROOT / "renders/voyage16/reels"
    sky.out.mkdir(exist_ok=True, parents=True)
    sky.movie("scope16", scope(rightward=True))
