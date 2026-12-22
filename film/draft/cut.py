"""Film continuity. Flight parameters stay in the engineering model."""

from pathlib import Path
import json
from math import atanh, sqrt, tanh

MISSION = json.loads((Path(__file__).resolve().parents[2] / "ship_model.json").read_text())[
    "mission"
]
TARGET = "Альфа Центавра A"
C, G, YEAR = 299_792_458, 9.80665, 365.25 * 86400
ACCEL = MISSION["acceleration_g"] * G
BETA = MISSION["cruise_c"]
BURN_YEARS = C / ACCEL * atanh(BETA) / YEAR
BURN_LY = C / ACCEL * (1 / sqrt(1 - BETA**2) - 1) / YEAR
COAST_YEARS = (MISSION["distance_ly"] - 2 * BURN_LY) / BETA * sqrt(1 - BETA**2)
# Days elapsed on the ship. Allow three weeks of care before the first awakening.
WAKE_DAY = round(BURN_YEARS * 365.25) - 45
WAKE_SPEED = tanh(ACCEL * WAKE_DAY * 86400 / C)
SHOTS = "1a 1b 1c 1d 1e 2a 2b 2c 2d 2e 3a 3b 3c 3d 3e 4a 4b 4c 4d 4e 4f 4g".split()
