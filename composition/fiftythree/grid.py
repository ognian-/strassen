"""Two independent row pairs in the presence of a row singleton."""

from itertools import combinations, permutations

import sympy as sp

from .moments import I, dot, nonzero, outputs, sys


def eq(x):
    return (-1, (-1) ** (x & 1), (-1) ** (x >> 1 & 1))


def grid(hit):
    T = I[:9].reshape((3, 3, 18))
    base = list(dot(eq(0), T)) if hit else []
    out = ["16 8 9 3000", " ".join(map(str, range(16))), sys(base), nonzero([])]
    for x, y in combinations(range(16), 2):
        u, v = eq(x), eq(y)
        w, z = eq(x >> 2), eq(y >> 2)
        if (
            w == z
            or (hit and (x % 4 == 0) != (y % 4 == 0))
            or (u == v and not (hit and x % 4 == 0))
        ):
            out.append("0")
            continue
        M = [dot(z, dot(u, T)) - dot(w, dot(v, T))]
        out.extend(["1", sys(M), nonzero([])])
    return "\n".join(out) + "\n"


def orbits(pool):
    G = []
    for p in permutations(range(4)):
        if p[0] // 2 != p[1] // 2:
            continue
        f = [sum(((t >> i) & 1) << j for j, i in enumerate(p)) for t in range(16)]
        for x in range(16):
            G.append(tuple(t ^ x for t in f))
    remaining = {tuple(sorted(t[2])) for t in pool}
    while remaining:
        group = min(remaining)
        translated = set()
        for g in G:
            ids = [sorted((g[j // 16], g[j % 16])) for j in group]
            translated.add(tuple(sorted(16 * x + y for x, y in ids)))
        assert translated <= remaining
        remaining -= translated
        yield group, len(translated)


def nonlinear(match):
    a, b, c, d = sp.symbols("a b c d")
    E = []
    nonzero = [a, b, c, d]

    def readings(x):
        return dot(eq(x), (1, a, b)), dot(eq(x >> 2), (1, c, d))

    for k in match:
        i, j = divmod(k, 16)
        u, v = readings(i)
        w, t = readings(j)
        E.append(u * t - v * w)
        nonzero.extend([u, v, w, t, u - w, v - t])
    M = sp.groebner(E, a, b, c, d, order="grevlex", domain=sp.QQ)
    killed = [i for i, v in enumerate(nonzero) if M.reduce(sp.expand(v))[1] == 0]
    assert killed
    return killed


def run(times, inputs):
    (L, pool), (M, R) = outputs((grid(False), grid(True)))
    assert not R
    data = [[v, k, nonlinear(v)] for v, k in orbits(pool)]
    return {"noHit": L, "hit": M, "orbits": data}
