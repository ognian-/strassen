"""Two-price insurance and a separating interior test on the joint optimum."""

from ..fortytwo.fox import direction, covers, old, F, combinations
from .common import past
from functools import cache


def reader():
    panel = past(41, "fox")
    _, _, _, _, x, y = panel["vertex"]
    H, cuts, banks = covers()
    pool = [tuple(t) for t, z in panel["positive"]]

    def sweep(x, y, choices):
        _, w = direction(x, y)

        def read(B):
            return tuple(sorted(abs(old.f.x.x.dot(row, w)) for row in B)[-5:])

        added = [read(old.extra([t])) for t in H]
        sheets = [
            (
                read(old.f.bank() + old.extra(sorted(S))),
                [() if t in S else z for z, t in zip(added, H)],
            )
            for S in banks
        ]

        @cache
        def worst(t):
            best = None
            a, b, c, d = t
            for i, (base, Q) in enumerate(sheets):
                z = sorted(base + Q[a] + Q[b] + Q[c] + Q[d])
                if best is None or z[-5] * best[1] < best[0] * z[-1]:
                    best = z[-5], z[-1], i
            return F(*best[:2]), best[2], t

        # A worst survivor set may always be reduced to four, preserving
        # a maximum reading and only decreasing its fifth largest reading.
        results = [min(map(worst, combinations(row, 4))) for row in choices]
        return [[str(r), i, t] for r, i, t in results], worst.cache_info().currsize

    return pool, (F(x), F(y)), sweep


def run(times, inputs):
    pool, (a, b), sweep = reader()
    control = []
    for u, v in [(0, 0), (a, b)]:
        rows, n = sweep(F(u), F(v), pool)
        control.append([str(u), str(v), n, rows])
    joint = [min(F(t[0]) for t in pair) for pair in zip(*(z[-1] for z in control))]
    mx = max(joint)
    best = [row for row, cost in zip(pool, joint) if cost == mx]
    tests = []
    left = best[:]
    for u, v in [
        (F(1, 2), F(1, 2)),
        (F(1, 2), F(1, 100)),
        (a / 2, b / 2),
        (F(1, 1000), F(1, 1000)),
        (F(99, 100), F(1, 100)),
    ] + [(F(i, 8), F(j, 8)) for i in range(1, 8) for j in range(1, 8) if i != j]:
        if not left:
            break
        rows, n = sweep(u, v, left)
        tests.append([str(u), str(v), n, list(zip(left, rows))])
        left = [row for row, t in zip(left, rows) if F(t[0]) >= mx]
    return dict(
        control=[[u, v, n, str(max(F(t[0]) for t in z))] for u, v, n, z in control],
        price=str(mx),
        best=best,
        tests=[
            [u, v, n, len(z), str(min(F(t[0]) for _, t in z))] for u, v, n, z in tests
        ],
        left=left,
    )
