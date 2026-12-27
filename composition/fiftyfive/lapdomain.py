"""Continuous transmission with nonsplit coefficients and physical marked visits."""

from collections import Counter
from functools import cache
from itertools import pairwise, product

import sympy as sp

from ..lv_pilot.holonomy import FIRST, SECOND, B, E, edge_readings, path
from ..lv_pilot.periodic import pairs, power, pressure, rings

BASE = (
    FIRST.replace("A", "2").replace("B", "4"),
    SECOND.replace("A", "2").replace("B", "4"),
)
REVERSE = ("222224242244", "222242224244")
TIE = ("224424244444", "224244424444")
J = sp.Matrix([[-1, 1, -1], [-1, -3, 3], [2, 0, 0], [-1, 1, -1]])
S = sp.Matrix([[-1, 0, 0, 1]])
N = sp.Matrix([0, 1, 1]) * sp.Matrix([[1, 0, 0]])
R = sp.Matrix([0, 1, 0, 0]) * sp.Matrix([[3, 1, 2, 0]])


def word(w, r=1):
    m = E
    for x in w:
        m = m * (sp.Matrix([[1, r], [0, 1]]) if x == "2" else B)
    return m.applyfunc(sp.expand)


def dims(transports):
    """Each loop supplies (column transport, cut count, vertical character).
    Assemble the actual twisted differential on the bouquet after tree elimination.
    """
    k = len(transports)
    dims = (3, 4, 1)
    f = []
    for i, d in enumerate(dims):
        rows = []
        for m, c, t in transports:
            C = (sp.eye(3) + c * N, sp.eye(4) + (t - 1) * R, sp.eye(1))
            rows.append(sp.kronecker_product(m, C[i]) - sp.eye(2 * d))
        f.append(sp.Matrix.vstack(*rows))
    vertical = [sp.kronecker_product(E, x) for x in (J, S, sp.zeros(0, 1))]
    matrices = []
    for i, j in enumerate(vertical):
        if i < 2:
            assert f[i + 1] * j == sp.kronecker_product(sp.eye(k), j) * f[i]
        p = (
            sp.kronecker_product(sp.eye(k), vertical[i - 1])
            if i
            else sp.zeros(6 * k, 0)
        )
        matrices.append(
            j.row_join(sp.zeros(j.rows, p.cols)).col_join(
                ((-1) ** i * f[i]).row_join(p)
            )
        )
    assert all((b * a).is_zero_matrix for a, b in pairwise(matrices))
    domain = [x.cols for x in matrices] + [matrices[-1].rows]
    ranks = [0, *[x.rank() for x in matrices], 0]
    h = [int(d - ranks[i] - ranks[i + 1]) for i, d in enumerate(domain)]
    q = []
    for j in (0, 1):
        q.append(2 - sp.Matrix.vstack(*[t**j * m - E for m, c, t in transports]).rank())
    assert h == [q[0], sum(q) + 2 * (k - 1), q[1] + 2 * (k - 1), 0]
    return h


def endpoints():
    assert (
        J * N == sp.zeros(4, 3) and R * J == sp.zeros(4, 3) and S * R == sp.zeros(1, 4)
    )
    assert N * N == sp.zeros(3) and R * R == R
    m, l = [word(w) for w in BASE]
    for T, W in ((m, FIRST), (l, SECOND)):
        _, p = path(W)
        assert edge_readings(p)[1] == T and len(p) == 34
    records = []
    for lap in (1, 2, 3):
        for scalar, phase in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            rows = [((scalar * T.T) ** lap, 8 * lap, phase**lap) for T in (m, l)]
            records.append([lap, scalar, phase, *[dims([u]) for u in rows], dims(rows)])
    return records


def trace_polynomials():
    x, y, d = sp.symbols("x y d")

    @cache
    def tr(w):
        if len(w) <= 1:
            return x if w else sp.Integer(2)
        for j in range(len(w)):
            v = w[j:] + w[:j]
            if v[0] == v[1]:
                return sp.expand(x * tr(v[1:]) - d * tr(v[2:]))
        if len(w) == 2:
            return y
        return sp.expand(y * tr(w[2:]) - d * d * tr(w[4:]))

    r = sp.Symbol("r")
    values = []
    for w1, w2 in (BASE, REVERSE, TIE):
        diff = sp.factor(tr(w2) - tr(w1))
        assert diff == (
            0
            if (w1, w2) == BASE
            else d**2 * x**2 * (y - 2 * d) * (x**2 - 2 * d - y) ** 2
        )
        values.append([w1, w2, str(diff), *[str(word(w, r).trace()) for w in (w1, w2)]])
    return values


def compare(pair, r):
    w, v = [rings(tuple(int(x) for x in u for j in range(r))) for u in pair]
    assert power(w) == power(v)
    length = next(k for k in range(1, len(w) + 1) if pairs(w, k) != pairs(v, k))
    assert length > 2 * r + 2
    P, Q = pressure(w), pressure(v)
    assert (P == Q) == (pair == BASE)
    return [r, length, sum(P), sum(Q)]


def shortest(pair):
    for k in range(10):
        counts = Counter()
        winners = []
        for t in product("24", repeat=k):
            s = "".join(t)
            q = tuple(int(2 - (word(u + s) - E).rank()) for u in pair)
            counts[q] += 1
            if q[0] != q[1]:
                winners.append([s, *q])
        if winners:
            return [k, sorted(counts.items()), winners]
    raise AssertionError


def run(times, inputs):
    data = []
    for pair in (BASE, REVERSE, TIE):
        data.append(
            {
                "words": pair,
                "windows": [compare(pair, r) for r in (1, 5, 9)],
                "suffix": shortest(pair),
                "laps": [
                    [dims([((word(u).T) ** m, len(u) * m, 1)]) for m in (1, 2, 3)]
                    for u in pair
                ],
            }
        )
    return {"identities": trace_polynomials(), "visits": endpoints(), "windows": data}
