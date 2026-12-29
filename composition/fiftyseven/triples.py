"""Surviving opposite triples with a mark, a pair and no special height."""

from itertools import combinations

from ._oneaxis import orbits
from ._triplecell import triple
from .fourcells import extend, orbit


def census():
    C = []
    for A, r in orbits(3).items():
        cases = [[Y, *v] for Y in combinations(range(3, 16), 3) if (v := triple(A, Y))]
        C.append({"pairs": A, "orbit": r, "next": cases})
    return C


def detail(C):
    allowed = orbit(C)
    initial = {
        (tuple(map(tuple, row["pairs"])), tuple(Y))
        for row in C
        for Y, _, _ in row["next"]
    }
    result = []
    prev = initial
    while prev:
        test = {(X, Y) for A, Y in prev for X in extend(A, Y, allowed)}
        valid = {}
        for X, Y in sorted(test):
            v = triple(X, Y)
            if v:
                valid[X, Y] = v
        result.append(
            {
                "compatible": len(test),
                "surviving": [[A, Y, *v] for (A, Y), v in valid.items()],
            }
        )
        prev = set(valid)
    return {"start": C, "lifts": len(allowed), "extensions": result}


def run(times, inputs):
    return detail(census())
