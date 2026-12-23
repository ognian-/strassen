"""Compressed decisions, relative phases and based loop transport."""

from .common import get
from itertools import product, permutations, combinations
from math import gcd, lcm
from collections import Counter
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
    residues = [[m, quote([x % m for x in universe])] for m in range(1, 51)]
    hist = Counter()
    for high, _, i, j, _ in panel["pairs"]:
        assert high == max(min(costs[i][x], costs[j][x]) for x in universe)
        hist[(high, gcd(i, j) == 1)] += 1
    orbits = [
        orbit(t)
        for t in [(5, 4), (5, 10), (3, 5), (4, 9), (4, 6, 9), (4, 6, 8), (3, 5, 4)]
    ]
    even = [
        p
        for p in permutations(range(4))
        if sum(x > y for x, y in combinations(p, 2)) % 2 == 0
    ]
    odd = (1, 0, 2, 3)
    checks = []
    for r in (1, 2, 3, 4):
        checks.append(
            sum(
                any(all(p[i] == odd[i] for i in t) for p in even)
                for t in combinations(range(4), r)
            )
        )

    def loop(i, j):
        return commutator((1 + i,), (6,)) + commutator((7 + j,), (11,))

    paths = []
    for k in range(20):
        target = loop(k % 5, k % 4)
        delta = reduce_word(inverse(loop(0, 0)) + target)
        assert not reduce_word(delta + inverse(delta))
        left = reduce_word(inverse(loop(0, 0)[:4]) + target[:4])
        direct = reduce_word(left + inverse(loop(0, 0)[4:]) + target[4:])
        changed = []
        for d in range(1, 5):
            u, v = magnus(delta, d), magnus(direct, d)
            changed.append(
                [len(u) - 1, sum(u.get(t, 0) != v.get(t, 0) for t in set(u) | set(v))]
            )
        assert all(not n for _, n in changed[:3])
        assert bool(changed[3][1]) == bool(k % 5)
        paths.append([k, min(k, 20 - k), len(delta), changed])
    return dict(
        control=quote([0] * len(universe)),
        pairs=sorted(hist.items()),
        best=min(binary),
        count=sum(t[0] == 5 for t in binary),
        residues=residues,
        orbits=orbits,
        noncyclic=checks,
        paths=paths,
    )
