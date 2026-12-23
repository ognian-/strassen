"""Minimum row bank after two losses, separating each failed puncture."""

from itertools import combinations
from math import gcd

from ..fortyfive.variations import run as source
from .common import old
from .directions import minimum


def audit(ids, cost, systems):
    z = old("banks")
    assert ids == z["ids"]
    proof = z["proof"][:]
    n = len(ids)

    # Require each direction to hit at least three purchased rows.
    def select(masks):
        return (
            [i for i in range(n) if solution >> i & 1]
            if (solution := minimum(n, sorted(masks), 3))
            else []
        )

    def normal(A):
        B = {}
        for v in A:
            while any(v):
                j = next(i for i, t in enumerate(v) if t)
                if j not in B:
                    B[j] = v
                    break
                v = [a * B[j][j] - v[j] * b for a, b in zip(v, B[j])]
                if any(v):
                    d = gcd(*v)
                    v = [a // d for a in v]
        if len(B) == 8:
            return
        z = [0] * 8
        z[next(i for i in range(8) if i not in B)] = 1
        for i, v in sorted(B.items(), reverse=True):
            c = -sum(a * b for a, b in zip(z, v))
            z = [a * v[i] for a in z]
            z[i] = c
            d = gcd(*z)
            z = [a // d for a in z]
        return z

    rows = []
    masks = {x[2] for x in proof}
    for _ in range(500):
        L = select(masks)
        prev = len(masks)
        for j, T in enumerate(systems):
            for q in combinations(L, len(L) - 2):
                v = normal([T[ids[i]] for i in q])
                if v:
                    m = sum(
                        1 << i
                        for i, k in enumerate(ids)
                        if sum(a * b for a, b in zip(T[k], v))
                    )
                    assert m not in {r[2] for r in proof[:prev]}
                    if m not in masks:
                        proof.append([j, v, m])
                        masks.add(m)
        rows.append([len(L), L, len(masks)])
        if len(masks) == prev:
            return {"widths": rows, "extra": proof[len(z["proof"]) :], "chosen": L}
    raise AssertionError(rows[-1])


def run(times, inputs):
    return source(times, inputs, level=-1, systems_audit=audit)
