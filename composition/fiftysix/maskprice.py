"""Price a forced cut independently of the rest of the replacement graph."""

from collections import Counter
from functools import cache
from itertools import product

from ..fiftyfive.editsquare import roots
from ..fiftyfour._excess import Near, corridor, replay
from ..fiftythree._cut import preprocess, source, table, weight


def nested(A, B, u, v, k=None):
    @cache
    def rec(a, b, i):
        if a == 1 or i == k:
            return 1
        return sum(
            rec(c, d, i + 1) for x, c in A.nodes[a] for y, d in B.nodes[b] if not y & ~x
        )

    r = rec(u, v, 0)
    rec.cache_clear()
    return r


def build(w, p):
    h, G = corridor(w, p, 1)
    M = Near((h, G))
    low = Near((h - 1, G))
    low.front = [low.total]
    u = M.conv(low)
    v = u
    while (a := M.image(v)) != v:
        v = a
    return M, u, v, h - 1


def word(M, u, j):
    assert 0 <= j < M.sizes[u]
    q = []
    while u != 1:
        for x, v in M.nodes[u]:
            if j < M.sizes[v]:
                q.append(x)
                u = v
                break
            j -= M.sizes[v]
    return q


def suffix(M, u, n):
    V = {u}
    cuts = []
    for _ in range(n):
        U = {x for v in V for x, w in M.nodes[v]}
        cuts.append(U)
        V = {w for v in V for x, w in M.nodes[v]}
    return cuts, V


def one(x, y):
    idx = [j for j, (a, b) in enumerate(zip(x, y, strict=True)) if a != b]
    if not idx:
        return False
    i = idx[0]
    a = x[i] & ~y[i]
    b = y[i] & ~x[i]
    return (
        a.bit_count() == b.bit_count() == 1
        and idx == list(range(i, idx[-1] + 1))
        and all((x[t] & ~y[t], y[t] & ~x[t]) == (a, b) for t in idx)
    )


def split(M, u, v, h, p):
    # N = cuts 33 onward. Every suffix after cut 32 has the same left boundary.
    cuts, V = suffix(M, v, 33)
    assert all(len(q) == 1 for q in cuts[27:])
    fixed = next(iter(cuts[-1]))
    a, U = suffix(M, u, 33)
    assert len(U) == 1 and cuts[27:] == a[27:]
    z = U.pop()
    full = max(V, key=M.sizes.__getitem__)
    assert V == {z, full}
    tails = [word(M, full, j) for j in range(M.sizes[full])]
    W = weight(p)
    fees = [
        sum(W(y & ~x) for x, y in zip([fixed, *t[:-1]], t, strict=True)) for t in tails
    ]
    cheap = min(fees)
    low = {tuple(word(M, z, j)) for j in range(M.sizes[z])}
    assert low == {tuple(t) for c, t in zip(fees, tails, strict=True) if c == cheap}
    assert max(fees) == cheap + 1

    # From all optimal prefixes the same set of more costly tails is possible.
    @cache
    def check(i, j):
        if i == z:
            return j == full
        d = dict(M.nodes[j])
        return all(check(b, d[x]) for x, b in M.nodes[i])

    assert check(u, v)
    check.cache_clear()
    distances = []
    for j, c in enumerate(fees):
        if c != cheap:
            continue
        d = {j: 0}
        q = [j]
        for a in q:
            for b in range(len(tails)):
                if b not in d and one(tails[a], tails[b]):
                    d[b] = d[a] + 1
                    q.append(b)
        assert len(d) == len(tails)
        distances.append([j, [d[t] for t in range(len(tails))]])
    return {
        "fixed": fixed,
        "head_fee": h - cheap,
        "suffix_fee": cheap,
        "extras": [c - cheap for c in fees],
        "suffixes": [w[:7] for w in tails],
        "distances": distances,
    }


def prices(parts):
    hits = []
    for i, j in product(*(range(len(r["suffixes"])) for r in parts)):
        x, y = [r["suffixes"][k] for r, k in zip(parts, [i, j], strict=True)]
        if any(b & ~a for a, b in zip(x, y, strict=True)):
            continue
        v = [r["extras"][k] for r, k in zip(parts, [i, j], strict=True)]
        assert any(v)
        if sum(v) == 1:
            hits.append((v[1], i, j))
    payments = []
    for (a, x), (b, y) in product(*(r["distances"] for r in parts)):
        marker = int(bool(parts[1]["suffixes"][b][0] & 1 << 14))
        q = [min((x[i] + y[j], i, j) for z, i, j in hits if z == l) for l in range(2)]
        assert [c for c, *_ in q] == [1, 1 + marker]
        payments.append([a, b, marker, q])
    return sorted(Counter(v[0] for v in hits).items()), payments


