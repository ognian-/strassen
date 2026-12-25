"""Equal marks and no row singleton. Test a crossing triple against two pairs."""

from collections import Counter
from functools import cache
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import sympy as sp

from .contrasts import H
from .halves import Y, cmb


def configs(base, link):
    A, B = base
    V = []
    for y in Y:
        a = 1 if H(A, y) == H(B, y) else 2
        V.append(
            (
                1 if not y % 2 else 2,
                H(A, y) * (a if a == 1 else 2 * link if link else 3),
            )
        )
    E = []
    for i, j in cmb(range(14), 2):
        a, b = V[i]
        c, d = V[j]
        if (a == b) == (c == d) and (
            a == b or (a * d != b * c or sorted([a, abs(d)]) != sorted([abs(b), c]))
        ):
            E.append((i, j))

    @cache
    def rec(S):
        if not S:
            return ((),)
        i = min(S)
        return tuple(
            ((i, j), *T)
            for j in sorted(S - {i})
            if (i, j) in E
            for T in rec(S - {i, j})
        )

    M = rec(frozenset(range(14)))
    return V, E, M


def data(V, e, x, b, c, linked):
    # f-values i=a,b j=c,d. (d-c)*g_i+(a-b)*g_j =ad-bc
    y, z = (Y[k] for k in e)
    (A, B), (C, D) = (V[k] for k in e)
    if A == B:
        return [0] * 7
    g = [0] * 7

    def disp(u):
        return int(abs(u) == 2) if linked else abs(u) - 1

    def sg(u):
        return 1 if u > 0 else -1

    for i, j in [(D, y), (-C, y), (A, z), (-B, z)]:
        g[disp(i)] += sg(i) * H(x, j)
        g[4 + disp(i)] += sg(i) * (H(b, j) - H(c, j)) // 2
    for i, j in [(B, C), (-A, D)]:
        g[disp(i) + disp(j)] += sg(i) * sg(j)
    return g


def forced(A, linked):
    for r in A:
        a = tuple(j for j, k in enumerate(r) if k)
        if len(a) == 2 and sum(map(abs, r)) == 2:
            i, j = a
            if (i < 4) == (j < 4) and (linked or (i, j) != (0, 3)):
                return True
    return False


def poly(A, linked):
    v = (1, t, t * t, 0, w, t * w, 0) if linked else (1, t, s, t * s, w, t * w, s * w)
    return [sp.Add(*(a * b for a, b in zip(r, v) if a)) for r in A]


def valid(A, linked):
    b = sp.Symbol("b")
    g = t * w * (t * t - 1)
    if not linked:
        g *= s * (s * s - 1) * (t * t - s * s)
    E = poly(A, linked)
    G = sp.groebner(E + [1 - b * g], b, w, t, s)
    return not G.contains(sp.Integer(1))


t, s, w = sp.symbols("t s w")


def evaluate(exe, u, link):
    V, E, M = configs(u, link)
    if not M:
        return [u, link, 0]
    # The affine stabilizer of the two unordered pairs is transitive
    # on the four unused points. Orientations are covered by both link signs.
    x = min(set(range(8)) - {0, 1, *u})
    h = {e: i for i, e in enumerate(E)}
    lines = [f"{link} {len(M)} {len(E)} 7"]
    lines.extend(" ".join(str(h[e]) for e in m) for m in M)
    for d in range(1, 8):
        lines.extend(" ".join(map(str, data(V, e, x, 8, 8 + d, link))) for e in E)
    raw = check_output([exe], text=True, input="\n".join(lines)).splitlines()
    assert int(raw[0]) == len(raw) - 1
    counts = Counter()
    exceptions = []
    for line in raw[1:]:
        *arr, n = map(int, line.split())
        assert len(arr) == 49
        A = [arr[j : j + 7] for j in range(0, 49, 7) if any(arr[j : j + 7])]
        if forced(A, link):
            counts["ratio"] += n
        elif not valid(A, link):
            counts["ideal"] += n
        else:
            assert link
            G = sp.groebner(poly(A, link), w, t, domain=sp.QQ)
            sign = next(k for k in (-4, 4) if G.contains(t * t + k * t - 1))
            assert not sp.ground_roots(t * t + sign * t - 1, t)
            exceptions.append([A, n, sign])
            counts["irrational"] += n
    counts["zero"] = len(M) * 7 - sum(counts.values())
    return [u, link, len(M), len(raw) - 1, counts, exceptions]


def run(times, inputs):
    with TemporaryDirectory() as d:
        exe = Path(d) / "crossing"
        check_output(
            ["g++", "-std=c++20", "-O3", Path(__file__).with_suffix(".cpp"), "-o", exe]
        )
        return [
            evaluate(exe, u, linked) for u in ((2, 3), (2, 4)) for linked in (0, -1, 1)
        ]
