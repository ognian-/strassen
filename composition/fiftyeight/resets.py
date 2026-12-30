"""One exposed braid change in low-peak tours, with all reset dates."""

from collections import Counter
from itertools import combinations

from ..fiftyfive.oddmotion import mask, rows
from ..fiftyseven import _traces as tr
from ..fiftyseven.coexist import PAIR
from ..fiftyseven.jointpeak import best
from ..fiftysix.rebase import invariants
from ..fortyseven.common import past


def flips(w):
    parents = []
    for a in tr.prerequisites(8, w):
        parents.append(a)
        for j in range(len(parents) - 1):
            if a >> j & 1:
                parents[-1] |= parents[j]
    result = {}
    for i, j, k in combinations(range(len(w)), 3):
        if w[i] != w[k] or abs(w[i] - w[j]) != 1:
            continue
        selected = (1 << i) | (1 << j) | (1 << k)
        pred = parents[k] & ~selected
        if any(parents[u] & selected for u in range(k) if pred >> u & 1):
            continue
        left = tuple(v for u, v in enumerate(w) if pred >> u & 1)
        right = tuple(v for u, v in enumerate(w) if not (selected | pred) >> u & 1)
        assert tr.least(8, left + (w[i], w[j], w[k]) + right) == tr.least(8, w)
        other = tr.least(8, left + (w[j], w[i], w[j]) + right)
        result[other] = (i, j, k)
    return result


def measure(w, new, R):
    from sympy import Matrix

    x = Counter(tr.measurements(8, w, R))
    y = Counter(tr.measurements(8, new, R))
    shared = [R[i] for i in (x & y).elements()]
    assert len(shared) == 41
    [v] = (x - y).elements()
    [z] = (y - x).elements()
    ker = Matrix(shared).nullspace()
    if not ker:
        return [v, z, 30, invariants(shared)[-1]]
    assert len(ker) == 1
    f = ker[0]
    f = f / (Matrix(1, 30, R[v]) * f)[0]
    assert all(t.is_Integer for t in f)
    value = int((Matrix(1, 30, R[z]) * f)[0])
    return [v, z, 29, value, list(map(int, f))]


def census(w, R):
    masks = tr.measurements(8, w, R)
    rank, z, idx = invariants([R[m] for m in masks])
    if rank < 30:
        return [rank, z]
    ways = []
    possible = Counter()
    for cut, p in tr.ideals(8, w):
        if cut is None:
            hist = sorted(p.items())
        elif cut:
            if p == tuple(range(16)):
                continue
            t = cut.bit_count()
            r, b, d = invariants([R[tr.move_mask(m, p)] for m in masks])
            possible[min(t, 42 - t), r] += 1
            if r == 30:
                peak, h, proof = best(8, w, cut)
                ways.append([cut, t, peak, h, b, d, proof])
    return [rank, z, idx, hist, [[*a, c] for a, c in sorted(possible.items())], ways]


def run(times, inputs):
    S, X, _, _ = rows(8)
    R = {mask(t): tuple(map(int, v)) for t, v in zip(S, X, strict=True)}
    trials = []
    for peak, name in [(12, "earlycaps"), (13, "closing"), (14, None)]:
        w = (
            tuple(PAIR)
            if name is None
            else next(
                tuple(x["witness"]["word"])
                for x in past(57, name)["runs"]
                if x["m"] == 8 and x["cap"] == peak and x.get("witness")
            )
        )
        assert len(w) == 42
        alternatives = [
            [triple, census(word, R), measure(w, word, R)]
            for word, triple in sorted(flips(w).items())
        ]
        trials.append(
            {"peak": peak, "source": w, "census": census(w, R), "changed": alternatives}
        )
    return trials
