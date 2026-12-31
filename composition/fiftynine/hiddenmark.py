"""Mixed-law costs when the erasure itself is unannounced."""

import json

import numpy as np

from ._conceal import study
from ._units import pack, population
from .shortmark import histories

REQUIRES = ("shortmark", "punctures")


def run(times=None, inputs=None):
    points = population()
    P = pack()
    X = np.array([[P[v] for v in z] for z in points], np.int64)
    L, R = histories(points)
    earlier = json.loads((inputs / "shortmark.json").read_text())
    first = json.loads((inputs / "punctures.json").read_text())
    plans = [w for a in earlier for w in a["all"]] + [
        a["weights"] for a in first["boards"]
    ]
    return [study(w, X, L, R) for w in plans]
