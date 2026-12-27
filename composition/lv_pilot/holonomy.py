"""Scope pilot on LIV's supplied moving centres and closed visits."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import accumulate, combinations, pairwise, product

import sympy as sp

from ..campaign28 import render
from ..liv_pilot.flows import (
    chart,
    cyclic,
    lags,
    switches,
    transport,
    velocities,
    winding,
)
from .rays import smith

FIRST = "AAABBABB"
SECOND = "AABAABBB"
A = sp.Matrix([[1, 1], [0, 1]])
B = sp.Matrix([[0, -1], [1, 0]])
E = sp.eye(2)


def necklace(w):
    return min(w[i:] + w[:i] for i in range(len(w)))


def path(word):
    labels, _, z = switches(tuple(-1 if x == "A" else 1 for x in word))
    assert z[-1] == (4 * len(word), 0)
    return labels, z + z[:1]


def edge_readings(z):
    """The graph lives on x mod 4. Record the signed displacement as well."""
    steps = velocities(z)
    physical = []
    product = E
    for (x, y), (dx, dy) in zip(z, steps):
        if dy == 0:
            # Both baseline and return chord have identity transport.
            # Split the chord into unit occurrences for the periodic edge ledger.
            direction = 1 if dx > 0 else -1
            physical.extend(
                ((x + i * direction) % 4, y, direction, 0) for i in range(abs(dx))
            )
        else:
            edge = (x % 4, y, dx, dy)
            physical.append(edge)
            # Left-to-right crossings of the two upward branch cuts.
            if edge == (1, 2, 2, -2):
                product = product * A
            elif edge == (1, 0, 2, 2):
                product = product * B
    return tuple(sorted(physical)), product


def sweep(k):
    groups = defaultdict(list)
    for letters in product("AB", repeat=k):
        word = "".join(letters)
        _, z = path(word)
        step = velocities(z)
        G, M = edge_readings(z)
        winds = tuple(winding(z, (8 * i + 3, 2)) for i in range(k))
        assert winds == tuple(-int(x == "A") for x in word)
        right = tuple(winding(z, (8 * i + 5, 2)) for i in range(k))
        assert right == tuple(-int(x == "B") for x in word)
        groups[lags(step[:-1])].append((word, cyclic(lags(step)), G, M))
    equal = distinct = 0
    exceptional = set()
    for block in groups.values():
        for (u, p, g, M), (v, q, h, L) in combinations(block, 2):
            assert p == q and (g == h) == (u.count("A") == v.count("A"))
            if g != h:
                continue
            equal += 1
            a, b = necklace(u), necklace(v)
            if a == b:
                assert M.trace() == L.trace()
                continue
            distinct += 1
            exceptional.add(tuple(sorted((a, b))))
            assert {M.trace(), L.trace()} == {-2, 2}
    assert exceptional == ({(FIRST, SECOND)} if k == 8 else set())
    return [k, 2**k, len(groups), equal, distinct]


def rdic(F, phase=1):
    """Column coboundaries after contracting a spanning path of the visit cycle."""
    J = sp.Matrix([[-1, 1, -1], [-1, -3, 3], [2, 0, 0], [-1, 1, -1]])
    S = sp.Matrix([[-1, 0, 0, 1]])
    vertical = (J, S, sp.zeros(0, 1))
    v = (3, 4, 1)
    P = sp.Matrix([0, 1, 0, 0]) * sp.Matrix([[3, 1, 2, 0]])
    assert P * P == P and (P * J).is_zero_matrix and (S * P).is_zero_matrix
    transmission = (sp.eye(3), sp.eye(4) + (phase - 1) * P, sp.eye(1))
    residual = [
        sp.kronecker_product(F + E, t) - sp.eye(2 * n) for n, t in zip(v, transmission)
    ]
    D = []
    for i, d in enumerate(vertical):
        a, b = sp.kronecker_product(E, d), residual[i]
        t = sp.kronecker_product(E, vertical[i - 1]) if i else sp.zeros(6, 0)
        if i < 2:
            assert residual[i + 1] * a == a * b
        D.append(
            a.row_join(sp.zeros(a.rows, t.cols)).col_join(((-1) ** i * b).row_join(t))
        )
    assert all((b * a).is_zero_matrix for a, b in pairwise(D))
    ranks = [0, *[d.rank() for d in D], 0]
    return [n - ranks[i] - ranks[i + 1] for i, n in enumerate((6, 14, 10, 2))]


def jet_dimensions(M):
    """Nullities of ((1+u)M-I)^T on coefficient orders 0 through N-1."""
    out = []
    for N in range(1, 6):
        T = sp.kronecker_product(sp.eye(N), M.T - E).as_mutable()
        for j in range(1, N):
            T[2 * j : 2 * j + 2, 2 * j - 2 : 2 * j] = M.T
        out.append(2 * N - T.rank())
    return out


def scalar_control():
    # Quaternion returns from the two actual LIV nine-gap words.
    words = ((1, 1, 6, 6, 3, 1, 3, 6, 3), (1, 6, 1, 3, 1, 6, 6, 3, 3))
    panels = []
    maps = []
    for word in words:
        z = chart(tuple(accumulate(word, initial=1)))
        assert z[0] == z[-1]
        panels.append((lags(velocities(z)), Counter(pairwise(z))))
        a, b, c, d = transport(word)
        i = sp.I
        maps.append(sp.Matrix([[a + i * b, c + i * d], [-c + i * d, a - i * b]]) / 8)
    assert panels[0] == panels[1]
    assert [sp.simplify(M**3) for M in maps] == [E, -E]
    return ["".join(map(str, w)) for w in words]


def local_bounds():
    # For |u| <= 1/100, |v| <= 1/50 use pi^2 < 10 and cosh(pi |v|) < 6/5.
    r, s = Q(1, 100), Q(1, 50)
    C = Q(6, 5)
    assert 10 * C / 2 <= 6 and 100 * C / 24 <= 5 and 10 * C / 6 <= 2
    assert (Q(3, 4) + s / 2) * 6 <= 6 and (Q(5, 4) + s / 2) * 6 + 3 * s <= 8
    a = Q(3, 2) + 6 * r
    assert a * r <= s and 3 + 8 * a * a < 25
    assert (Q(3, 4) + r / 2) * 5 * r + Q(10, 4) + 3 < 6
    assert 6 * r < Q(27, 8) and Q(30, 8) + 6 * r <= 4
    assert 4 * r * r < s and 2 + 8 * s < 3 and 12 * r < 1
    return {
        "radii": [str(r), str(s)],
        "return_error_quadratic": 25,
        "critical_step_error_cubic": 6,
        "critical_return_bound": 12,
        "initial_scale": "1/2000",
    }


def run():
    census = [sweep(k) for k in range(1, 9)]
    M, L = [edge_readings(path(w)[1])[1] for w in (FIRST, SECOND)]
    assert M == sp.Matrix([[1, 4], [0, 1]]) and L == sp.Matrix([[-3, 2], [-2, 1]])
    assert ((M - E) ** 2).is_zero_matrix and ((L + E) ** 2).is_zero_matrix
    periods = []
    for m in range(1, 17):
        D, H = M**m - E, L**m - E
        assert smith(D) == [4 * m, 0]
        assert smith(H) == ([2, 2] if m % 2 else [2 * m, 0])
        periods.append([m, smith(D), smith(H)])
    planes, graded = {}, {}
    for sign in (1, -1):
        for m in (1, 2):
            for name, U in ((FIRST, M), (SECOND, L)):
                F = (sign * U) ** m - E
                q = 2 - F.rank()
                betti = rdic(F.T)
                assert betti == [q, 2 * q, q, 0]
                planes[f"{name}.{sign}.{m}"] = betti
                q1 = 2 - ((-sign * U) ** m - E).rank()
                degrees = rdic(F.T, (-1) ** m)
                assert degrees == [q, q + q1, q1, 0]
                graded[f"{name}.{sign}.{m}"] = degrees
    u = sp.Symbol("u")
    mu, nu = [sp.factor((E - u * T).det()) for T in (M, L)]
    assert sp.cancel((nu - mu) / (nu + mu) - 2 * u / (1 + u**2)) == 0
    resonant = (M, -L, E)
    assert all(sp.expand(((1 + u) * T - E).det()) == u**2 for T in resonant)
    jets = [jet_dimensions(T) for T in resonant]
    assert jets == [[1, 2, 2, 2, 2]] * 2 + [[2, 2, 2, 2, 2]]
    return {
        "columns": [
            "blocks",
            "words",
            "open_power",
            "equal_power_and_periodic_edges_pairs",
            "also_distinct_necklaces_pairs",
        ],
        "census": census,
        "pair": [FIRST, SECOND],
        "labels": list(path(FIRST)[0]),
        "products": [[[int(t) for t in row] for row in W.tolist()] for W in (M, L)],
        "period_smith": periods,
        "rdic_word_sign_period": planes,
        "rdic_graded_eighth_root": graded,
        "identity_control_words": scalar_control(),
        "jet_nullities": jets,
        "local": local_bounds(),
    }


if __name__ == "__main__":
    print(render(run()))
