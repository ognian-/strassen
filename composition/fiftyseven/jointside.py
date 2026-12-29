"""Return the marked seven-scalar partition to all three row pairs."""

from itertools import combinations

from ..fortyseven.common import get
from ._magnitudes import scalar_test
from ._singlecell import Exceptions, c, sign
from .readbackpairs import check, complement

REQUIRES = ("lastaxis",)


def more(B, p, T, L, nz):
    if not p:
        return "free"
    x, z = B
    a, b = p
    G = dict(T)
    G[B] = (a, b, [b * complement(Y, q, x) - a * complement(Y, q, z) for Y, q in L])
    g, f, m, u = [], [], [], []
    # Scale each row by the same nonzero factor as its own weight sum.
    for (x, z), (a, b, C) in G.items():
        g.append([a * sign(x, y) + b * sign(z, y) for y in range(16)])
        f.append([b * sign(x, y) - a * sign(z, y) for y in range(16)])
        m.append(a + b)
        u.append(C[0])
    h = next((i for i in range(3) if nz(u[i])), 0)
    V = [
        [m[h] * v - m[i] * r for r, v in zip(g[h], g[i], strict=True)]
        for i in range(3)
        if i != h
    ]
    F = [
        [u[h] * v - u[i] * r for r, v in zip(f[h], f[i], strict=True)]
        for i in range(3)
        if i != h
    ]
    available = sorted(set(range(1, 16)) - {y for Y, q in L for y in Y})
    pairs = [Y for Y in combinations(available, 2) if scalar_test(Y, V, F, g[h], nz)]
    if pairs:
        return pairs
    triples = [Y for Y in combinations(available, 3) if scalar_test(Y, V, F, g[h], nz)]
    return [v for v in combinations(triples, 3) if len(set(sum(v, ()))) == 9]


def run(times, inputs):
    result = []
    for r in get("lastaxis", inputs):
        if not r["generic"] and not r["points"]:
            continue
        A = r["A"]
        assert len(A) == 2 and r["kind"] == "unit"
        e = Exceptions()
        family = check(A, c, e, more)
        points = []
        for x in sorted(e.special):
            u = check(A, x, bool, more)
            if u:
                points.append((x, u))
        result.append(
            {"A": A, "generic": family, "checked": sorted(e.special), "points": points}
        )
    return result
