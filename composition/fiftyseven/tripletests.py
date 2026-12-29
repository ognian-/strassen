"""Special heights at the marked nine-dimensional side."""

from itertools import combinations

from ._central import candidates
from ._magnitudes import scalar_test
from .rings import search

POOL = tuple(combinations(range(3, 16), 3))


def batch(data, nz):
    return [Y for Y in POOL if scalar_test(Y, *data, nz)]


def run(times, inputs):
    logs = []
    for kind, A, s, t in candidates():
        if len(A) < 3:
            continue

        def admissible(s, t, d, nz, kind=kind):
            return kind == "unit" or all(nz(x) for x in (s - 1, s + 1, t - 1, t + 1))

        v, w = search(A, (s, t, 1), batch, accept=admissible)
        logs.append(
            {"kind": kind, "A": A, "s": str(s), "t": str(t), "generic": v, "points": w}
        )
    return logs
