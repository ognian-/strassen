"""Additional necessary tariffs from exact positive star collisions."""

import json
from itertools import combinations
from math import gcd

from ..twentyeight import fox as f
from .cones import lift


def null(rows, n):
    # Return one integer circuit on a subset of the selected columns.
    A = [list(v) for v in rows]
    J = []
    for j in range(n):
        k = next((i for i in range(len(J), len(A)) if A[i][j]), None)
        if k is None:
            continue
        A[len(J)], A[k] = A[k], A[len(J)]
        row = A[len(J)]
        for i, v in enumerate(A):
            if i == len(J) or not v[j]:
                continue
            u = [row[j] * x - y * v[j] for x, y in zip(v, row)]
            d = gcd(*u) or 1
            A[i] = [x // d for x in u]
        J.append(j)
    if len(J) == n:
        return None
    h = next(j for j in range(n) if j not in J)
    x = [int(j == h) for j in range(n)]
    for i, j in enumerate(J):
        x = [v * A[i][j] for v in x]
        x[j] = -A[i][h] * x[h] // A[i][j]
    g = gcd(*x)
    x = [v // g for v in x]
    assert all(not sum(a * b for a, b in zip(row, x)) for row in rows)
    return x


def run(times, inputs):
    panel = json.loads((inputs / "cones.json").read_text())
    bank = f.bank()
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    # Old two-position failure. Reconstruct the positive conjugate.
    pair = f.projections(planes[0], planes[1], (0, 1), bank)
    assert any("positive" in t for t in pair["real"])
    assert [i for i, x in enumerate(pair["form"]) if x] == [0, 15]
    req = {(0, 15): [3, None]}

    def demand(k, cols, keep):
        x = null([[bank[i][j] for j in cols] for i in keep], len(cols))
        if not x:
            return
        g = tuple(j for j, h in zip(cols, x) if h)
        if len(keep) == 14 and len(g) < len(cols):
            for j in g:
                demand(k, tuple(t for t in cols if t != j), keep)
        v = [0] * 6
        q = [0] * 21
        for j, h in zip(cols, x):
            i, r = f.x.f.MONOMIALS[j]
            v[i + r - 2 - k] = h
            q[j] = h
        ls = [i for i, row in enumerate(bank) if f.x.x.dot(row, q)]
        if g not in req or req[g][0] < 5 - len(ls):
            req[g] = [5 - len(ls), [k, v, ls]]

    for k in range(6):
        if not lift(planes[0], planes[1], k, k):
            continue
        cols = tuple(j for j, h in enumerate(f.x.f.MONOMIALS) if k + 1 in h)
        for keep in combinations(range(18), 14):
            demand(k, cols, keep)
    for a, b, g, j, v in panel["examples"]:
        assert req[j,][0] >= 5 - len(g)
    minimal = [
        (g, n, w)
        for g, (n, w) in req.items()
        if not any(set(h) < set(g) and t >= n for h, (t, _) in req.items())
    ]
    proofs = []
    for g, n, record in sorted(minimal):
        if record:
            k, v, ls = record
            u, _, w, _, _ = lift(planes[0], planes[1], k, k)
            den, B = f.x.x.eliminate(
                list(map(list, zip(*(planes[0] + planes[1])))), list(range(6))
            )
            t = 1 if f.x.old.mv([r[k] for r in B[:3]], planes[0])[0] > 0 else -1
            h = 1 if f.x.old.mv([r[k] for r in B[3:]], planes[1])[0] > 0 else -1
            c = 1 + max(map(abs, v))
            y = [a * t + c * b for a, b in zip(v, w)]
            z = [-a * h + c * b for a, b in zip(v, u)]
            assert min(y + z) > 0
            d = [
                sum(
                    u[i] * y[j] - w[i] * z[j]
                    for i, j in {(a - 1, b - 1), (b - 1, a - 1)}
                )
                for a, b in f.x.f.MONOMIALS
            ]
            assert [i for i, a in enumerate(d) if a] == list(g)
            assert [i for i, row in enumerate(bank) if f.x.x.dot(row, d)] == ls
            record = record + [u, y, w, z]
        proofs.append([g, n, record])
    front = {(0,) * 21}
    for g, n, w in sorted(minimal, key=lambda r: len(r[0])):
        new = set()
        for v in front:
            dif = max(0, n - sum(v[j] for j in g))
            from itertools import combinations_with_replacement

            for z in combinations_with_replacement(g, dif):
                new.add(tuple(a + z.count(j) for j, a in enumerate(v)))
        front = new
    size = min(map(sum, front))
    return dict(
        bound=size, examples=sorted(v for v in front if sum(v) == size), proofs=proofs
    )
