"""Check native trajectories across independently compiled Basilisk installations."""
from pathlib import Path

import numpy as np


def run(host, case):
    data = dict(np.load(Path("runs") / host / f"{case}.npz"))
    assert np.array_equal(data["time"], np.arange(3601) * 10**9)
    assert all(np.isfinite(x).all() for x in data.values())
    return data


for case in ("stock", "fixed-3", "fixed-2", "fixed-1", "fixed0", "fixed1", "fixed4", "fixed-base"):
    a, b = (run(host, case) for host in ("ubuntu-24.04", "ubuntu-24.04-arm"))
    for field in ("position", "velocity", "attitude", "rate", "wheel"):
        assert np.array_equal(a[field][0], b[field][0])
    print(case, "illumination at 2776 s", a["illumination"][2776], b["illumination"][2776])
    for field in ("sun", "error"):
        x, y = (np.any(d[field] != 0, axis=1) for d in (a, b))
        differences = np.flatnonzero(x != y).tolist()
        print(field, differences)
        if case == "stock":
            assert differences == [2777]
        else:
            assert not differences and x[2777] and y[2777]
    peak = np.linalg.norm(a["torque"] - b["torque"], axis=1).max()
    print("peak wheel command difference", peak)
    if case == "stock":
        assert peak > 1e-3
        initial = a["velocity"][0]
    else:
        assert peak < 1e-8
    if case == "fixed-2":
        assert np.array_equal(initial, a["velocity"][0])
