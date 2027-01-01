"""Full multiplier law at two simultaneous sparse requests."""

from fractions import Fraction as Q

from ..fortyseven.common import past
from ._write import emit


def contact(x, y):
    return sum(a * b * (-1) ** ((i & j).bit_count()) for i, a in x for j, b in y)


def data():
    source = past(60, "batchdistance")["partial"][0]
    return [[[(i, Q(a)), (j, Q(b))] for i, j, a, b in source[k]] for k in ("P", "Q")]


def run():
    old, opposite = data()
    raw = [
        [1, [(5, 1), (10, -1), (15, 1)], [(3, 1), (10, 3), (14, 1)]],
        [2, [(5, 5), (13, 1)], [(1, -6), (9, 4), (10, -4)]],
        [3, [(4, -6), (8, 9), (12, -12)], [(1, 1), (3, -2)]],
        [6, [(3, -3), (5, 9)], [(1, 2), (3, -4)]],
    ]
    sparse = [[[0, 1], [1, 0]], [[1, 1], [0, 1]]]
    # The two coordinate answers are multiplied on the left by
    # these unimodular matrices after checking identity returns.
    for row in sparse:
        (a, b), (c, d) = row
        assert abs(a * d - b * c) == 1
    ledger = []
    for s, X, Y in raw:
        assert all(i != j for i, x in X for line in old for j, t in line)
        assert all(i != j for i, x in Y for line in opposite for j, t in line)
        assert [contact(X, line) for line in opposite] == [s] * 3
        assert [contact(line, Y) for line in old] == [s] * 3
        assert contact(X, Y) == s * s
        # Every incident scalar is preserved, including the old marked endpoints.
        for line in old:
            P = [(i, int(x * s)) for i, x in line]
            Q0 = [(i, int(x * s)) for i, x in opposite[0]]
            for M in [P, X]:
                for N in [Q0, Y]:
                    assert contact(M, N) == s * s
            # Reconstruct the full sparse Kronecker target entry by entry.
            a, b = sparse
            for i in range(2):
                for j, u in enumerate([P, X]):
                    for k in range(2):
                        for l, v in enumerate([Q0, Y]):
                            assert (
                                contact(
                                    [(t, w * a[i][j]) for t, w in u],
                                    [(t, w * b[k][l]) for t, w in v],
                                )
                                == a[i][j] * b[k][l] * s * s
                            )
        ledger.append([s, len(X), len(Y), max(abs(v) for t, v in X + Y)])
    return {"slots": raw, "targets": sparse, "ledger": ledger}


if __name__ == "__main__":
    emit(run)
