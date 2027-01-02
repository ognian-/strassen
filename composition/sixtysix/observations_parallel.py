"""Pay distinct physical incidence owners in the double slice."""

from collections import Counter
from itertools import combinations as choose

from ..sixtyone.observations_glue import PARENTS, letters
from ._write import emit


def run():
    T = sorted(
        {"".join(w) for p in PARENTS for w in choose(p, 3) if len(letters(w)) == 3}
    )
    R = [t for t in T if all(len(x) == 2 for x in letters(t))]
    M = [t for t in T if sum(len(x) == 2 for x in letters(t)) == 1]
    Q = sorted({x for t in M for x in letters(t) if len(x) == 2})

    def walk(W, C):
        if len(W) == len(Q):
            if any(n != 2 for n in C.values()) or len(C) != 9:
                return
            V = R + W
            J = [set(letters(t)) for t in V]
            bad = [
                I
                for I in choose(range(12), 3)
                if all(J[i] & J[j] for i, j in choose(I, 2))
            ]
            if bad:
                return V, bad
            return
        for t in M:
            if Q[len(W)] not in letters(t):
                continue
            A = C + Counter(x for x in letters(t) if len(x) == 3)
            if max(A.values()) < 3:
                d = walk(W + [t], A)
                if d:
                    return d

    V, B = walk([], Counter())
    assert len(V) == len(set(V)) == 12
    assert Counter(x for t in V for x in letters(t)) == Counter(
        {x: 2 for t in T for x in letters(t)}
    )
    return [[t, letters(t), next(p for p in PARENTS if set(t) <= set(p))] for t in V], B


if __name__ == "__main__":
    emit(run)