def exact(M, u, v, w):
    """Intersection with optimal, or subtraction of optimal."""

    @cache
    def rec(a, b):
        if a == b:
            return 0 if w else a
        if not b:
            return a if w else 0
        T = dict(M.nodes[b])
        return M.record(
            tuple((x, i) for x, t in M.nodes[a] if (i := rec(t, T.get(x, 0))))
        )

    r = rec(u, v)
    rec.cache_clear()
    return r


def named(S, p, models, ranks):
    """Distances to nested endpoints paying exactly one on the prescribed side."""
    (A, X, _, _), (B, Y, _, _) = models
    (x, y) = start = [
        word(M, u, j) for (M, u, _, _), j in zip(models, ranks, strict=True)
    ]
    D = [roots(M, z, 0) for (M, *_), z in zip(models, start, strict=True)]
    ans = {}

    @cache
    def final(a, b):
        if a == 1:
            return ()
        for x, c in A.nodes[a]:
            for y, d in B.nodes[b]:
                if y & ~x:
                    continue
                if (q := final(c, d)) is not None:
                    return ((x, y), *q)
        return None

    t = 0
    while len(ans) < 2:
        t += 1
        for (M, *_), R in zip(models, D, strict=True):
            R.append(M.image(R[-1]))
        for side in range(2):
            if side in ans:
                continue
            for i in range(t + 1):
                ends = final(
                    exact(A, D[0][i], X, side == 0), exact(B, D[1][t - i], Y, side == 1)
                )
                if ends is None:
                    continue
                path = []
                for l, ((M, _, _, bill), r, src, dst, k) in enumerate(
                    zip(
                        models,
                        D,
                        start,
                        zip(*ends, strict=True),
                        (i, t - i),
                        strict=True,
                    )
                ):
                    M.front = r
                    steps = M.trail(k, dst)
                    end, fees = replay(S, l, p, bill, src, steps)
                    assert (
                        max(fees) <= 1
                        and fees[-1] == int(l == side)
                        and tuple(end) == dst
                    )
                    path.append([steps, fees])
                ans[side] = [t, path]
                break
        assert t < 2 or any(D[l][-1] != D[l][-2] for l in range(2)) or len(ans) == 2
    final.cache_clear()
    return {
        "ranks": ranks,
        "cut33": [x[33], y[33]],
        "distance": [ans[0][0], ans[1][0]],
        "paths": [ans[0][1], ans[1][1]],
    }


def trial(S, W, p, t, starts):
    models = [build(w, p) for w in W]
    (A, X, _, _), (B, Y, _, _) = models
    out = {
        "label": t,
        "bills": [m[-1] for m in models],
        "counts": [[M.sizes[u], M.sizes[v]] for M, u, v, _ in models],
        "independent": nested(A, B, X, Y),
    }
    if not out["independent"]:
        parts = [split(*m, p) for m in models]
        # All generated valid masks vanish from date 40 inclusive.
        assert all(n == 0 for n, _ in S[40:])
        q, values = prices(parts)
        n = nested(A, B, X, Y, 33)
        assert all(
            n * m == nested(A, B, X if j else models[0][2], models[1][2] if j else Y)
            for j, m in q
        )
        out.update({"prefixes": n, "tail_counts": q, "terms": parts, "prices": values})
    out["test"] = [named(S, p, models, j) for j in starts]
    return out


def run(times, inputs):
    S, P = next(source())[2:]
    W = [preprocess(table(S, l)) for l in range(2)]
    out = []
    for l, tests in [
        (0, []),
        (5, [(680, 2169), (680, 2168)]),
        (4, [(928, 3635), (622, 3635)]),
        (14, [(21, 2273), (266, 2273)]),
    ]:
        p = P[9].copy()
        if l:
            p[1 << l] += 1
        out.append(trial(S, W, p, l, tests))
    return out
