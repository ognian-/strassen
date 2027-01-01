"""Entire mixed replay without a centre weight cut."""

from ..sixtyone.calibrations import old
from ..sixtyone.calibrationsorbit import (
    bases,
    columns,
    east,
    mask,
    move,
    projections,
    signatures,
)
from ._write import emit


def compression(X):
    for j in range(5):
        for s in (1, -1):
            yield tuple((*v, v[j] * s % 3) for v in X)


def paths(E, h):
    D = columns(E)

    def extend(A, R, i):
        if i == h:
            yield A
            return
        for S in (R, R + (E[i],)):
            for B in compression([move(c, S) for c in D]):
                if (
                    A[4:] == B[:i]
                    and A[i + 1 : 4] == B[i + 1 :]
                    and A[i] != B[i]
                    and any((x + y) % 3 for x, y in zip(A[i], B[i], strict=True))
                ):
                    yield from extend(A + (B[i],), S, i + 1)

    for A in compression(D):
        yield from extend(A, (), 0)


def run():
    oldbank = old(61, "calibrationsorbit")
    X = [a for E in bases() for a in paths(E, 3)]
    sz = signatures(X)
    assert sum(all(0 in v for v in a) for a in X) == oldbank["moving"][0]
    W = []
    for q, _ in oldbank["moving"][1]:
        z = mask(projections(east(q), oldbank["lists"]))
        hits = [i for i, s in enumerate(sz) if s & z == z]
        W.append([q, len(hits), X[hits[0]] if hits else None])
    return [len(X), W]


if __name__ == "__main__":
    emit(run)
