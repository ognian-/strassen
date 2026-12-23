"""Certify a finite Pascal extension by symbolic primal and dual weights."""

from itertools import combinations
from fractions import Fraction as F
from ..fortytwo.diameter import tilt, box, contains


def optimize(points):
    import highspy as hi
    from sympy import Matrix
    from mpmath import iv as I

    n = len(points)
    top = (1 << n) - 1
    bits = [1 << i for i in range(n)]
    pairs = list(combinations(bits, 2))

    def distance(a, b):
        x, y = [points[m.bit_length() - 1] for m in (a, b)]
        z = I.sqrt((2 + sum(x)) * (2 + sum(y))) - sum(
            I.sqrt((2 * i + 1) * (2 * j + 1)) / 2 for i, j in zip(x, y)
        )
        return I.log(z + I.sqrt(z * z - 1))

    D = [distance(a, b) for a, b in pairs]

    def zero():
        return [0] * len(pairs)

    def val(row):
        return sum(
            (I.mpf(int(x.p)) * d / int(x.q) for x, d in zip(row, D) if x), I.mpf(0)
        )

    def enclosure(row):
        t = val(row) * 10**12
        z = int(t.a)
        assert t >= z - 1 and t < z + 2
        return [z - 1, z + 2]

    h = hi.Highs()
    h.silent()
    h.setOptionValue("threads", 1)
    h.setOptionValue("primal_feasibility_tolerance", 1e-9)
    V = [h.addVariable(lb=-hi.kHighsInf) for _ in range(top)]
    constraints = []

    def add(plus, minus, rhs=None):
        a = [0] * top
        for i in plus:
            a[i - 1] += 1
        for i in minus:
            a[i - 1] -= 1
        b = zero() if rhs is None else rhs
        expr = sum(V[i - 1] for i in plus) - sum(V[i - 1] for i in minus)
        h.addConstr(expr >= 0 if rhs is None else expr == float(val(Matrix(b)).mid))
        constraints.append((a, b, rhs is None))

    for m in range(1, top + 1):
        if m.bit_count() <= 3:
            add(
                [m],
                [],
                [
                    F(int(m & a and bool(m & b)), 2 if m.bit_count() == 3 else 1)
                    for a, b in pairs
                ],
            )
        missing = [x for x in bits if not m & x]
        for x in missing:
            add([m | x], [m])
            if any(
                contains([box(points[i]) for i in tri], box(points[x.bit_length() - 1]))
                for tri in combinations([i for i in range(n) if m >> i & 1], 3)
            ):
                add([m], [m | x], zero())
        for x, y in combinations(missing, 2):
            add([m | x, m | y], [m, m | x | y])

    def solve(sign):
        h.minimize(sign * V[14])
        assert h.getModelStatus() == hi.HighsModelStatus.kOptimal
        active = [
            i
            for i, k in enumerate(h.getBasis().row_status)
            if k != hi.HighsBasisStatus.kBasic
        ]
        assert len(active) == top
        inv = Matrix([constraints[i][0] for i in active]).inv()
        X = inv * Matrix([constraints[i][1] for i in active])
        dual = sign * inv[14, :]
        assert all(w >= 0 or not constraints[i][2] for i, w in zip(active, dual))
        slack = Matrix([r[0] for r in constraints]) * X - Matrix(
            [r[1] for r in constraints]
        )
        assert all(
            not any(row) or ineq and val(row) > 0
            for row, (_, _, ineq) in zip(slack.tolist(), constraints)
        )
        return [
            enclosure(X[14, :]),
            list(map(str, X[14, :])),
            active,
            [[i, str(w)] for i, w in zip(active, dual) if w],
        ]

    return [points, len(constraints), solve(1), solve(-1)]


def run(times, inputs):
    from mpmath import iv as I

    old = I.dps
    try:
        I.dps = 55
        base = [(0, 0), (1, 0), (1, 2), (0, 2)]
        sites = list(map(box, base))
        chords = [tilt(*(sites[i:] + sites[:i])) for i in range(4)]
        tests = [
            [],
            [(0, 1)],
            [(1, 1)],
            [(0, 1), (1, 1)],
            [(3, 0), (0, 5)],
            [(8, 0), (0, 16)],
            [(1, 1), (3, 0), (0, 5)],
        ]
        return dict(
            chords=chords, extensions=[optimize(base + extra) for extra in tests]
        )
    finally:
        I.dps = old
