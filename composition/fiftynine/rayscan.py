"""Double misses on scaled paths. Every matrix certificate uses exact rationals."""

from fractions import Fraction as F
from itertools import product
from math import ceil
from random import Random

CELLS = tuple(product(range(1, 6), repeat=2))
SLOPES = sorted({F(i, j) for i, j in CELLS})


def vector(f):
    return [f(i, j) - f(i, 5) - f(5, j) + f(5, 5) for i, j in CELLS if i < 5 and j < 5]


def dot(x, y):
    return sum(i * j for i, j in zip(x, y, strict=True))


def invert(rows):
    n = len(rows)
    A = [
        list(map(F, row)) + [F(i == j) for j in range(n)] for i, row in enumerate(rows)
    ]
    used = 0
    for j in range(len(rows[0])):
        h = next((i for i in range(used, n) if A[i][j]), None)
        if h is None:
            continue
        A[used], A[h] = A[h], A[used]
        v = A[used]
        v[:] = [x / v[j] for x in v]
        for i, u in enumerate(A):
            if i != used and u[j]:
                u[:] = [x - u[j] * y for x, y in zip(u, v, strict=True)]
        used += 1
    return used, [r[len(rows[0]) :] for r in A]


def score(rows, prob):
    n, inverse = invert(rows)
    assert n == len(rows) == len(rows[0]) == 16

    def output(i, j):
        v = vector(lambda a, b: F((i, j) == (a, b)))
        return [dot(v, c) for c in zip(*inverse, strict=True)]

    rights = [output(*cell) for cell in CELLS]
    back = list(zip(*rows, strict=True))
    for cell, r in zip(CELLS, rights, strict=True):
        assert [dot(r, c) for c in back] == vector(lambda a, b, p=cell: F((a, b) == p))
    worst = max(sum(map(abs, r)) for r in rights)
    raw = max(sum(abs(a / b) for a, b in zip(r, prob, strict=True)) for r in rights)
    assert raw >= worst
    return [str(worst), str(raw)]


def interval(i, j, k, t=F(1), power=1):
    b = min(t, F(1, i), F(1, j * k))
    return b**power * (
        1
        - (i + j * k) * b * F(power, power + 1)
        + i * j * k * b * b * F(power, power + 2)
    )


def trial():
    def row(k, p=1, t=F(1)):
        return vector(lambda i, j: interval(i, j, k, t, p))

    def mixed(k):
        return [(x + y) / 2 for x, y in zip(row(k), row(k, 2), strict=True)]

    pure = [row(k) for k in SLOPES]
    kernel = [-1, 1, 0, 0, 1, 1, 0, -2, 0, 0, 0, 0, 0, -2, 0, 2]
    assert invert(pure)[0] == 15
    assert all(not dot(r, kernel) for r in pure)
    assert dot(row(F(1), 2), kernel) == -F(1, 24)
    assert dot(row(F(1), 1, F(1, 2)), kernel) == F(1, 24)
    plans = {}

    def charge(name, rows, points, prob=None):
        norm, raw = score(rows, prob or [1] * 16)
        # 32 exp(-2 N e^2) <= .05 using log 640 < 6.462.
        n = ceil(F(6462, 2000) * (100 * F(raw)) ** 2)
        plans[name] = {
            "settings": points,
            "conditional": norm,
            "direct": raw,
            "pairs_each": n,
            "total_calls": 2 * n * len(points),
        }
        return F(norm)

    baseline = charge(
        "rectangle",
        [
            vector(lambda i, j, a=a, b=b: max(0, 1 - F(i, a)) * max(0, 1 - F(j, b)))
            for a, b in CELLS
            if a > 1 and b > 1
        ],
        [[a, b] for a, b in CELLS if a > 1 and b > 1],
    )
    assert baseline == 256
    old = charge(
        "first16", [mixed(k) for k in SLOPES[:16]], list(map(str, SLOPES[:16]))
    )
    ks = list(
        map(
            F,
            [
                "2/5",
                "5/4",
                "5/2",
                "9/40",
                "3/4",
                "7/2",
                "1/2",
                "17/12",
                "1/3",
                "3",
                "1",
                "3/5",
                "2",
                "4/5",
                "5",
                "2/3",
            ],
        )
    )
    new = charge("mixed", [mixed(k) for k in ks], list(map(str, ks)))
    assert old > 100 * new
    terms = [
        "17/24",
        "1/3",
        "3/4",
        "17/12",
        "9/20",
        "5/4",
        "9/10",
        "9/40",
        "1/3",
        "11/4",
        "19/30",
        "2",
        "1",
        "3",
        "4/3",
        "4/5",
    ]
    weights = [1, 2, 2, 1, 2, 1, 2, 2, 1, 2, 2, 1, 1, 1, 2, 1]
    settings = list(zip(terms, weights, strict=True))
    charge("separate", [row(F(k), p) for k, p in settings], settings)
    bins = [
        ("1/3", "1/5"),
        ("4/3", "3/10"),
        ("9/40", "3/10"),
        ("1", "1/3"),
        ("11/4", "1/6"),
        ("1/2", "1/2"),
        ("2", "1/6"),
        ("17/24", "1/2"),
    ]
    B = []
    prob = []
    for f, g in bins:
        k, t = F(f), F(g)
        u, v = row(k, 1, t), row(k)
        B.append([a / t for a in u])
        B.append([(b - a) / (1 - t) for a, b in zip(u, v, strict=True)])
        prob.extend([t, 1 - t])
    charge("one_bit", B, bins, prob)
    assert invert([row(F(k)) for k, _ in bins])[0] == 8
    return plans


