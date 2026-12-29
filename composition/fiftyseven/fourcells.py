"""Lift one-mark projections along all their three-pair restrictions."""

from itertools import combinations

from ..fortyseven.common import get
from ._oneaxis import conditions, narrow, restrictions, setup, system
from ._singlecell import dot, group

REQUIRES = ("freecells",)


def dual(M):
    return tuple(
        next(
            t for t in range(16) if all(dot(M[k], t) == dot(k, v) for k in (1, 2, 4, 8))
        )
        for v in range(16)
    )


def orbit(data):
    L = set()
    for M in group():
        N = dual(M)
        assert set(N[1:3]) == {1, 2} and len(set(N)) == 16
        for row in data:
            for Y, F, P in row["next"]:
                t = tuple(sorted(N[h] for h in Y))
                for i in range(16):
                    A = tuple(
                        sorted(tuple(sorted(M[w] ^ i for w in k)) for k in row["pairs"])
                    )
                    L.add((A, t))
    return L


def extend(A, Y, L):
    for B in combinations(sorted(set(range(16)) - set(sum(A, ()))), 2):
        X = tuple(sorted(A + (B,)))
        if all((t, Y) in L for t in combinations(X, 3)):
            yield X


def audit(x, y):
    G, W = conditions(x)
    cv, T = restrictions(system(G, W, y))
    if cv is not None and not cv and not T:
        return None
    F, V = narrow(x, y, G, W, setup(x), cv, T)
    return (sorted(map(str, F)), sorted(V)) if F or V else None


def run(times, inputs):
    S = get("freecells", inputs)
    allowed = orbit(S)
    prev = {
        (tuple(map(tuple, row["pairs"])), tuple(Y))
        for row in S
        for Y, _, _ in row["next"]
    }
    result = []
    while prev:
        test = {(X, Y) for A, Y in prev for X in extend(A, Y, allowed)}
        valid = {}
        for X, Y in sorted(test):
            v = audit(X, Y)
            if v:
                valid[X, Y] = v
        result.append(
            {
                "compatible": len(test),
                "surviving": [[A, Y, *v] for (A, Y), v in valid.items()],
            }
        )
        prev = set(valid)
    return {"restrictions": len(allowed), "extensions": result}
