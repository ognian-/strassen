"""Independent enumeration on five pairs per side and a column singleton."""

from functools import cache
from itertools import permutations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import sympy as sp


def ordered(P=(0, 1), k=2):
    if len(P) == 10:
        yield P
        return
    for v in range(k + (k < 16)):
        if v not in P:
            yield from ordered((*P, v), k * 2 if v == k else k)


def reduce(P):
    S = set()
    G = []
    for order in permutations(zip(P[::2], P[1::2])):
        for flip in range(32):
            basis = []
            v = [0]
            elements = []
            start = order[0][flip & 1]
            for j, h in enumerate(order):
                for i in (1, 0) if flip >> j & 1 else (0, 1):
                    z = h[i] ^ start
                    if z not in v:
                        basis.append(z)
                        v.extend([z ^ i for i in v])
                    elements.append(v.index(z))
            q = tuple(elements)
            S.add(q)
            if q == P:
                G.append(
                    tuple(
                        sum(((x & h).bit_count() % 2) << j for j, h in enumerate(basis))
                        for x in range(16)
                    )
                )
    assert len(S) * len(G) == 3840
    return S, G


def orbits():
    V = set(ordered())
    assert len(V) == 90090
    while V:
        P = min(V)
        S, G = reduce(P)
        assert S <= V
        V.difference_update(S)
        yield P, len(S), G


def remap(g, V):
    return tuple(
        sorted(min(g[x // 16], g[x % 16]) * 16 + max(g[x // 16], g[x % 16]) for x in V)
    )


T = sp.symbols("a b c d e")


@cache
def readings(P):
    return [
        tuple(
            (-1) ** ((u & y).bit_count())
            * (t if ((u ^ v) & y).bit_count() % 2 else sp.Integer(1))
            for (u, v), t in zip(zip(P[::2], P[1::2]), T)
        )
        for y in range(16)
    ]


def cells(v, w):
    for i in range(1, len(v)):
        for j in range(1, i):
            yield (v[i] - v[0]) * (w[j] - w[0]) - (v[j] - v[0]) * (w[i] - w[0])


def check(P, Q):
    F = readings(P)
    E = []
    for p in Q:
        E.extend(cells(F[p // 16], F[p % 16]))
    G = sp.groebner(E, *T, domain=sp.QQ)
    if G.contains(sp.Integer(1)):
        return None
    p = G.polys[-1].as_expr()
    assert p.free_symbols == {T[-1]} and not sp.ground_roots(p, T[-1])
    return str(p)


def run(times, inputs):
    reps = list(orbits())
    with TemporaryDirectory() as d:
        exe = Path(d) / "one"
        check_output(
            ["g++", "-O3", "-std=c++20", Path(__file__).with_suffix(".cpp"), "-o", exe]
        )
        lines = check_output(
            [exe], input="\n".join(" ".join(map(str, P)) for P, s, g in reps), text=True
        )
    records = iter(lines.splitlines())
    ans = []
    for P, s, G in reps:
        branches, trials, count = map(int, next(records).split())
        V = {tuple(map(int, next(records).split())) for _ in range(count)}
        assert len(V) == count
        tests = []
        while V:
            q = min(V)
            U = {remap(g, q) for g in G}
            assert U <= V
            V.difference_update(U)
            tests.append([q, len(U), check(P, q)])
        ans.append([P, s, branches, trials, count, tests])
    assert next(records, None) is None
    return ans
