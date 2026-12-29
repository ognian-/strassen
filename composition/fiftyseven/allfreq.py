"""Prove a common frequency menu optimum using upper Gram matrices."""

from math import factorial, lcm, prod
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np
from sympy import Matrix, Rational

from ..fiftyfive.ulamrank import diagrams, matrix
from ..fiftysix.siteaddress import schedules
from ..fortyseven.common import get
from .closing import compile_solver
from .commonlist import PAIRS

REQUIRES = ("commonlist",)
T = 1 << 156
S = 1 << 50


def atan(y):
    assert 121 * y**121 > T
    return sum(((-1) ** i * T) // ((2 * i + 1) * y ** (2 * i + 1)) for i in range(60))


def sample():
    p = 16 * atan(5) - 4 * atan(239)
    v = [0]
    assert 2**65 * T < factorial(65)
    for k in range(1, 129):
        x = p * k // 257
        assert 0 < x < 2 * T
        u = a = x
        for j in range(1, 32):
            a = a * x * x // (T * T * 2 * j * (2 * j + 1))
            u += (-1) ** j * a
        v.append(2 * u)
    w = v + v[:0:-1]
    return w + [-y for y in w]


def gram(name):
    x = (8 * np.arange(8) + dict(schedules(4))[name]).tolist()
    s = sample()
    V = np.array(
        [
            [
                prod(s[z * (x[a] - x[b]) % 514] for a, b in P) // T**3
                for P in diagrams(4)
            ]
            for z in range(1, 129)
        ],
        dtype=object,
    )
    C = matrix(x)
    R = Rational(2, 257) * (C.T * C).inv()
    L = lcm(*(int(y.q) for y in R))
    H = np.array([[int(t * L) for t in row] for row in R.tolist()], dtype=object)
    # Error less than one integer tick per entry before flooring.
    delta = 1 << 22
    assert 4 * 3**3 * 2000 + 1 < delta
    assert delta * (32 * T + delta) * abs(H).sum() * S < T * T * L
    partial = V @ H @ V.T
    Q = np.array(partial * S // (T * T * L), dtype=np.int64)
    assert np.array_equal(Q, Q.T)
    return Q


def bounds(Q):
    n = len(Q[0])
    pad = 2 * n * np.eye(n, dtype=np.int64)
    return Q - pad, Q + pad


def exact(B, used, lower=False):
    """Minimum squared volume numerator across both grids."""
    vals = []
    for A in B:
        M = Matrix(A[np.ix_(used, used)].tolist())
        if lower:
            assert all(
                M[:j, :j].det(method="domain-ge") > 0 for j in range(1, len(used))
            )
        vals.append(int(M.det(method="domain-ge")))
    return min(vals)


def visit(exe, Q, start, limit):
    lo, hi = bounds(Q)
    n = len(lo[0])
    d = len(start)
    incumbent = exact(lo, start, True)
    goal = incumbent / (S**d) * (1 - 2**-38)
    assert (
        0 < goal < 1
        and goal.as_integer_ratio()[0] * S**d < incumbent * goal.as_integer_ratio()[1]
    )
    data = f"{n} {d} {goal:.17g} {limit}\n" + " ".join(map(str, hi.ravel().tolist()))
    lines = check_output([exe], input=data, text=True).splitlines()
    tag, *values = lines.pop().split()
    steps, leaves, *layers = map(int, values)
    assert tag == "end" and steps == sum(layers) and leaves == len(lines)
    results = []
    for line in lines:
        t, *ix = line.split()
        assert t == "leaf" and len(set(ix)) == len(ix) == d
        B = sorted(map(int, ix))
        upper = exact(hi, B)
        if upper >= incumbent:
            results.append((exact(lo, B, True), upper, [i + 1 for i in B]))
    results.sort(reverse=True)
    if steps <= limit:
        assert results and len(results) == len({tuple(t) for _, _, t in results})
        assert all(m < results[0][0] for _, m, _ in results[1:])
    return {
        "start": [i + 1 for i in start],
        "lower": incumbent,
        "denominator": S**d,
        "threshold": goal.as_integer_ratio(),
        "visits": steps,
        "layers": layers,
        "limit": limit,
        "complete": steps <= limit,
        "leaves": leaves,
        "kept": results,
    }


def run(times, inputs):
    panel = get("commonlist", inputs)
    Q = np.stack([gram(n) for n in PAIRS])
    results = {}
    with TemporaryDirectory() as loc:
        exe = compile_solver(loc, "_frequency")
        for label, idx in (("joint", [0, 1]), (PAIRS[0], [0, 0]), (PAIRS[1], [1, 1])):
            t = perf_counter()
            begin = [j - 1 for j in panel[label]["list"]]
            results[label] = visit(exe, Q[idx], begin, 10000000)
            times[label] = perf_counter() - t
    return results