def paired(k):
    z = []
    for sign in (-1, 1):
        a, b = [0, 0, 0, -1, 1], [1, -2, 1, 0, 0]

        def joint(f, sign=sign, a=a, b=b):
            return sum(
                F(4 + sign * (a[i - 1] * b[j - 1] + a[j - 1] * b[i - 1]), 100) * f(i, j)
                for i, j in CELLS
            )

        v = joint(lambda i, j: (F(1, i) - F(1, j)) ** 2 * min(i, j) / 2)
        assert v == F(281, 3000)
        p = joint(lambda i, j: interval(i, j, k))
        x = sum(F(1, 10 * i) for i in range(1, 6))
        y = sum(
            (1 - min(F(1), i * k) / 2) * min(F(1), F(1, i * k)) / 5 for i in range(1, 6)
        )
        assert joint(lambda i, j: min(1, F(i, 5)) * min(1, F(j, 2))) == F(
            540 - sign, 1000
        )
        z.append([p, x - p, y - p, 1 - x - y + p])
    gap = z[1][3] - z[0][3]
    assert gap <= 0 and (gap == 0) == (F(3, 4) <= k <= F(4, 3))
    # Minimax success for a randomized final guess. Minimize the piecewise
    # linear prior-weighted envelope over its breakpoints.
    chance = min(
        sum(max(p * x, (1 - p) * y) for x, y in zip(*z, strict=True))
        for p in (v / (u + v) for u, v in zip(*z, strict=True) if u + v)
    )
    return [str(k), list(map(str, z[0])), list(map(str, z[1])), str(gap), str(chance)]


def displacement():
    from mpmath.ctx_iv import MPIntervalContext

    iv = MPIntervalContext()
    iv.dps = 35

    def cap(x):
        s = iv.sqrt(1 - x * x)
        return (iv.atan2(s, x) - s * x * (5 - 2 * x * x) / 3) / iv.pi

    q = []
    for n in range(1, 6):
        R, r, d = iv.mpf(n) ** (-iv.mpf(1) / 4), iv.mpf(1) / 2, iv.mpf(8) / 25
        if R > r + d:
            q.append(n * r**4)
        else:
            assert R > r - d and R < r + d
            a = (d * d + R * R - r * r) / (2 * d)
            q.append(cap(a / R) + n * r**4 * cap((d - a) / r))
    gap = (q[-1] - q[-2]) * (q[0] - 2 * q[1] + q[2]) / 25

    def enclosure(v):
        x = round(float(v.a) * 10**12)
        assert x - 1 < 10**12 * v < x + 1
        return [x - 1, x + 1]

    assert gap < 0
    return {"scale": 10**12, "hits": [enclosure(v) for v in q], "gap": enclosure(gap)}


