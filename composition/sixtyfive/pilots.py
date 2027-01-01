"""Variable calibration costs and cheaper four-coordinate panels."""

from itertools import combinations, permutations

from ..sixtyfour.guards import triple
from ..sixtyfour.pilot import check, trial
from ._write import emit


def protected(p, rows):
    M = [[u, *x] for u, x in zip(p, rows, strict=True)]
    minors = [
        abs(sum(x * y for x, y in zip(triple(a, b, c), d, strict=True)))
        for a, b, c, d in combinations(M, 4)
    ]
    assert min(minors)
    costs = [a + b + 2 * c + 3 * d for a, b, c, d in M]
    return {
        "matrix": M,
        "minor": min(minors),
        "count": len(minors),
        "total": sum(costs),
        "peak": max(costs),
    }


def run():
    A = trial(9, 5, 6)

    def cost(p):
        c = (A[:, p] @ [1, 2, 3, 4]).tolist()
        return sum(c), max(c), p

    t, m, p = min(map(cost, permutations(range(4))))
    assert check(A) == 0
    return {
        "four": {
            "total": t,
            "peak": m,
            "order": p,
            "panel": A.tolist(),
            "alignments": 666,
        },
        "sparse": protected(
            (1, 0, 1, 0, 1, 0, 1),
            [
                (0, 1, 1),
                (0, 1, 1),
                (0, 2, 0),
                (1, 1, 0),
                (1, 0, 0),
                (2, 0, 1),
                (1, 0, 1),
            ],
        ),
        "positive": protected(
            (1, 2, 1, 2, 1, 2, 1),
            [
                (0, 1, 1),
                (0, 1, 1),
                (0, 2, 0),
                (1, 0, 0),
                (1, 0, 1),
                (1, 1, 0),
                (2, 0, 1),
            ],
        ),
    }


if __name__ == "__main__":
    emit(run)
