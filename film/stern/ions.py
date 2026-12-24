"""Sample grazing protons with the mission study's finite-wire Boris integrator."""

import math
import random
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import magnetic_shield


def trace(exe, beta, count=480, step=0.12):
    rng = random.Random(217)
    wires = list(magnetic_shield.wires(magnetic_shield.LAYOUTS["wrap"]))
    rigidity = 0.938272 * beta / math.sqrt(1 - beta**2)
    rays = []
    for _ in range(count):
        # Enter the 32 m study sphere outside the shadow of the 19.5 m shield.
        r = math.sqrt(rng.uniform(9.76**2, 11.6**2))
        a = rng.uniform(0, math.tau)
        x = 29.5 - math.sqrt(32**2 - r**2)
        rays.append(
            (x, r * math.cos(a), r * math.sin(a), 1, 0, 0, 0.299792458 / rigidity)
        )
    rows = [(len(wires), step), *wires, *rays]
    data = "".join(" ".join(map(str, row)) + "\n" for row in rows)
    result = subprocess.check_output([exe, "--paths"], input=data, text=True)
    points = []
    for line in result.splitlines():
        if line in ("E", "W", "H", "U"):
            yield line, np.array(points)
            points.clear()
        else:
            points.append(tuple(map(float, line.split())))


def stream(exe, beta):
    """Choose unobstructed exterior flybys. Keep the 3D paths independent of camera."""
    rng = random.Random(608)
    tracks = []
    for code, path in trace(exe, beta, count=840):
        if code != "E" or np.linalg.norm(path[:, 2:], axis=1).min() < 8.75:
            continue
        # Continue ballistically outside the study sphere only when moving outward.
        tangent = path[-1] - path[-2]
        if path[-1, 2:] @ tangent[2:] <= 0:
            continue
        tail = path[-1] + np.arange(0.12, 72, 0.12)[:, None] * tangent / tangent[0]
        path = np.concatenate((path, tail))
        # Sample at constant path intervals for subpixel rasterization.
        s = np.arange(0, path[-1, 0], 0.045)
        xyz = np.stack([np.interp(s, path[:, 0], v) for v in path.T[1:]], axis=1)
        fade = np.minimum(np.clip(s / 10, 0, 1), np.clip((s[-1] - s) / 45, 0, 1))
        # Curvature is proportional to the transverse field at fixed rigidity.
        # Emphasise the bend, letting the outbound lines fall away into darkness.
        direction = np.diff(path[:, 1:], axis=0) / np.diff(path[:, :1], axis=0)
        bend = (
            np.linalg.norm(np.diff(direction, axis=0), axis=1) / np.diff(path[:, 0])[1:]
        )
        curvature = np.interp(s, path[1:-1, 0], bend)
        gain = 0.13 + 1.65 * curvature / (0.03 + curvature)
        tracks.append((xyz, s, fade * gain * rng.uniform(0.18, 1) ** 2, rng.random()))
    return tracks


def visible(tracks, eye, beta, seconds):
    # The simulation clock advances by 45 metres of proton travel per film second.
    # Account for light travel time to the eye relative to light from the bow.
    points, weights = [], []
    for xyz, s, intensity, phase in tracks:
        head = (seconds * 45 + phase * 300) % 300
        delay = (
            head - s - beta * (np.linalg.norm(xyz - eye, axis=1) - np.linalg.norm(eye))
        )
        mask = (delay >= 0) & (delay < 28)
        if mask.any():
            d = delay[mask]
            points.append(xyz[mask])
            weights.append(intensity[mask] * (np.exp(-d / 5) + 2.8 * np.exp(-d / 0.65)))
    return np.concatenate(points), np.concatenate(weights)
