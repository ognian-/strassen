"""Two pinned inputs, positions with and without a paid swap, and coefficient records."""

from collections import Counter, defaultdict
from itertools import combinations
from math import gcd, lcm

from . import _rightsets_chain as chain


def board(n):
    def order(x):
        return n // gcd(x, n)

    def pins(x, y):
        return (order(x), order(y), order(x + y), order(x - y))

    units = [u for u in range(n) if gcd(u, n) == 1]
    pool = defaultdict(set)
    for x in range(n):
        for y in range(n):
            key = pins(x, y)
            pool[key].add(min((u * x % n, u * y % n) for u in units))
    count = Counter()
    for (a, b, _, _), rows in pool.items():
        count[a, b] += len(rows)
    for (a, b), c in count.items():
        m = gcd(a, b)
        assert c == sum(gcd(i, m) == 1 for i in range(1, m + 1))

    def test(x, y, u, v, level):
        start = (x, y, u, v)
        path = {start: ""}
        states = [start]
        for s in states:
            a, b, c, d = s
            if pins(a, b) != pins(c, d):
                return path[s]
            moves = [((a + x) % n, b, (c + u) % n, d), (a, (b + y) % n, c, (d + v) % n)]
            if level >= 1:
                moves.extend([(0, b, 0, d), (a, 0, c, 0)])
            if level >= 2:
                moves.append((b, a, d, c))
            for move, z in enumerate(moves):
                if z not in path:
                    path[z] = path[s] + "xyabS"[move]
                    states.append(z)
        raise AssertionError("distinct orbits")

    tally = Counter()
    examples = {}
    for rows in pool.values():
        for (x, y), (u, v) in combinations(sorted(rows), 2):
            paths = [test(x, y, u, v, j) for j in range(3)]
            cost = tuple(map(len, paths))
            tally[cost] += 1
            examples[cost] = [x, y, u, v, paths]

    # A *single* legal movement schedule must split every surviving pair.
    tied = [
        (x, y, u, v)
        for B in pool.values()
        for (x, y), (u, v) in combinations(sorted(B), 2)
    ]

    def walk(alpha):
        P = [(1, 0, 0, 1, tied, "")]
        history = Counter()
        for a, b, c, d, groups, path in P:
            if not groups:
                return [path, sorted(history.items())]
            history[len(path)] += 1
            for r in alpha:
                i, j, k, l = {
                    "x": (a + 1, b, c, d),
                    "y": (a, b, c, d + 1),
                    "a": (0, 0, c, d),
                    "b": (a, b, 0, 0),
                    "S": (c, d, a, b),
                }[r]
                remains = [
                    (x, y, u, v)
                    for x, y, u, v in groups
                    if pins(i * x + j * y, k * x + l * y)
                    == pins(i * u + j * v, k * u + l * v)
                ]
                P.append((i, j, k, l, remains, path + r))

    schedules = [walk(alpha) for alpha in ("xy", "xyab", "xyabS")]

    values = [
        sum(z * f(i, j) for (i, j), z in count.items())
        for f in (
            lambda i, j: 1,
            lambda i, j: i,
            lambda i, j: i * j,
            lambda i, j: lcm(i, j) ** 2,
        )
    ]
    return [
        n,
        len(count),
        len(pool),
        values,
        [[k, m, examples[k]] for k, m in sorted(tally.items())],
        schedules,
    ]


def run(times, inputs):
    z = [board(n) for n in (35, 36, 60, 70)]
    assert z[2][2:3] == [300] and z[2][3][0] == 350
    return {"pins": z, "translations": chain.run()}
