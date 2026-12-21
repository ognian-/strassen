"""Four paired readings. A degree-five test on the ternary kernel."""

from collections import Counter
from functools import cache
from itertools import combinations

from .common import old
from .fox import kernel, project
from .pencil import basis, extra, f, forms


@cache
def mixed(p):
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    result = []
    for i, j in combinations(range(3), 2):
        T = list(map(list, zip(*(planes[i] + planes[j]))))
        den, B = f.x.x.eliminate(T, list(range(6)))
        assert den % p
        result.append(
            [
                [
                    (x[u - 1] * y[v - 1] + x[v - 1] * y[u - 1]) % p
                    for u, v in f.x.f.MONOMIALS
                ]
                for x in B[:3]
                for y in B[3:]
            ]
        )
    return result


def adj(t, p):
    a, b, c, d, e, h = t
    u, v, w, r, s, j = (
        x % p
        for x in (
            d * h - e * e,
            c * e - b * h,
            b * e - c * d,
            a * h - c * c,
            b * c - a * e,
            a * d - b * b,
        )
    )
    return (a * u + b * v + c * w) % p, [(u, v, w), (v, r, s), (w, s, j)]


def check(rows, p):
    V = basis(rows, p)
    rank = f.x.old.f.rank
    if len(V) != 3:
        return [-len(V)]
    result = []
    for (a, b), c in zip(forms(p), mixed(p)):
        M = [[sum(x * y for x, y in zip(row, q)) % p for row in a + b + c] for q in V]
        if any(rank([r[i : i + 6] for r in M], p) < 3 for i in [0, 6]):
            return [-1]
        grid = []
        for x in range(6):
            for y in range(6 - x):
                t = [(x * i + y * j + k) % p for i, j, k in zip(*M)]
                l, A = adj(t[:6], p)
                r, B = adj(t[6:12], p)
                C = t[12:]
                e = [u * v % p for u in (l, r) for v in (1, x, y, x * x, x * y, y * y)]
                for i, j, k in A:
                    d, h, g = [
                        (i * C[m] + j * C[3 + m] + k * C[6 + m]) % p for m in range(3)
                    ]
                    e.extend((d * u + h * v + g * w) % p for u, v, w in B)
                grid.append(e)
        result.append(rank(grid, p))
    return result


def run(times, inputs):
    edges = [(15, 3, 1), (0, 2, 1), (0, 11, 1), (6, 16, 1)]
    for g, n, w in old("repairs")["proofs"]:
        assert sum(a in g or b in g for a, b, s in edges) >= n
    bank = f.bank() + extra(edges)
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    # In the concatenated basis, the two positive witnesses must
    # occupy the first and second marked planes respectively.
    table = list(map(list, zip(*(planes[0] + planes[1]))))
    den, inverse = f.x.x.eliminate(table, list(range(6)))
    assert den and f.x.old.comb(inverse, table) == [
        [den * int(a == b) for b in range(6)] for a in range(6)
    ]
    singleton = []
    for g, n, proof in old("repairs")["proofs"]:
        if len(g) != 1:
            continue
        k, v, ls, u, y, w, z = proof
        assert min(u + y + w + z) > 0
        assert all(not f.x.x.dot(row, u) for row in inverse[3:])
        assert all(not f.x.x.dot(row, w) for row in inverse[:3])
        q = [
            sum(u[i] * y[j] - w[i] * z[j] for i, j in {(a - 1, b - 1), (b - 1, a - 1)})
            for a, b in f.x.f.MONOMIALS
        ]
        assert [i for i, t in enumerate(q) if t] == g
        assert [i for i, row in enumerate(f.bank()) if f.x.x.dot(row, q)] == ls and len(
            ls
        ) < 5
        singleton.append(g[0])
    assert len(set(singleton)) == 7
    stats = Counter()
    left = []
    for cut in combinations(range(len(bank)), 4):
        rows = [r for i, r in enumerate(bank) if i not in cut]
        v = check(rows, 1000003)
        stats[tuple(v)] += 1
        if min(v) < 21:
            n, q = kernel(rows + [[int(j == i) for j in range(21)] for i in [0, 1]])
            assert n == 1 and all(
                a == b and z > 0 for (a, b), z in zip(f.x.f.MONOMIALS, q) if z
            )
            d = sum(bool(z) for z in q)
            assert d in (1, 2) and v == [21 - (3 - d) ** 2] * 3
            left.append([cut, v, q, project(q, planes)])
    return dict(
        rows=edges, hist=sorted(stats.items()), deflated=left, mandatory=singleton
    )
