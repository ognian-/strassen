"""Installed addresses under one false reply, then table consistency for EML."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftyeight import movement_pilot as lv
from ._coded_eml import alias

old = lv.old


def spend(options, penalties, repeat):
    full = (1 << len(options)) - 1
    clean = sum(1 << j for j, (_, _, v) in enumerate(options) if v)
    tags = sorted({y for y, _, _ in options})
    supports = [
        sum(1 << j for j, (y, _, _) in enumerate(options) if y == k) for k in tags
    ]
    tests = old.bt.necessary([x for _, x, _ in options], len(penalties))
    preliminary = []
    for q, I in tests.items():
        for i in I:
            if q != full:
                preliminary.append((penalties[i], i, q))
    records = []
    multiplicity = Counter()
    for fee, i, q in sorted(preliminary):
        k = min(q, full ^ q)
        if multiplicity[k] < (1 if repeat else 3):
            records.append((fee, i, q))
            multiplicity[k] += 1

    # Coarsen repeated tests on every actual branch. Equal or opposite
    # orientations at that node are interchangeable for all descendants.
    def score(a, b, t):
        return sum(t + 1 if a & x else int(bool(b & x)) for x in supports)

    @cache
    def solve(a, b, t, claimed):
        S = a | b
        if sum(bool(S & x) for x in supports) == 1:
            return 0, next(y for y, x in zip(tags, supports, strict=True) if S & x)
        if not t or score(a, b, t) > 1 << t:
            return 99999, None
        best = 99999
        code = None
        seen = {0, S}
        for fee, i, q in records:
            if fee >= best:
                break
            if claimed >> i & 1:
                continue
            r = q & S
            if r in seen:
                continue
            seen.update((r, r ^ S))
            zero = (a & ~r, (b & ~r) | (a & r))
            one = (a & r, (b & r) | (a & ~r))
            c, d = score(*zero, t - 1), score(*one, t - 1)
            if max(c, d) > 1 << (t - 1):
                continue
            nxt = 0 if repeat else (claimed | 1 << i)
            x, l = solve(*(one if c < d else zero), t - 1, nxt)
            if fee + x >= best:
                continue
            y, h = solve(*(zero if c < d else one), t - 1, nxt)
            value = fee + max(x, y)
            if value < best:
                best = value
                code = [i, h, l] if c < d else [i, l, h]
        return best, code

    value, tree = solve(clean, full ^ clean, 5, 0)
    count = solve.cache_info().currsize
    solve.cache_clear()
    return [value, count, tree]


def feedback():
    T, tbl, arcs, _ids = old.tables()
    r = 4294983684
    V = old.bt.options(r, tbl)
    data = lv.read("batchtriples")["batch"]
    rows = [(w, d, int(m, 16)) for w, d, m in data["rows"]]
    forced = (1341, 1425)
    F = sum(1 << j for j in forced)
    paid = [
        (w, d - (m & F).bit_count(), m) for w, d, m in rows if d > (m & F).bit_count()
    ]
    assert all(arcs[q] == d for _, d, q in rows)
    penalty = [
        0 if i in forced else 2304 - sum(w for w, _, m in paid if m >> i & 1)
        for i in range(len(T))
    ]
    assert min(penalty) == 0
    wallet = 16 * 2304 - sum(w * d for w, d, m in paid)
    assert wallet == 3573
    x = spend(V, penalty, True)
    y = spend(V, penalty, False)
    assert x[0] <= y[0]
    keys, hist = old.bt.replay(V, y[2])
    return {
        "limit": wallet,
        "reuse": x,
        "distinct": y,
        "witness": [keys, hist, sum(penalty[i] for i in keys)],
        "charges": [[j, penalty[j]] for j in keys],
    }


def run(times, inputs):
    result = {"eml": alias()}
    result["feedback"] = feedback()
    result["tape"] = filtered()
    return result


def filtered():
    # Keep the entire labelled 6 by 5 board at 11 tips, including duplicates.
    import numpy as np

    sample = lv.read("boundarydraws", 55)[0]
    W = sample["words"]
    assert len(W) == 11 and all(len(w) == 6 for w in W)
    source = old.catalogs(W)
    answers = []
    for tip, col in ((0, 0), (1, 1), (0, 2)):
        t = W.copy()
        q = t[tip]
        t[tip] = q[:col] + str(3 - int(q[col])) + q[col + 1 :]
        changed = old.catalogs(t)
        totals = Counter()

        def compress(data):
            A = Counter(data)
            return list(A.keys()), np.asarray(list(A.values()), dtype=np.int64)

        for block in combinations(range(2, 11), 4):
            mask = sum(1 << j for j in (*block, 0, 1))
            R = source(mask)
            L = source(2047 ^ mask)
            U = changed(mask)
            assert len(R) == len(U) == 945 and len(L) == 105
            X, weights = compress(L)
            Y, names = compress(list(zip(R, U, strict=True)))

            def scores(j, X=X, Y=Y):
                a = np.asarray([u for u, v in X])
                b = np.asarray([x[j][0] for x in Y])
                p = np.asarray([v for u, v in X])
                q = np.asarray([x[j][1] for x in Y])
                return (
                    p[:, None] + q + np.count_nonzero((a[:, None, :] & b) == 0, axis=2)
                )

            a, b = scores(0), scores(1)
            assert np.max(np.abs(b - a)) <= 1
            floor = a.min(axis=1)
            goal = b.min(axis=1)
            inspect = a <= goal[:, None] + 1
            accept = b == goal[:, None]
            assert np.all(inspect | ~accept)
            # Original buckets versus rows needing distinct new service.
            saved = a <= floor[:, None] + 2
            assert np.all(saved | ~inspect)

            def price(m, weights=weights, names=names):
                return int(weights @ m @ names)

            totals.update(
                {
                    "full": 105 * 945,
                    "rebuild": 945,
                    "responses": 105,
                    "grouped": len(X) * len(Y),
                    "tied": price(accept),
                    "changed_buckets": price(a != b),
                    "grouped_writes": int(np.count_nonzero(a != b)),
                    "blind": price(saved),
                    "dated": price(inspect),
                    "change": int(weights @ (goal != floor)),
                    "query_points": len(X),
                    "joint_buckets": len(Y),
                }
            )
        assert totals["full"] == 126 * 105 * 945
        answers.append([tip, col, dict(totals)])
        source, W = changed, t
    return {"case": sample["key"], "service": answers}
