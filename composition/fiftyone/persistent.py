"""Surviving exchanges on all merge paths. F2 factors use row-major bits."""

from itertools import product

from ..fifty.growth import best, check, children, indices, profile, restrict
from ..fifty.matrix import bill
from ..fifty.minors import routes
from .common import old

SH = (4, 3, 4)
cuts = [None, (4, 4), (8, 8)]


def host():
    return tuple(map(tuple, old("coupling")["stacks"][1][2][0][5]))


def cut(c, T, d):
    return restrict(c, T, d, cuts[d])


def orbit(T):
    q = [T]
    seen = {T}
    used = set()
    for t in q:
        for (i, j), v in children(t):
            used.update([t[i], t[j]])
            if v not in seen:
                seen.add(v)
                q.append(v)
    return q, used


def audit(T):
    keep = set(range(len(T)))
    ledger = []
    seen = set()

    def visit(c, t, path):
        q, used = orbit(t)
        for i in list(keep):
            x, u = SH, (T[i],)
            for d in path:
                x, u = cut(x, u, d)
            if not u or u[0] in used:
                keep.remove(i)
        for s in q:
            if (c, s) not in seen:
                seen.add((c, s))
                assert profile(c, s) == [[len(s)]] * 3
                check(c, s)
        ledger.append([path, len(t), len(q), len(used), min(map(len, q))])
        return q

    visit(SH, T, [])
    for d in (1, 2):
        c, t = cut(SH, T, d)
        for u in visit(c, t, [d]):
            visit(*cut(c, u, 3 - d), [d, 3 - d])
    return {"pivots": sorted(keep), "counts": ledger, "states": len(seen)}


def join(sh, blocks, pivot, path=False):
    r, k, h = sh
    n = len(blocks)
    L = []
    for i, T in enumerate(blocks):
        assert T.count(pivot) == 1
        L.append(
            [
                (
                    a << (i * r * k),
                    b,
                    sum(1 << (j % r + r * i + r * n * (j // r)) for j in indices(c)),
                )
                for a, b, c in (pivot, *(u for u in T if u != pivot))
            ]
        )
    for i in range(0, n, 2 if path else n):
        x, y, z = L[i][0]
        for j in [j for j in (i - 1, i + 1) if 0 <= j < n] if path else range(1, n):
            a, b, c = L[j][0]
            L[j][0] = (a ^ x, b, c)
            z ^= c
        L[i][0] = (x, y, z)
    return (r * n, k, h), tuple(sorted(t for v in L for t in v))


def run(times, inputs):
    T = host()
    a = audit(T)
    pivot = T[16]
    assert 16 in a["pivots"]
    c, W, groups = routes(SH, T, 1, 2, *cuts[1:])
    _, (p,) = cut(*cut(SH, (pivot,), 1), 2)
    prices = []
    for n in (1, 2, 3, 8):
        sh, S = join(SH, [T] * n, pivot)
        stages = []
        for d in (0, 1, 2):
            R, V = (sh, S) if not d else cut(sh, S, d)
            check(R, V)
            assert profile(R, V) == [[len(V)]] * 3
            states = best(V) if n <= 3 else []
            for v in states:
                assert profile(R, v) == [[len(v)]] * 3
            stages.append([len(V), len(states), sorted(set(map(len, states)))])
        for G in groups:
            R, V = join(c, [min(G)] * n, p)
            check(R, V)
            assert profile(R, V) == [[len(V)]] * 3 and not list(children(V))
        prices.append([n, stages])
    peak = []
    for g in groups:
        rows = []
        for v in sorted(g):
            q = [bill(tuple(sorted(t[2] for t in v)), k) for k in (1, 2)]
            rows.append([len(v), q])
        peak.append(rows)
    sh, S = join(SH, [T, T], pivot)
    c2, W2, g2 = routes(sh, S, 1, 2, *cuts[1:])
    assert (c2, W2) == join(c, [W, W], p)
    for G, H in zip(groups, g2):
        assert set(H) == {join(c, v, p)[1] for v in product(G, repeat=2)}
    return dict(
        **a,
        join=prices,
        one=peak,
        two=[[len(g), len(min(g))] for g in g2],
        pivot=pivot,
        end=p,
    )
