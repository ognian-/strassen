"""Secant tests for the four remaining terms after the singleton quotient."""

from collections import Counter
from itertools import combinations, product
from math import gcd


def line(v):
    d = gcd(*v)
    if not d:
        return ()
    if next(x for x in v if x) < 0:
        d = -d
    return tuple(x // d for x in v)


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b, strict=True))


def intersect(p, q, r, s):
    u, v, w = sub(q, p), sub(s, r), sub(r, p)
    for i, j in combinations(range(len(p)), 2):
        d = u[i] * v[j] - u[j] * v[i]
        if d:
            h = w[i] * v[j] - w[j] * v[i]
            z = tuple(x * d + y * h for x, y in zip(p, u))
            if line(tuple(x - d * y for x, y in zip(z, r))) in ((), line(v)):
                return line((d, *z))
            break


def centres(counts):
    pts = list(counts)
    p = pts[0]
    seen = set()
    for q in pts[1:]:
        r = next(t for t in pts if t != p and line(sub(q, p)) != line(sub(t, p)))
        for s in pts:
            if s == r:
                continue
            u = intersect(p, q, r, s)
            if not u or u in seen:
                continue
            seen.add(u)
            groups = {}
            for t, n in counts.items():
                a = line(tuple(u[0] * x - y for x, y in zip(t, u[1:])))
                if not a:
                    break
                groups.setdefault(a, []).append(n)
            else:
                if all(
                    sum(g) % 2 == 0 and 2 * max(g) <= sum(g) for g in groups.values()
                ):
                    yield u, sorted(map(sum, groups.values()))


def run(times, inputs):
    # Under a linear change of address the only variable dependence is
    # the position outside a dependent triple.
    shapes = [(1, 2, 4, 8), (1, 2, 4, 7)] + [
        (1, 2, 3)[:i] + (4,) + (1, 2, 3)[i:] for i in range(4)
    ]
    values = [(a, b) for a in range(-3, 4) for b in range(1, 4) if a and gcd(a, b) == 1]
    result = []
    for A in shapes:
        obs = [tuple((-1) ** ((j & y).bit_count()) for j in A) for y in range(16)]
        cases = []
        for (a, b), (c, d) in product(values, repeat=2):
            cases.append(
                (
                    (a, b, c, d),
                    [(b * x + a * y, d * z + c * w) for x, y, z, w in obs],
                    False,
                )
            )
        for rel in product((-2, -1, 1, 2), repeat=4):
            if rel[-1] < 0 or gcd(*rel) > 1:
                continue
            cases.append(
                (
                    rel,
                    [
                        tuple(rel[-1] * t[i] - rel[i] * t[-1] for i in range(3))
                        for t in obs
                    ],
                    True,
                )
            )
        rows = []
        for params, obs2, circuit in cases:

            def rank2(z):
                return (
                    all(z)
                    if not circuit
                    else sum(bool(x) for x in z) >= 2 and line(z) != line(params[:3])
                )

            C = Counter(obs2)
            pre = list(centres(C))
            good = [(u, g) for u, g in pre if rank2(u[1:])]
            exceptional = Counter(n for t, n in C.items() if rank2(t))
            rows.append(
                [
                    int(circuit),
                    params,
                    len(C),
                    len(pre),
                    good,
                    sorted(exceptional.items()),
                ]
            )
        result.append([A, rows])
    return result
