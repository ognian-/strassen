"""One to six physical reversals in four-by-four decisions on published labels."""

from functools import cache
from itertools import combinations

from ..fiftyseven.rightsets import read
from ..sixty.seatcode import MASKS, Board, masks
from ._write import emit


def lower(x, guard):
    C = (1, 1, 6, 6, 5, 5)
    P = []
    for g in combinations(range(16), 4):
        M = [
            [
                min(sum(sorted(x[i][c][j] for i in g)[: 4 - a]) for j in range(3))
                for a in range(5)
            ]
            for c in range(6)
        ]
        if guard and 0 in g and 7 in g:
            M[0][0] = sum(x[i][0][1] for i in g)
        costs = [17] * 7
        for t in {v for u in M for v in u if v <= 16}:
            r = sum(
                m * next(k for k, c in enumerate(row) if c <= t)
                for m, row in zip(C, M, strict=True)
            )
            if r < 7:
                costs[r] = min(costs[r], t)
        if min(costs) < 17:
            P.append(
                (
                    sum(1 << j for j in g),
                    [(r, t) for r, t in enumerate(costs) if t < 17],
                )
            )
    B = [[p for p in P if p[0] >> j & 1] for j in range(16)]

    @cache
    def price(v, n):
        if not v:
            return 0, []
        best = (17, [])
        for M, A in B[(v & -v).bit_length() - 1]:
            if v & M != M:
                continue
            for r, t in A:
                if r <= n and t < best[0]:
                    c, W = price(v ^ M, n - r)
                    if c + t < best[0]:
                        best = (c + t, [(M, r, t), *W])
        return best

    return [price(65535, n) for n in range(7)]


def run():
    x = read("issued_private", 61)["lost_by_seat"]
    b = Board()
    assert b.options[160] == 129 and b.tables[0][160] == 2
    assert [b.index.count(c) for c in range(6)] == [1, 1, 6, 6, 5, 5]
    assert b.index.count(-1) == 124

    def replay(groups, changed):
        x = b.first.copy()
        for t, i in changed:
            assert b.options[t] >> i & 1 and x[t] != i
            x[t] = i
        U = [b.allowed([t for t in MASKS if x[t] == i]) for i in range(16)]
        assert all(u and all(u) for u in U)
        events = []
        choices = []
        for group in groups:
            S = list(masks(group))
            assert len(S) == 4
            Q = []
            for c in range(6):
                _price, h = min(
                    (sum(1 for i in S if not U[i][c] & s), s) for s in (1, 2, 4)
                )
                Q.append(h)
                for j, k in enumerate(b.index):
                    if k == c:
                        for i in S:
                            if not U[i][c] & h:
                                events.append([j, i, h, U[i][c] & -U[i][c]])
            choices.append(Q)
        assert sorted(i for g in groups for i in masks(g)) == list(range(16))
        return {
            "groups": groups,
            "first": choices,
            "changes": changed,
            "events": events,
            "allowed": U,
        }

    old = replay([1155, 4140, 35344, 24896], [])
    new = replay(
        [1155, 4140, 35344, 24896],
        [(t, 9) for t in range(264, 272)] + [(t, 15) for t in range(776, 784)],
    )
    assert len(old["events"]) == 6 and len(new["events"]) == 1
    return {
        "relaxed": lower(x, False),
        "protected": lower(x, True),
        "old": old,
        "new": new,
    }


if __name__ == "__main__":
    emit(run)