def named():
    ks = [
        "1/10",
        "1/5",
        "1/4",
        "257/1000",
        "3/10",
        "3/4",
        "1",
        "4/3",
        "2",
        "13/4",
        "5",
        "10",
    ]
    rows = [paired(F(k)) for k in ks]
    assert rows[6][1][-1] == "1993/3000"
    assert F(rows[8][3]) == -F(23, 540000)
    return rows


def universal(i, j, k):
    # Positive power mixture. Here direct summation in logarithms is faster
    # and preserves explicit rational bounds.
    t = F(1, 2 * max(i, j * k))
    l = -sum(t**n / n for n in range(1, 96))
    c = t / (1 - t)
    a = i + j * k
    d = i * j * k
    z = c - 2 * a * (l + c) + 4 * d * (c + t + 2 * l)
    e = abs(8 * d - 2 * a) * t**96 / (96 * (1 - t))
    return z, e


def blind():
    # The hidden joint table is drawn only after the 15-slope menu has
    # been fixed. The dictionary, not the occupied sites, is supplied.
    atoms = tuple(product(map(F, ["1", "3/2", "2", "3"]), repeat=2))
    ks = list(
        map(
            F,
            [
                "1/4",
                "21/20",
                "103/40",
                "1/2",
                "61/40",
                "27/40",
                "141/40",
                "4/5",
                "51/40",
                "2/5",
                "81/40",
                "37/40",
                "7/4",
                "3/4",
                "121/40",
            ],
        )
    )
    B = []
    unit = 10**22
    for k in ks:
        values = []
        for i, j in atoms:
            z, e = universal(i, j, k)
            v = F(round(z * unit), unit)
            assert abs(z - v) + e < F(1, unit)
            values.append(v)
        B.append(values)
    rank, R = invert([[x - a[-1] for x in a[:-1]] for a in B])
    assert rank == 15
    R.append([-sum(c) for c in zip(*R, strict=True)])
    amp = max(sum(map(abs, r)) for r in R)
    assert amp * F(2 * 15, unit) < F(1, 1000)
    rng = Random(59157)
    sel = sorted(set([0, 2, 5, 8, 13, 15] + rng.sample(range(16), 5)))
    seed = [rng.randrange(1, 15) if i in sel else 0 for i in range(16)]
    total = sum(seed)
    y = [dot(v, seed) / total for v in B]

    def reconstruct(y):
        vals = [x - r[-1] for x, r in zip(y, B, strict=True)]
        a = [dot(row, vals) for row in R]
        a[-1] += 1
        return a

    assert reconstruct(y) == [F(x, total) for x in seed]
    trials = []
    for digits in [5, 7, 9, 10, 11, 12, 13, 14, 15]:
        S = 10**digits
        obs = [round(x * S) for x in y]
        assert all(
            abs(z - F(o, S)) + F(1, unit) < F(1, 2 * S)
            for z, o in zip(y, obs, strict=True)
        )
        bound = amp * (F(1, unit) + F(1, 2 * S))
        restored = [round(v * total) for v in reconstruct([F(o, S) for o in obs])]
        trials.append([digits, restored == seed, bound * 2 * total < 1])
    assert trials[-1][-1] and not trials[0][-1]
    return {
        "atoms": [[str(i), str(j)] for i, j in atoms],
        "slopes": list(map(str, ks)),
        "scale": unit,
        "amplifier": str(amp),
        "population": seed,
        "den": total,
        "rounding": trials,
        "samples": [round(x * 10**15) for x in y],
    }


def run(times, inputs):
    return {
        "plans": trial(),
        "paired": named(),
        "displaced": displacement(),
        "held": blind(),
    }
