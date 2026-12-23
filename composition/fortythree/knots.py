"""Compressed decisions, relative phases and based loop transport."""

from ..fortytwo.common import get
from itertools import product, permutations, combinations
from math import gcd, lcm
from ..route_words import commutator, inverse, magnus, reduce_word


def orbit(periods):
    # The directed successor inside each coloured cycle fixes all
    # images once the image of its marked port is given.
    time = lcm(*periods)
    shifts = {tuple(k % n for n in periods): k for k in range(time)}
    glued = set()
    arcs = []
    for i, j in combinations(range(len(periods)), 2):
        a, b = periods[i], periods[j]
        arcs.extend(
            (i, x, j, y) for x in range(a) for y in range(b) if (x - y) % gcd(a, b) == 0
        )
    for ports in product(*(range(n) for n in periods)):
        if all(
            (ports[i] - ports[j]) % gcd(periods[i], periods[j]) == 0
            for i, j in combinations(range(len(periods)), 2)
        ):
            glued.add(ports)
            # Verify actual arrows of the transported graph.
            assert all(
                ((x + ports[i]) % periods[i] - (y + ports[j]) % periods[j])
                % gcd(periods[i], periods[j])
                == 0
                for i, x, j, y in arcs
            )
    assert glued == shifts.keys()
    isolated = []
    for j in range(len(periods)):
        goal = tuple(int(i == j) for i in range(len(periods)))
        k = shifts.get(goal)
        isolated.append(None if k is None else [k, min(k, time - k)])
    from math import prod

    return [periods, prod(periods), time, len(arcs), len(glued), isolated]


def run(times, inputs):
    panel = get("knots")
    costs = {
        int(m): {int(x): c for x, c in v.items()} for m, v in panel["costs"].items()
    }
    universe = sorted(next(iter(costs.values())))

    def quote(cells):
        groups = {}
        for x, t in zip(universe, cells):
            groups.setdefault(t, []).append(x)
        plan = []
        for x in groups.values():
            plan.append(
                [x, *min((max(row[u] for u in x), m) for m, row in costs.items())]
            )
        return [max(r[1] for r in plan), len(groups), plan]

    binary = [
        quote([(m >> j) & 1 for j in range(len(universe))])
        for m in range(1, 1 << (len(universe) - 1))
    ]
    tests = []
    for j in range(1, max(universe).bit_length() + 1):
        for g in combinations(range(max(universe).bit_length()), j):
            mask = sum(1 << i for i in g)
            q = quote([(mask & x).bit_count() % 2 for x in universe])
            if q[0] == min(binary)[0]:
                tests.append([2 * j - 1, g, q])
        if tests:
            break
    splits = [[k, quote([int(x > k) for x in universe])] for k in universe[:-1]]
    periods = (4, 6, 9)

    def loops(k):
        return [
            commutator((1 + sum(periods[:j]) + k % n,), (30 + j,))
            for j, n in enumerate(periods)
        ]

    paths = []
    for k in range(lcm(*periods)):
        L, R = loops(0), loops(k)
        delta = reduce_word(inverse(sum(L, ())) + sum(R, ()))
        naive = reduce_word(sum((inverse(x) + y for x, y in zip(L, R)), ()))
        assert reduce_word(sum(L, ()) + delta) == reduce_word(sum(R, ()))
        diff = []
        for d in [3, 4]:
            u, v = magnus(delta, d), magnus(naive, d)
            diff.append(sum(u.get(t, 0) != v.get(t, 0) for t in set(u) | set(v)))
        paths.append([k, [k % n for n in periods], delta, diff])
    # In the alternating action, an odd prescription on n-2 named
    # positions extends by interchanging two unused images. Fixing
    # n-1 positions instead determines the forbidden permutation.
    checks = []
    for n in range(4, 8):
        even = [
            p
            for p in permutations(range(n))
            if sum(x > y for x, y in combinations(p, 2)) % 2 == 0
        ]
        odd = (1, 0, *range(2, n))
        checks.append(
            [
                n,
                [
                    sum(
                        any(all(p[i] == odd[i] for i in g) for p in even)
                        for g in combinations(range(n), r)
                    )
                    for r in range(1, n + 1)
                ],
            ]
        )
    return dict(
        noncyclic=checks,
        binary=min(binary),
        tests=tests,
        splits=splits,
        paths=paths,
        orbit=orbit(periods),
    )
