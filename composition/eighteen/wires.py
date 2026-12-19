"""Nonrectangular ideals for separate decoding with unequal partitions."""

from itertools import product, combinations_with_replacement
from ..seventeen import wires as w

BACKGROUNDS = [
    (36, 36, 35, 35, 33, 7, 8, 8, 9, 13, 15),
    (36, 36, 36, 35, 29, 7, 7, 10, 11, 13, 14),
    (36, 36, 35, 34, 33, 6, 12, 12, 15, 16, 17, 17, 22),
]


def partition(h):
    core = w.points(h)
    rest = sorted(set(product(range(1, 7), repeat=2)) - set(core))
    k = len(core) - 1
    return [core] + [rest[j : j + k] for j in range(0, len(rest), k)]


def count(p, b):
    size = sum(p)
    rank = sum(p[: b + 1])
    return [size, rank, size - 2 * rank, w.pilot.ceil_ratio(size, rank)]


def check(background, a, d):
    b = len(background) + 2
    tail = [1]
    for c, r, extra in background:
        if extra:
            raise ValueError("fixed coordinates")
        tail = w.multiply(tail, [1, r - 1, c - r])
    g = [1, 16, 1]
    base = w.multiply(tail, w.multiply(g, g))
    one = [0] + w.multiply(tail, g)
    both = [0, 0] + tail
    # Four boxes and the ideal omitting only the double-coloop cell.
    results = [
        count(
            [x + y * s + z * t for x, y, z in zip(base, one + [0], both + [0, 0], strict=True)], b
        )
        for s, t in [(0, 0), (a, 0), (d, 0), (a + d, a * d), (a + d, 0)]
    ]
    return results


def run(times, inputs):
    seeds = {}
    for (m, r), h in w.profiles().items():
        if m in (1,):
            continue
        code = w.profile(partition(h))
        seeds.setdefault(code, h)
    experiments = []
    for sizes in BACKGROUNDS:
        background = [(m, min(m, 26) if m != 29 else 24, 0) for m in sizes]
        sample = []
        for a, d in combinations_with_replacement(range(1, 10), 2):
            costs = check(background, a, d)
            if costs[-1][-1] > max(t[-1] for t in costs[:-1]):
                sample.append((a, d))
        if not sample:
            raise ArithmeticError("no separation")
        a, d = next((x for x in sample if x[0] != x[1]), sample[0])
        params = [*background, (18, 17, a), (18, 17, d)]
        shapes = [seeds[t] for t in params]
        ps = [partition(h) for h in shapes]
        n = len(ps)
        if list(map(w.profile, ps)) != params or w.price(ps, n) != 3:
            raise ArithmeticError("flow")
        types = [(*t, 1) for t in params]
        solution = w.mixed(types, n)
        if solution["box"] != 2 or solution["price"] != 3:
            raise ArithmeticError("box")
        experiments.append(
            dict(
                n=n,
                profiles=params,
                shapes=shapes,
                winning=sample,
                counts=check(background, a, d),
                solution=solution,
            )
        )
    return experiments
