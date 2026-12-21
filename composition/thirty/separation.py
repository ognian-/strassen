"""Every four-row deletion of the two sharp eight-coordinate repairs."""

import json
from collections import Counter
from itertools import combinations

from .repairs import f, null


def project(q, planes):
    # Twice the symmetric matrix of the residual quadratic.
    M = [[0] * 6 for _ in range(6)]
    for (a, b), c in zip(f.x.f.MONOMIALS, q, strict=True):
        M[a - 1][b - 1] += c
        M[b - 1][a - 1] += c
    proof = []
    for i, j in combinations(range(3), 2):
        T = list(map(list, zip(*(planes[i] + planes[j]))))
        den, B = f.x.x.eliminate(T, list(range(6)))
        mul = f.x.old.comb
        assert mul(B, T) == [[den * int(a == b) for b in range(6)] for a in range(6)]

        def witness(P, plane):
            A = mul(mul(P, M), list(zip(*P)))
            assert any(any(row) for row in A)
            if f.x.old.f.rank(A, 1009) == 3:
                return [3]
            for a, b in combinations(range(3), 2):
                if A[a][a] * A[b][b] > A[a][b] ** 2:
                    return [2, a, b]
            # A rational rank-one symmetric matrix has one possible
            # projective factor. A mixed-sign lift misses the closed cone.
            v = next(r for r in A if any(r))
            k = next(a for a, x in enumerate(v) if x)
            if all(row[a] * v[k] == v[a] * row[k] for row in A for a in range(3)):
                ray = f.x.old.mv(v, plane)
                if min(ray) < 0 < max(ray):
                    return [1, ray.index(min(ray)), ray.index(max(ray))]
            return []

        left, right = witness(B[:3], planes[i]), witness(B[3:], planes[j])
        assert left or right, (i, j, q)
        proof.append([i, j, left, right])
    return proof


def run(times, inputs):
    panel = json.loads((inputs / "repairs.json").read_text())
    bank = f.bank()
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    result = []
    rays = {}
    for copies in panel["examples"]:
        extra = [i for i, n in enumerate(copies) for _ in range(n)]
        assert len(extra) == 8
        counts = Counter()
        exceptions = []
        for erased in combinations(range(26), 4):
            observed = {j for i, j in enumerate(extra, 18) if i not in erased}
            hidden = [j for j in range(21) if j not in observed]
            mat = [
                [v[j] for j in hidden] for i, v in enumerate(bank) if i not in erased
            ]
            missing = len(hidden) - f.x.old.f.rank(mat, 1009)
            counts[sum(i < 18 for i in erased), missing] += 1
            if not missing:
                continue
            assert missing == 1, (erased, missing)
            x = null(mat, len(hidden))
            if x is None:
                exceptions.append([erased, -1])
                continue
            if next(a for a in x if a) < 0:
                x = [-a for a in x]
            q = tuple(x[hidden.index(j)] if j in hidden else 0 for j in range(21))
            if q not in rays:
                rays[q] = project(q, planes)
            exceptions.append([erased, list(rays).index(q)])
        assert sum(counts.values()) == 14950
        result.append(
            dict(extra=extra, counts=sorted(counts.items()), exceptions=exceptions)
        )
    return dict(repairs=result, rays=list(rays.items()))
