"""Joint inverse, paid two-height calibration and curved-ball witnesses."""

from fractions import Fraction as Q
from random import Random


def transpose(m):
    return [list(row) for row in zip(*m, strict=True)]


def matmul(m, n):
    return [
        [sum(a * b for a, b in zip(u, v, strict=True)) for v in transpose(n)] for u in m
    ]


def inv():
    # m kinks x_i=1/v_i. Invert successive slopes, then recover the atom.
    x = [Q(0)] + [Q(1, j) for j in range(5, 0, -1)]
    columns = []
    for j in range(1, len(x)):
        y = [int(k == j) for k in range(len(x))]
        r = [(y[k] - y[k - 1]) / (x[k] - x[k - 1]) for k in range(1, len(x))] + [0]
        columns.append(
            [(a - b) * z for a, b, z in zip(r[:-1], r[1:], x[1:], strict=True)]
        )
    matrix = transpose(columns)
    q = [[min(1, w * j) for j in range(5, 0, -1)] for w in x[1:]]
    assert matmul(q, matrix) == [[int(i == j) for i in range(5)] for j in range(5)]
    a = [1, -1, 0, 0, 0]
    b = [0, 0, 1, -2, 1]
    out = []
    for s in (-1, 1):
        m = [
            [Q(4 + s * (a[i] * b[j] + a[j] * b[i]), 100) for j in range(5)]
            for i in range(5)
        ]
        K = matmul(matmul(q, m), transpose(q))
        assert matmul(matmul(matrix, K), transpose(matrix)) == m
        out.append(K)
    l1 = [sum(map(abs, row)) for row in matrix]
    return {
        "radii": x[1:],
        "inverse": matrix,
        "row_l1": l1,
        "worst": max(l1) ** 2,
        "observations": out,
    }


def power(d, b, t):
    assert d != b
    return (b * t**d - d * t**b) / (b - d)


def swap(n, d, b, den, seed):
    """Integer comparison of three independent uniform coordinates per trial."""
    rng = Random(seed)
    t = Q(1, den)
    hit = power(d, b, t)
    both = power(d, 2 * b, t)
    counts = [0] * 4
    m = 52
    cutoff = (1 << (m * (b + d))) // den ** (d * b)
    for _ in range(n):
        common = (1 + rng.getrandbits(m)) ** b
        i, j = (common * (1 + rng.getrandbits(m)) ** d <= cutoff for _ in range(2))
        counts[2 * i + j] += 1
    assert sum(counts) == n
    return {
        "d": d,
        "b": b,
        "threshold": t,
        "hits": hit,
        "paired": both,
        "fresh": hit**2,
        "seed": seed,
        "pairs": n,
        "outcomes": counts,
    }


def ball():
    # u is a unit chart direction. In the complex line of c, k is its
    # squared projected length, a its signed real component on c/sqrt(3).
    def fs(t, r, k, a, root):
        return (4 - 3 * (1 + t * t) * k) * r * r - 8 * t * t * root * r * a - 16 * t * t

    t = Q(1, 40)
    lo, hi = Q(173, 100), Q(174, 100)
    assert lo * lo < 3 < hi * hi
    outer = Q(21, 200)
    cap = Q(99, 100)
    s = Q(1, 10)
    r = Q(1, 25)
    chart = Q(1, 16)
    checks = {
        "fs_outer": fs(t, outer, 1, 1, hi),
        "fs_inner": -fs(t, r, 0, -1, hi),
        "fs_transverse": fs(t, chart, Q(1, 4), Q(1, 2), hi),
        "fs_cap": -fs(t, s, cap**2, cap, lo),
        "shift_outer": outer - (r + chart),
        "shift_cap": chart**2 - s * s - r * r + 2 * r * s * cap,
        "outer_unsaturated_2": 1 - 2 * (8 * outer) ** 4,
        "cap_saturated_3": 3 * (8 * s) ** 4 - 1,
    }
    assert min(checks.values()) > 0
    a1 = (8 * r) ** 4 / 4
    a2 = (8 * (chart - r)) ** 4 / 2
    # lower bound on mass of spherical cap by integrating to .995
    b = Q(1, 5000) * checks["cap_saturated_3"]
    return {
        "positive_margins": checks,
        "a_fs": a1,
        "a_displaced": a2,
        "minus_b": b,
        "separations": [a * b / 25 for a in (a1, a2)],
    }


def run(times, inputs):
    result = []
    for j, (d, b, den) in enumerate([(2, 3, 2), (3, 5, 4)]):
        rows = [
            swap(2**17, l, r, den, 5901 + 2 * j + i)
            for i, (l, r) in enumerate(((d, b), (b, d)))
        ]
        for row in rows:
            est = Q(row["outcomes"][3], row["pairs"])
            assert abs(est - row["paired"]) < Q(1, 180)
            assert abs(est - rows[1 - rows.index(row)]["paired"]) > Q(1, 180)
        assert rows[0]["hits"] == rows[1]["hits"]
        result.append(rows)
    return {"inverse": inv(), "calibration": result, "curvature": ball()}
