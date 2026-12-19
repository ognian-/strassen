"""Verify an entire pencil of strictly positive collisions by interval contraction."""

from functools import cache
from pathlib import Path

from ..twenty.fox import columns, f, independent

D = 2**16
S = 10**14
A = (1, 1, 1, 5, 11)
B = (3, 5, 6, 5, 3)


@cache
def panel():
    t, r, h, _ = f.clock_rows(6)
    base = independent(h[:16])
    assert len(base) == 13
    a, b = [f.x.evaluate(v, list(zip(*h[16:21]))) for v in [A, B]]
    return t, base, a, b


def forms(y, t):
    values = []
    jac = []
    for i, j in t:
        row = [0] * 24
        val = 0
        for sign, start in [(1, 0), (-1, 12)]:
            for a, b in [(i, j)] if i == j else [(i, j), (j, i)]:
                k = start + a - 1
                l = start + b + 5
                row[k] += sign * y[l]
                row[l] += sign * y[k]
                val += sign * y[k] * y[l]
        values.append(val)
        jac.append(row)
    return values, jac


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def eliminate(jac, cols):
    # Fraction-free Gauss-Jordan. The right block is the adjugate
    # up to pivot sign, with the same denominator on every row.
    n = len(jac)
    rows = [[r[c] for c in cols] + [int(i == j) for j in range(n)] for i, r in enumerate(jac)]
    den = 1
    for i in range(n):
        k = next(k for k in range(i, n) if rows[k][i])
        rows[k], rows[i] = rows[i], rows[k]
        head = rows[i]
        p = head[i]
        for j, r in enumerate(rows):
            if i != j:
                rows[j] = [(p * x - r[i] * y) // den for x, y in zip(r, head)]
        den = p
    return abs(den), [[q if den > 0 else -q for q in r[n:]] for r in rows]


def certify(left, right, cols=None, sign=1):
    t, base, a, b = panel()
    assert sign in (1, -1)
    b = [sign * v for v in b]
    i, *x = left
    j, *y = right
    assert len(x) == len(y) == 24 and 0 <= i < j <= D
    u = [p + q for p, q in zip(x, y)]
    v = [q - p for p, q in zip(x, y)]
    obs = base + [[p * (2 * D - i - j) + q * (i + j) for p, q in zip(a, b)]]
    change = [(q - p) * (j - i) for p, q in zip(a, b)]
    f0, J = forms(u, t)
    f2, H = forms(v, t)
    f1 = [dot(row, v) for row in J]
    jac = [[dot(z, w) for z in zip(*J)] for w in obs]
    if cols is None:
        cols = columns(jac)
    assert len(cols) == len(set(cols)) == 14 and min(cols) >= 0 and max(cols) < 24
    den, inv = eliminate(jac, cols)
    j0 = list(zip(*J))
    j1 = list(zip(*H))
    beta = lip = curv = 0
    for k, r in enumerate(inv):
        p = [dot(r, col) for col in zip(*obs)]
        q = [r[-1] * c for c in change]
        beta = max(
            beta,
            abs(dot(p, f0))
            + abs(dot(p, f1) + dot(q, f0))
            + abs(dot(p, f2) + dot(q, f1))
            + abs(dot(q, f2)),
        )
        assert [dot(p, j0[c]) for c in cols] == [den * int(k == l) for l in range(14)]
        lip = max(lip, sum(abs(dot(p, j1[c]) + dot(q, j0[c])) + abs(dot(q, j1[c])) for c in cols))
        curv = max(curv, 4 * sum(abs(a) + abs(b) for a, b in zip(p, q)))
    rad = 1 + 2 * beta // den
    bound = lip + curv * rad
    # Positive inputs and a strict difference on coefficient (1,1)
    lo = [a - abs(b) - rad for a, b in zip(u, v)]
    hi = [a + abs(b) + rad for a, b in zip(u, v)]
    gap = lo[12] * lo[18] - hi[0] * hi[6]
    if 2 * bound >= den or min(lo) <= 0 or gap <= 0:
        raise ArithmeticError(i, j, bound / den, min(lo) / (2 * S), gap / (4 * S * S))
    # Perturb the unscaled scalar by an arbitrary row of 21 coefficients.
    # After preconditioning its magnitude is bounded using the final
    # column of the inverse. The quadratic has at most 4 terms per entry.
    amp = 2 * D * max(abs(row[-1]) for row in inv)
    value_budget = den * rad - beta - bound * rad
    derivative_budget = den - 2 * bound
    size = max(hi)
    k = 0
    while (
        10**k * value_budget <= 84 * amp * size**2 or 10**k * derivative_budget <= 168 * amp * size
    ):
        k += 1
    return [cols, rad, (10**6 * bound + den - 1) // den, min(lo), gap, k]


def path(name, sign):
    data = [
        list(map(int, l.split())) for l in Path(__file__).with_name(name).read_text().splitlines()
    ]
    assert data[0][0] == 0 and data[-1][0] == D and len(data[-1]) == 25
    rows = []
    for a, b in zip(data, data[1:]):
        if len(a) == 25:
            # At a shared endpoint a different positive solution can be used.
            assert a[0] == b[0]
            continue
        cols, r, q, lo, gap, k = certify(a[:25], b[:25], a[25:], sign)
        rows.append([a[0], b[0], r, q, lo, gap, k])
    return rows


def run(times, inputs):
    t, base, a, b = panel()
    grad = [[(i == k) * j + (j == k) * i for i, j in t] for k in range(1, 7)]
    ranks = [f.rank(base + extra) for extra in ([], [a, b], grad, [a, b, *grad])]
    assert ranks == [13, 15, 15, 15]
    return dict(
        weights=[A, B],
        ranks=ranks,
        denominator=D,
        scale=2 * S,
        intervals=path("fox_path.txt", 1),
        opposite=path("fox_opposite.txt", -1),
    )
