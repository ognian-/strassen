"""Two-dimensional puncture kernels. Require nonvanishing homogeneous resultants."""

from collections import Counter
from functools import cache
from itertools import combinations

from .fox import extra, f, kernel, project


@cache
def forms(p):
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    out = []
    for i, j in combinations(range(3), 2):
        T = list(map(list, zip(*(planes[i] + planes[j]))))
        den, B = f.x.x.eliminate(T, list(range(6)))
        assert den % p
        out.append(
            [
                [
                    [
                        (x[u - 1] * y[v - 1] + x[v - 1] * y[u - 1]) % p
                        for u, v in f.x.f.MONOMIALS
                    ]
                    for a, x in enumerate(H)
                    for y in H[a:]
                ]
                for H in (B[:3], B[3:])
            ]
        )
    return out


def basis(rows, p):
    piv = {}
    for v in rows:
        v = [x % p for x in v]
        for j, y in enumerate(v):
            z = v[j]
            if not z:
                continue
            if j in piv:
                v = [(a - z * b) % p for a, b in zip(v, piv[j])]
            else:
                inv = pow(z, -1, p)
                piv[j] = [a * inv % p for a in v]
                break
    out = []
    for j in set(range(21)) - piv.keys():
        q = [int(k == j) for k in range(21)]
        for i in sorted(piv, reverse=True):
            q[i] = -sum(a * b for a, b in zip(q, piv[i])) % p
        out.append(q)
    return out


def det(v):
    a, b, c, d, e, h = v
    return a * d * h + 2 * b * c * e - a * e * e - d * c * c - h * b * b


def check(rows, p, defect=0):
    A = basis(rows, p)
    if len(A) != 2:
        return 0
    for blocks in forms(p):
        equations = []
        for T in blocks:
            a, b = [[sum(x * y for x, y in zip(row, q)) % p for row in T] for q in A]
            # A same-plane difference vanishes on the complementary projection.
            if f.x.old.f.rank([a, b], p) != 2:
                return 1
            r, t = det(a), det(b)
            u = det([x + y for x, y in zip(a, b)])
            v = det([x - y for x, y in zip(a, b)])
            z = [r, (u - v) // 2 - t, (u + v) // 2 - r, t]
            equations.extend([[0] * i + z + [0] * (2 - i) for i in range(3)])
        if f.x.old.f.rank(equations, p) != 6 - defect:
            return 2
    return 3


def audit(edges):
    M = f.bank() + extra(edges)
    stats = Counter()
    left = []
    for cut in combinations(range(len(M)), 4):
        rows = [r for i, r in enumerate(M) if i not in cut]
        for p in (1009, 1000003):
            r = check(rows, p)
            if r == 3:
                break
        stats[sum(i < 18 for i in cut), p, r] += 1
        if r != 3:
            left.append([cut, r])
    return dict(rows=edges, hist=sorted(stats.items()), open=left)


def run(times, inputs):
    panel = audit([(15, 6, 1), (6, 0, 1), (0, 16, 1), (11, 3, 1), (3, 2, 1)])

    bank = f.bank() + extra(panel["rows"])
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    exceptions = []
    for cut, r in panel.pop("open"):
        rows = [z for i, z in enumerate(bank) if i not in cut]
        assert r == 2
        n, q = kernel(rows + [[1] + [0] * 20])
        assert n == 1 and all(
            a == b and z > 0 for (a, b), z in zip(f.x.f.MONOMIALS, q) if z
        )
        rank = sum(bool(z) for z in q)
        assert rank in [1, 2]
        proof = project(q, planes)
        assert check(rows, 1000003, 3 - rank) == 3
        exceptions.append([cut, q, proof])
    panel["deflated"] = exceptions
    return panel
