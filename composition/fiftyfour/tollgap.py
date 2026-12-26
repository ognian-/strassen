"""A vanishing toll difference with unbounded minimum decision memory."""

from itertools import product

from ..fortyseven.common import get
from ._billmachine import award, direct, project, row_count, setup
from ._licenses import OFFERS, classes, panel


def check_counter(N):
    # x private A, y private B, c common. Fees 2 and 1, tolls 0 and 1/N.
    def key(x, y, c):
        u = max(-1, N * (2 - x) - c)
        none = x + c <= 2 and y + c <= 1
        return u, min(2, y), none

    def verdict(x, y, c):
        a, b = N * (x + c - 2), (N - 1) * (y + c) - N
        return award([0, a, b, a + (N - 1) * y - N], False)

    table = {}
    for x, y, c in product(range(5), range(4), range(2 * N + 3)):
        u, v, w = key(x, y, c)
        row = verdict(x, y, c), key(x + 1, y, c), key(x, y + 1, c), key(x, y, c + 1)
        assert table.setdefault((u, v, w), row) == row
    assert len(table) == 6 * N + 11
    extra = {(u, y) for u, y, e in table if e and (u, y, False) in table}
    assert extra == {(0, 0), (0, 1), (N, 0), (N, 1), (N - 1, 0)}
    return len(table)


def run(times, inputs):
    result = get("billstates", inputs)
    out = []
    for i in range(2):
        R = panel(i)
        Z = classes(R, OFFERS[i]["parallel"])
        number = row_count(Z, setup(Z, R.kind)[2])
        b, c, l, m, n = [
            number(k)
            for k in (
                (0, 0, 2, 0),
                (0, 1, 0, 1),
                (0, 1, 2, 1),
                (0, 1, 0, 3),
                (0, 1, 2, 3),
            )
        ]
        slope = 2 * m + 4 * n
        intercept = 1 + 2 * b + c + 4 * l + 3 * n
        rows = []
        for N in [*range(3, 25), 32, 48, 64, 96, 128]:
            price = (N, 2 * N, N, 0, 1)
            count = check_counter(N)
            a, trace, _z, _hub = project(Z, R.kind, price)
            assert trace[-1] == count and a[0] == slope * N + intercept
            rows.append([N, count, *a])
        equal = project(Z, R.kind, (1, 2, 1, 0, 0))[0]
        direct_checks = []
        for name, edge in OFFERS[i].items():
            if name == "escape":
                continue
            U = classes(R, edge)
            charges = [
                (1, 0, 0, 0, 0),
                (1, 1, 1, 0, 0),
                (1, 2, 2, 0, 0),
                (4, 5, 7, 0, 0),
                (4, 3, 7, 0, 0),
                (5, 8, 4, 0, 1),
                (3, 3, 0, 1, 5),
                (2, 0, 3, 4, 0),
                (5, 4, 4, 2, 3),
            ]
            if name == "parallel":
                charges.extend([(k, 2 * k, k, 0, 1) for k in (3, 4, 5, 10, 20)])
            for tariff, ties in product(charges, (False, True)):
                size, _, _, _ = project(U, R.kind, tariff, ties)
                traces = direct(U, R.kind, tariff, ties)
                assert [v[-1] for v in traces] == size
                direct_checks.append([name, tariff, ties, traces])
        assert n == result[i]["checks"][0][1][-1]
        out.append(
            {
                "rows": [b, c, l, m, n],
                "curve": [slope, intercept],
                "equal": equal,
                "counts": rows,
                "full": direct_checks,
            }
        )
    return out
