"""Minimum installed cost for the labelled vector under every single-input loss."""

from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ._conceal import study
from ._units import pack, population, read, sample, units
from .shortmark import histories


def run(times=None, inputs=None):
    points = population()
    rows = list(points)
    supports = []
    for i, j in combinations(range(len(points)), 2):
        v, u = rows[i], rows[j]
        mask = [k for k in range(8) if u[k] != v[k]]
        assert len(mask) >= 2
        if len(mask) == 2:
            supports.append([i, j, mask])
    assert sorted(k for i, j, M in supports for k in M) == list(range(8))
    with TemporaryDirectory() as td:
        exe = Path(td) / "price"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                "-o",
                str(exe),
                str(Path(__file__).with_name("_omit.cpp")),
            ]
        )
        raw = check_output([exe], input=sample(), text=True)
    records = {"bill": [], "half": [], "restrictions": []}
    for line in raw.splitlines():
        name, *values = line.split()
        records[name].append(list(map(int, values)))
    m, *stats = records["bill"][-1]
    assert len(stats) == 12
    w = stats[-8:]
    assert sum(w) == m
    for j in range(-1, 8):
        v = list(w)
        if j >= 0:
            v[j] = 0
        assert len({read(q, v) for q in points}) == 371
    Z = pack()
    X = np.array([[Z[v] for v in z] for z in points], np.int64)
    L, R = histories(points)
    return {
        **records,
        "pairs": supports,
        "hidden": study(w, X, L, R),
        "basis": list(units().items()),
    }
