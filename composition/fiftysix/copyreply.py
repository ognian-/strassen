"""A uniform feedback bound by precommitting the larger branch's distance split."""

from fractions import Fraction as Q
from itertools import combinations
from math import factorial

from ..fiftyfour.common import past


def inspections(m, s):
    assert 0 <= 2 * s <= m
    return s * m - s * (s - 1) // 2


def costs(n, pools):
    m = n - 1
    h = (n - 1).bit_length() + 1
    leaf = (factorial(n) - 1).bit_length() + 1
    traffic = pools * n * m // 2
    table = m * leaf + (m - 1) * h + m
    excess = max(m, inspections(m, m // 2))
    min_groups = table // (n * m // 2 - excess) + (
        0 if not table % (n * m // 2 - excess) else 1
    )
    return {
        "n": n,
        "pools": pools,
        "worst": excess,
        "installation": table,
        "return": traffic,
        "enough": min_groups,
        "common": str(Q(table, traffic - pools * excess)),
        "fixed": str(Q(traffic - table, pools * excess)),
    }


def questions(n, cycle):
    E = list(combinations(range(n), 2))
    total = 0
    incompatible = 0
    example = None
    for i in range(n):

        def distance(u, v, cycle=cycle):
            return min(v - u, n - v + u) if cycle else v - u

        A = {distance(*e) for e in E if i in e}
        B = {distance(*e) for e in E if i not in e}

        def choices(S):
            # One designated class is always on the first side.
            return [
                {min(S), *U}
                for k in range(len(S) - 1)
                for U in combinations(sorted(S - {min(S)}), k)
            ]

        X = choices(A)
        Y = choices(B)
        for x in X:
            for y in Y:
                total += 1
                common = A & B
                clash = (x ^ y) & common
                if clash and clash != common:
                    incompatible += 1
                    if example is None:
                        example = [i, sorted(x), sorted(y)]
    assert bool(incompatible) == (n >= (6 if cycle else 4))
    return [total, incompatible, example]


def run(times, inputs):
    live = past(54, "packing")["work"]
    groups = {}
    controls = []
    for r in live:
        n, t, k, w, z = r["size"]
        assert (
            k == (456 + n - 1) // n
            and w == n * (n - 1) * k // 2
            and z == (factorial(n) - 1).bit_length()
        )
        if n == 2:
            continue
        groups[n] = costs(n, k)
        if n == 3:
            delta = r["common"][0] - r["pair"][1]
            assert delta < Q(2 * k - 1, 2 * k) * w
            controls.append([t, delta])
    assert len(live) == 20
    counts = []
    for n in (3, 4, 5, 6, 7, 9):
        counts.append([n, questions(n, False), questions(n, True)])
    assert all(Q(r["common"]) < 1 < Q(r["fixed"]) for r in groups.values())
    return {"proof": list(groups.values()), "three": controls, "cuts": counts}
