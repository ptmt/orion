"""Refit the existing baked poses to the 200 mm step at the D4 door."""

import numpy as np


def coords(key):
    v = np.empty(len(key.data) * 3, "f")
    key.data.foreach_get("co", v)
    return v.reshape(-1, 3)


def ramp(v):
    u = np.clip(v, 0, 1)
    return u * u * (3 - 2 * u)


def settle(actor):
    keys = actor.data.shape_keys.key_blocks
    initial = coords(keys[0])
    x, y, z = coords(keys[-1]).T
    # Stable vertex weights in pose space. Distinguish the fingers, cuff and
    # forearm from the face that ends up directly above them.
    arm = ramp((y - 1.72) / 0.18) * ramp((x + 2.17) / 0.09) * ramp((0.88 - initial[:, 2]) / 0.22)
    left = ramp((-2.34 - x) / 0.19) * ramp((y - 1.54) / 0.30)
    for k in keys:
        v = coords(k)
        x, y, z = v.T
        # The lower limbs follow the raised floor, blending through hips.
        # Avoid displacing either shoulder or the hand operating the switch.
        body = (
            (1 - arm) * ramp((y - 0.86) / 0.275) * ramp((1.79 - y) / 0.20) * ramp((0.70 - z) / 0.41)
        )
        dz = max(0, 0.201 - float(z[(body > 0.9) & (y > 1.14)].min(initial=1)))
        z += body * dz
        # The right wrist reaches the floor by the time the torso rolls
        # forward. The arm absorbs the remaining motion while the cuff slides.
        f = int(k.name) if k.name != "Bind" else 0
        lowest = float(z[arm > 0.99].min())
        z += arm * (0.201 - lowest) * ramp((f - 48) / 10)
        # The arm that let go of CALL settles onto the same deck a little later.
        loose = float(z[left > 0.99].min())
        z += left * (0.201 - loose) * ramp((f - 77) / 20)
        # Keep the seam of the knee and the cuff above both planes.
        np.maximum(z, 0.002 + 0.199 * ramp((y - 1.06) / 0.077), out=z)
        k.data.foreach_set("co", v.ravel())
