"""Close residual Fox cuts. Separate two projected factors of a difference of squares."""

import json

from .net import Counter, check, combinations, extra, f, kernel, project


def split(a, b):
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    T = list(map(list, zip(*(planes[0] + planes[1]))))
    d, B = f.x.x.eliminate(T, list(range(6)))

    def side(k, s):
        return f.x.old.mv([v[a] + s * v[b] for v in B[3 * k : 3 * k + 3]], planes[k])

    u = side(0, 1)
    # (u+w)*L = u*L - w*(-L).
    w = side(1, 1)
    L = [d * ((i == a) - (i == b)) for i in range(6)]
    assert [x + y for x, y in zip(u, w)] == [d * int(i in (a, b)) for i in range(6)]

    def positive(q, h):
        if max(q) < 0:
            q, h = [-x for x in q], [-x for x in h]
        assert min(q) > 0
        return q, h

    u, y = positive(u, L)
    w, z = positive(w, [-x for x in L])
    s = max([0, *[1 - v // x for v, x in zip(y + z, w + u)]])
    y = [v + s * x for v, x in zip(y, w)]
    z = [v + s * x for v, x in zip(z, u)]
    assert min(y + z) > 0
    q = [
        sum(u[i] * y[j] - w[i] * z[j] for i, j in {(k - 1, l - 1), (l - 1, k - 1)})
        for k, l in f.x.f.MONOMIALS
    ]
    assert q == [
        d * d * ((i == j == a + 1) - (i == j == b + 1)) for i, j in f.x.f.MONOMIALS
    ]
    return [u, y, w, z, q]


def finish(r):
    edges = r["rows"]
    bank = f.bank() + extra(edges)
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    for h in [(0, 1), (1, 3)]:
        proof = split(*h)
        support = [i for i, row in enumerate(bank) if f.x.x.dot(row, proof[-1])]
        if len(support) <= 4:
            assert r["open"]
            return [edges, False, support, h]
    if not r["open"]:
        return [edges, True]
    hist = Counter()
    left = []
    for cut in combinations(range(len(bank)), 4):
        rows = [v for j, v in enumerate(bank) if j not in cut]
        v = check(rows, 1000033)
        hist[tuple(v)] += 1
        if min(v) == 21:
            continue
        for i, j in combinations(range(21), 2):
            n, q = kernel(rows + [[int(t == k) for t in range(21)] for k in (i, j)])
            if q and all(
                a == b and z > 0 for (a, b), z in zip(f.x.f.MONOMIALS, q) if z
            ):
                break
        else:
            return [edges, None, cut, v]
        d = sum(bool(z) for z in q)
        assert d in (1, 2) and v == [21 - (3 - d) ** 2] * 3
        left.append([cut, v, q, project(q, planes)])
    return [edges, True, sorted(hist.items()), left]


def run(times, inputs):
    panel = json.loads((inputs / "net.json").read_text())
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(4) as pool:
        out = list(pool.map(finish, panel["proofs"]))
    return dict(designs=out, witness=[split(a, b) for a, b in [(0, 1), (1, 3)]])
