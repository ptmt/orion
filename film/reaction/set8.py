"""Common settings for new shots, leaving the cut 7 takes intact."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inserts"))
import stage

OUT = stage.ROOT / "renders/voyage8"
OUT.mkdir(exist_ok=True, parents=True)
