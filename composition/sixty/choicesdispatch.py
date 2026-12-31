"""Price every alternating release chain at cap 1017."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..fiftyeight.choicesrepair import route
from ..fiftyseven.choicesalarms import Verify, corners, legal, past
from .choicesbase import emit


def shape(a, relax=False):
    """Core count, first and second leaf counts, neutral edits and gain."""
    m = 5 if a == "B" else 6
    pts = (
        (m, 1, 2)
        if a == "M" or (a == "G" and relax)
        else (m, 2, 2)
        if a == "G"
        else (5, 4, 0)
    )

    def val(c):
        k, u, v = c
        if k != m:
            return 0, (0, 0, 0)
        mo = int(a == "G" and relax)
        if a == "B":
            e = 1 + u
        else:
            e = 1 + u + mo + v + int(v == 2)
        return e, (e, 1, 1 + int(v == 2))

    return pts, 0 if relax else (5 if a == "G" else 4), val


def phase(a, b, flag):
    u, r, f = shape(a, flag != "e")
    v, t, g = shape(b, flag != "s")

    @cache
    def visit(x, y):
        e, z = f(x)
        l, j = g(y)
        slack = e + l - 5
        if slack < 0:
            return [10**5] * 2
        cost = (
            12
            + 6 * (slack < 3)
            + 2 * (slack < 1)
            + sum(k for k, o in zip(x + y, z + j, strict=True) if o > slack)
        )
        names = []
        if flag != "s":
            for i in range(3):
                if x[i]:
                    names.append(visit(tuple(x[m] - int(m == i) for m in range(3)), y))
        if flag != "e":
            for i in range(3):
                if y[i] < v[i]:
                    names.append(visit(x, tuple(y[m] + int(m == i) for m in range(3))))
        no = min((p[0] for p in names), default=0)
        yes = min((p[1] for p in names), default=100000)
        return cost + no, cost + min(yes, (r + t) * cost + no)

    ans = visit(u, v if flag == "e" else (0, 0, 0))[1]
    visit.cache_clear()
    return ans


def middle(a):
    u, t, f = shape(a)
    rows = []
    for x in product(*(range(v + 1) for v in u)):
        for y in product(*(range(v + 1) for v in u)):
            e, z = f(x)
            l, j = f(y)
            s = e + l - 5
            if s < 0:
                continue
            A = sum(k for k, o in zip(x, z, strict=True) if o > s)
            rows.append((x + y, s, A, tuple(o > s for o in j)))
    rows.sort(key=lambda t: sum(t[0][:3]) - sum(t[0][3:]), reverse=True)
    ids = {r[0]: i for i, r in enumerate(rows)}
    allrows = []
    for r, s, A, j in rows:
        L = []
        for i, k in enumerate(r):
            new = list(r)
            new[i] += 1 if i < 3 else -1
            prev = ids.get(tuple(new))
            if prev is not None:
                L.append((prev, i))
        allrows.append((r[3:], s, A, j, L))
    return allrows, 2 * t


def lower(S, a, resets):
    (rows, n) = S
    c, r, t, q, z = resets
    f = []
    w = []
    for (k, y, b), s, A, (i, j, l), pred in rows:
        C = 12 + (6 if s < 3 else 6 - c) + (2 if s == 0 else 2 - z if a == "B" else 0)
        B = (
            (k if i else max(0, k - r))
            + (y if j else (0 if a == "G" else max(0, y - t)))
            + (b if l else max(0, b - q))
        )
        fee = C + A + B

        def extend(p, fee=fee, s=s):
            h, g, u, v, m = p
            return h + fee, max(g, fee), u + (s == 0), v, m

        bb = min(((*f[d][:3], d, e) for d, e in pred), default=(0, 0, 0, -1, None))
        f.append(extend(bb))
        pp = min(
            ((*w[d][:3], d, e) for d, e in pred), default=(100000, 1000, 0, -1, None)
        )
        new = min(extend(pp), (f[-1][0] + n * fee, *f[-1][1:3], -1, 6))
        w.append(new)
    path = []
    table = w
    h = len(w) - 1
    while h >= 0:
        d, e = table[h][3:]
        if e == 6:
            table = f
            path.extend([6] * n)
        else:
            if e is not None:
                path.append(e)
            h = d
    return w[-1][:3], path[::-1]


def arm(S, t):
    T = [l for d, l, u in S.terms if d == {t}]
    addr = [k for k in range(len(S.all)) if S.splits[t] >> k & 1]
    items = [
        [k for k in addr if sum((l >> k) & 1 for l in T) == q]
        for q in (len(T), 1, 2, 0)
    ]
    assert sum(map(len, items)) == len(addr)
    a = "G" if len(T) == 6 else "B" if len(addr) == 13 else "M"
    assert list(map(len, items)) == [*(shape(a)[0]), (6 if a == "M" else shape(a)[1])]
    for k, j in product(*(range(n + 1) for n in shape(a)[0][1:])):
        for left in combinations(items[1], k):
            for right in combinations(items[2], j):
                bits = sum(1 << l for l in (*items[0], *left, *right))
                n = sum(bits & l == l for l in T)
                assert n == shape(a)[2]((len(items[0]), k, j))[0]
    return a, items


def plans(S, G, U, X, Z):
    out = []
    for a in ("G", "B"):
        K = next(t for t in X - U if G[t][0] == a)
        J = next(t for t in Z - U if G[t][0] == a)
        (R,) = X - U - {K}
        (L,) = Z - U - {J}
        assert R[0] == J[0] and K[0] == L[0]

        def remove(t):
            m, n, q, b = G[t][1]
            return b + n + q + m

        # The best departure lets the release gain decay as late as possible.
        start = remove(R)
        end = remove(L)[::-1]
        A = G[K][1]
        B = G[J][1]
        classes = A[:3] + B[:3] + [A[3] + B[3]]

        def walk(word, classes=classes, start=start, end=end, R=R, K=K, J=J, L=L):
            d = [t.copy() for t in classes]
            edits = [d[s].pop(0) for s in word]
            return [*start, [R[0], R[1], J[1]], *edits, [K[0], K[1], L[1]], *end]

        V = middle(a)
        trials = {}
        limits = [6, 6, 0, 2, 0] if a == "G" else [6, 5, 4, 0, 2]
        for k in product(*(range(t + 1) for t in limits)):
            (value, peak, z), path = lower(V, a, k)
            if sum(k) not in trials or trials[sum(k)] > (value, peak, z, k, path):
                trials[sum(k)] = (value, peak, z, k, path)
        best = []
        for idx, (v, p, z, k, r) in sorted(trials.items()):
            w = walk(r)
            price = route(S, w, 1017)
            i, j = len(start) + 1, len(w) - len(end)
            load = price["immediate"]
            d = sum(load[i:j])
            g = sorted([y - x for x, y, _ in price["gaps"] if x >= i], reverse=True)
            side = sorted([y - x for x, y, _ in price["gaps"] if x < i], reverse=True)
            assert all(y < i or x >= i for x, y, _ in price["gaps"])
            best.append(
                [
                    idx,
                    v,
                    p,
                    z,
                    k,
                    r,
                    w,
                    sum(load[:i]),
                    d,
                    sum(load[j:]),
                    side,
                    g,
                    d + sum(g[idx:]),
                    price["steps"],
                ]
            )
        out.append([a, len(V[0]), best])
    return out


def front(data, S):
    exact = []
    delays = []
    for a, n, z in data:
        _k, _v, p, _l, _r, _m, w, b, _d, e, u, _g, _y, _pr = z[0]
        assert all(
            row[1] == row[12] and row[7] == b and row[9] == e and row[10] == u
            for row in z
        )
        raw = []
        for budget in range(len(u) + len(z)):
            t, q = min(
                (row[1] + b + e + sum(u[max(0, budget - row[0]) :]), row[0])
                for row in z
                if row[0] <= budget
            )
            raw.append([t, q])
        horizons = []
        for h in range(26):
            value = min(t + h * i for i, (t, q) in enumerate(raw))
            costs = [
                (pr[min(h, len(pr) - 1)][2], pr[min(h, len(pr) - 1)][1], k)
                for k, *_, pr in z
            ]
            assert min(costs)[0] == value
            horizons.append([h, *min(costs), *min((p, v, k) for v, p, k in costs)])
        exact.append([a, raw, horizons])
        if a == "G":
            assert n == 284 and [v[1] for v in horizons[::25]] == [1124, 1462]
            w = z[6][6]
            assert w[25] == 903
            for extra in [0, 2, 4, 10, 40]:
                script = w[:25] + [903] * extra + w[25:]
                p = route(S, script, 1017)
                steps = p["steps"]
                first = next(j for j, k, _ in steps if k > 26)
                assert first == 16 + extra
                delays.append([extra, steps[first - 1], steps[first], steps[-1]])
    assert all(l[1] < r[1] for l, r in zip(exact[0][2], exact[1][2], strict=True))
    return exact, delays


def old(S):
    prev = past(57, "choicesalarms")
    ledger = past(59, "gocstepbills")["dispatch"]
    y = route(S, prev["scripts"][0][2], 1016)
    for k, v, r, s, t in ledger["frontier"]:
        if s:
            assert t and route(S, t[2], 1016)["sums"][k] == v
        else:
            assert y["sums"][k] == v
    z = route(S, past(56, "shortmoves")["scripts"][prev["detour"][0]], 1021, 2, 3, True)
    assert len(z["immediate"]) == 80 and z["sums"] == [0]
    return (
        [[x[0], x[1]] for x in ledger["frontier"]],
        max(y["persistent"]),
        len(z["immediate"]),
        z["sums"],
    )


def run():
    S = Verify()
    X, Z = corners[1], corners[2]
    U = X & Z
    names = sorted({t for D, _, _ in S.terms for t in D})
    R = [
        frozenset(W)
        for W in combinations(names, 3)
        if legal(W) and S.prices(S.sums(W))[0] <= 1017
    ]
    assert len(R) == 10 and all(U <= r for r in R)
    G = {next(iter(y - U)): arm(S, next(iter(y - U))) for y in R}
    space = {}
    for i, r in enumerate(R):
        adj = [j for j, t in enumerate(R) if t != r and legal(t | r)]
        assert len(adj) == 5
        p = min(
            S.diagnostic(S.sums(r | {t}), 1017, False).bit_count()
            for t in S.p.parts
            if legal(r | {t})
        )
        assert p == 12
        space[i] = [sorted(r), adj, p]
    bounds = [
        [a, b, *[phase(a, b, j) for j in ("s", "m", "e")]]
        for a, b in product("GBM", repeat=2)
    ]
    assert not any(
        S.prices(S.sums(W))[0] <= 1017 for W in combinations(names, 2) if legal(W)
    )
    assert S.prices(S.sums(U))[0] == 1022
    assert Counter(S.prices(S.sums(U))[1].values()) == {8: 12, 3: 6, 1: 2}
    for l, r in combinations(G, 2):
        if legal(U | {l, r}):
            assert all(
                D <= U or (len(D) == 1 and t == 1)
                for D, F, t in S.terms
                if D <= U | {l, r}
            )
    paths = plans(S, G, U, X, Z)
    proof, delays = front(paths, S)
    return {
        "graph": space,
        "phases": bounds,
        "paths": paths,
        "frontier": proof,
        "delays": delays,
        "old": old(S),
    }


if __name__ == "__main__":
    emit(run)
