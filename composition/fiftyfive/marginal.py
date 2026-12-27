"""Largest mark disclosure advantage and a test of two serial purchases."""

from fractions import Fraction as Q
from itertools import pairwise, product
from math import gcd

from ..fiftyfour._tariff import case
from ..fiftyfour._trinity import Triple, tariffs
from ..fiftythree._serial import compose, graph
from ._marked import certify
from ._markgrid import evaluator, sweep


def bound(i):
    return Q(31, 2) if i == 1 else Q(30 * i, i + 1)


def witness(i):
    z = bound(i)
    p = 17 + z
    U = p.denominator
    t = p.numerator
    d = t + 22 * U
    P = [t, 0, 0]
    A, S, H, L = compose(graph(i, True), graph(1, True), P, d, unit=U)
    h = 2 * t + 39 * U
    T = 3 * t + 22 * U
    assert A[-1] == [(h, h + d), (T, T), (h + d, h)]
    assert S[-1] == h + (2 * i + 1) * t and H[-1] - S[-1] == z * U
    q = 3 * i + 1
    V = (16 * q + 1, 10 * q + 2, 12 * q)
    old = case(i, V, 3, q)[1]
    _, s, r, _ = compose(graph(i, True), graph(0, True), V, 3, unit=q)
    assert old == [s[-1], r[-1]] and r[-1] - s[-1] == 1
    return [i, t, d, U, S[-1], H[-1], [v[-1] for v in L], old]


def duel(n):
    count = 0
    for p in (33, 36, 37, 40, 47, 51):
        q = p - 9
        for d in (q + 1, q + 31, 2 * p - 1, 2 * p + 23, 4 * p + 200):
            e = d - q
            G = {}
            F = {}
            for a in range(n):
                for b in range(n):
                    for mode, T in enumerate((F, G)):
                        H = T[a, b - 1] if b else -9 * a
                        J = T[a - 1, b] if a else (d - 9 * b if mode else 0)
                        T[a, b] = min(max(d + H, J), q + max(H, J))
                        L = max(min(k * q, e - 9 * k) for k in range(e // 9 + 1))
                        need = (b + 1) * q + min(
                            a * q + (e if mode else 0), b * e + (e if mode else L)
                        )
                        assert T[a, b] == need
                        count += 1
    return count


def slope(n, small):
    # Every root-to-leaf affine bill has nonnegative integer slope.
    G, R = graph(n, True)
    H = []
    for f, k, M in G:
        H.append(
            0
            if k >= 0
            else max(
                H[j]
                + int(a == 2)
                + (r >= 0) * (3 if small else 1)
                + 2 * int(small and f == 2 and r == -2 and a == 0)
                for a, L in M
                for j, r in L
            )
        )
    return H[R[-1]]


def reduce_curve(data):
    out = []
    for x, V in data:
        if len(out) > 1:
            (a, A), (b, B) = out[-2:]
            if all(
                (t - r) * (b - a) == (s - r) * (x - a)
                for r, s, t in zip(A, B, V, strict=True)
            ):
                out.pop()
        out.append((x, V))
    return [[str(x), [str(v) for v in V]] for x, V in out]


def intervals(d):
    # Insert exact interior zeros of the interaction, preserving zero plateaux.
    output = []
    for (x, A), (y, B) in pairwise(d):
        h, r, l, s = A
        a = r + l - h - s
        h, r, l, s = B
        b = r + l - h - s
        L = [(x, a), (y, b)]
        if a * b < 0:
            L.insert(1, (x + (y - x) * a / (a - b), 0))
        for (u, m), (v, n) in pairwise(L):
            sign = int(m + n > 0) - int(m + n < 0)
            if output and sign == output[-1][2] and (m or not sign):
                output[-1][1] = str(v)
            else:
                output.append([str(u), str(v), sign])
    return output


def curve(small, exe):
    hi, lo = (Q(1), Q(0)) if small else (Q(47), Q(65, 2))
    bounds = [slope(i, small) + 2 * slope(1, small) for i in [1, 2]]
    lim = max(bounds)
    grid = sorted(
        Q(a, b)
        for b in range(1, lim + 1)
        for a in range(int(lo * b), int(hi * b) + 1)
        if gcd(a, b) == 1 and lo * b <= a <= hi * b
    )
    assert grid[0] == lo and grid[-1] == hi
    pairs = list(product([1, 2], (False, True)))
    points = {j: [] for j in pairs}
    rates = []
    for t in grid:
        a, U = t.numerator, t.denominator
        P, d = (
            ([16 * U + a, 10 * U + 2 * a, 12 * U], 3 * a)
            if small
            else ([a, 0, 0], a + 22 * U)
        )
        rates.append((P, d, U))
    for j, (t, rate, panel) in enumerate(
        zip(grid, rates, sweep(exe, 2, rates), strict=True)
    ):
        P, d, U = rate
        direct = Triple(P, d, U, True) if j % 251 == 0 or j + 1 == len(grid) else None
        for i, reset in pairs:
            vals = panel[i, reset]
            h, r, l, s = vals
            assert h >= max(l, r) and s <= min(l, r)
            if direct:
                assert vals == direct.solve((i, 1, 1), reset)
            points[i, reset].append((t, [Q(v, U) for v in vals]))
        if direct:
            direct.layer.cache_clear()
            direct.one.cache_clear()
    return {
        "size": len(grid),
        "bounds": bounds,
        "curves": [
            [i, int(r), intervals(y), reduce_curve(y)] for (i, r), y in points.items()
        ],
    }


def checks():
    rows = []
    for k, (order, expect) in enumerate(
        [((2, 1, 0), [622, 622, 622, 621]), ((1, 1, 0), [1116, 1109, 1109, 1109])]
    ):
        P, d, U = list(tariffs())[k]
        for a in (True, False):
            T = Triple(P, d, U, a)
            for o in (order, order[::-1], (order[0], 1, 1)):
                v = T.solve(o)
                if a and o == order:
                    assert v == expect
                rows.append([k, int(a), o, v, T.solve(o, True)])
    return rows


def run(times, inputs):
    with evaluator() as exe:
        low = curve(True, exe)
        high = curve(False, exe)
    return {
        "prices": certify(),
        "contest": duel(18),
        "sharp": [witness(i) for i in range(1, 5)],
        "old": checks(),
        "low": low,
        "high": high,
    }
