"""Angular sectors with two finite tags and a nontrivial involution.

In additive notation rho=(1,0,0). Conjugation of rho is -rho plus a
nonzero invariant tag of order four. The arithmetic tests respect the
cosets of H=4Z times the finite tags and keep every multiplicity.
"""

from collections import Counter
from itertools import product

RHO = (1, 0, 0)
CHI = (4, 0, 0)
H = (-8, 0, 0)


def add(*xs):
    return sum(x[0] for x in xs), sum(x[1] for x in xs) % 4, sum(x[2] for x in xs) % 4


def neg(x):
    return -x[0], -x[1] % 4, -x[2] % 4


def star(x):
    i, a, b = x
    return -i, (b + i) % 4, (a + i) % 4


def ratio(x):
    return add(star(x), neg(x))


def labels(a, b):
    return tuple(
        Counter(add(f(x), g(y)) for x, y in product(a, b))
        for g in (add, star)
        for f in (add, star)
    )


def translate(z, t):
    return Counter({add(x, t): n for x, n in z.items()})


def observe(target, s, t):
    p, r, u, v = target
    return p + translate(r, s) + translate(u, t) + translate(v, add(s, t))


def recover(diff):
    """Solve (h−1)z=d by cumulative sums on the eight angular residue classes."""
    left = Counter(diff)
    result = Counter()
    while left:
        top = max(left)
        count = -left.pop(top)
        if count:
            assert count > 0
            result[top] = count
            below = add(top, H)
            assert below[0] >= min(x[0] for x in diff)
            left[below] -= count
    return result


def two_rows(a, b):
    target = labels(a, b)
    q = ratio(RHO)
    obs = [observe(target, ratio(u), q) for u in (RHO, add(RHO, CHI))]
    diff = obs[1].copy()
    diff.subtract(obs[0])

    def sector(i, t):
        d = Counter({x: n for x, n in diff.items() if x[0] % 4 == i})
        return recover(translate(d, neg(t)))

    v = sector(0, add(q, q))
    r = sector(2, q)

    def conjugate(z):
        return Counter({star(x): n for x, n in z.items()})

    assert (conjugate(v), r, conjugate(r), v) == target
    return {
        "ranks": [len(a), len(b)],
        "row_supports": [len(x) for x in obs],
        "alphabet_sectors": sorted({x[0] % 4 for x in obs[0]}),
        "output_lengths": [z.total() for z in target],
        "multiplicities": [max(z.values()) for z in target],
    }


def one_row(x, y):
    # For all test indices |m|<=6 these angular exponents avoid fixed points.
    a, b = (40, 1, 1), (96, 2, 1)
    s, t = ratio(x), ratio(y)

    def flip(a, b, c):
        return neg(add(c, b)), add(star(c), star(a), b, star(b))

    if x[0] % 2 == 0:
        u, v = add(s, star(a)), b
        kind = "first"
    elif y[0] % 2 == 0:
        u, v = a, add(t, star(b))
        kind = "second"
    elif (x[0] + y[0]) % 4 == 0:
        u, v = flip(a, b, add(x, y))
        kind = "sum"
    else:
        z, v = flip(star(a), b, add(y, neg(x)))
        u = star(z)
        kind = "difference"
    assert u[0] % 4 == v[0] % 4 == 0
    before = labels([a] * 2, [b] * 3)
    after = labels([u] * 2, [v] * 3)
    assert before != after and observe(before, s, t) == observe(after, s, t)
    return kind


def run():
    x = [(4 * i, i % 4, i**2 % 4) for i in range(-4, 5)]
    widths = [([x[0]], [x[-1]]), (x * 2, x), (x[:4] + [x[1]], x[-3:] * 2)]
    probes = [(i, j, (i + j) % 4) for i in range(-6, 7) for j in range(4)]
    assert add(*([RHO] * 4)) == CHI and ratio(CHI) == H
    assert all(star(star(z)) == z for z in probes)
    controls = Counter(one_row(a, b) for a, b in product(probes, repeat=2))
    q = ratio(RHO)
    return {
        "rho_ratio": q,
        "ratio_square": add(q, q),
        "tests": [two_rows(a, b) for a, b in widths],
        "one_row_failures": dict(controls),
        "probes": controls.total(),
    }
