"""Exact joint tariffs on both 4+4 calendars, including protected stopping."""

from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from ..fiftyfive.stopaddress import games
from ..fiftyfour.common import past
from ._datescope import build, compile_solver, instance, rejection, test_truth


def small(exe, A, V):
    cuts = test_truth(exe, V, A, [(3, [0]), (3, [2]), (2, [1]), (2, [3])], True)
    cuts += rejection(exe, V, A, [(0, 7, [3, 4, 3, 4, 0], [0] * 5)], True)
    cases = [
        (9, [5] * 4, [2] * 4, [-1, 2]),
        (8, [3, 4, 3, 4], [2] * 4, [4]),
        (7, [0, 2, 3, 3], [0, 2, 1, 1], [-1, 5]),
    ]
    return {
        "cuts": cuts,
        "cases": build(exe, V, A, cases),
        "reliable": [11, 9, 7],
        "noisy": [11, 11, 9, 9, 8, 7],
    }


def named(exe, A, V):
    assert all(v.bit_count() == 1 for v, x in instance(V, A)[0])
    cuts = test_truth(
        exe, V, A, [(5, [i]) for i in range(9)] + [(6, [i]) for i in (4, 6, 7)]
    )
    fronts = []
    for S in combinations((0, 1, 2, 3, 5, 8), 5):
        d = [4 if j in S else 2 for j in range(9)]
        fronts.append((0, 11, d, d))
    reject = rejection(exe, V, A, fronts)
    cases = [
        (14, [7] * 9, [4] * 9, [2]),
        (13, [4] + [6] * 8, [4] * 9, [-1, 3]),
        (12, [5, 5, 5, 2, 3, 5, 3, 4, 4], [2, 4, 4, 2, 3, 4, 3, 4, 4], [-1]),
        (12, [5, 6, 6, 6, 5, 6, 5, 5, 6], [0, 2, 2, 1, 2, 2, 1, 3, 3], [4]),
        (11, [0, 5, 4, 5, 3, 5, 3, 4, 5], [0, 1, 2, 1, 3, 2, 3, 2, 2], [-1, 5]),
    ]
    return {
        "cuts": cuts,
        "fronts": reject,
        "cases": build(exe, V, A, cases),
        "reliable": [16, 13, 12, 11],
        "noisy": [16, 16, 14, 13, 12, 11],
    }


def run(times, inputs):
    S = past(55, "stopaddress")
    first = perf_counter()
    with TemporaryDirectory() as d:
        path = Path(d) / "q"
        compile_solver(path)
        times["compile"] = perf_counter() - first
        controls = list(games())[2:]
        out = []
        for i, func in enumerate((small, named)):
            start = perf_counter()
            shape, A, V, _T = controls[i]
            prior = S[i + 2]
            r = func(path, A, V)
            r["shape"] = shape
            r["old"] = [t[1] for t in prior["combined"]]
            assert r["reliable"][0] == r["noisy"][0] == r["old"][0]
            r["decisions"] = A
            out.append(r)
            times[func.__name__] = perf_counter() - start
        return out
