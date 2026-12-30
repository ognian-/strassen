"""Filter every proposed short stock by the exact deficit before testing feedback."""

from collections import Counter
from itertools import combinations

from ..fiftyseven import movement_tips as old
from ..fiftyseven.movement import read


def charge(rows, keys, k):
    fixed = sum(1 << j for j in keys)
    credit = Counter()
    left = 2304 * (k - len(keys))
    for w, d, a in rows:
        rem = d - (a & fixed).bit_count()
        if rem <= 0:
            continue
        left -= w * rem
        for j in old.indices(a & ~fixed):
            credit[j] += w
    assert max(credit.values()) <= 2304
    return left, sum(1 << j for j, x in credit.items() if x >= 2304 - left)


def narrow(required, arcs, rows):
    must = sum(1 << j for j in required)
    left, wallet = charge(rows, required, 18)
    assert 0 < left < 2304
    cuts = {
        (a & wallet, d - (a & must).bit_count())
        for a, d in arcs.items()
        if (a & must).bit_count() < d
    }
    tight = []
    for a, d in sorted(cuts, key=lambda z: (z[0].bit_count(), -z[1], z[0])):
        if not any((q & ~a).bit_count() + d <= p for q, p in tight):
            tight.append((a, d))
    return list(old.indices(wallet)), tight


def pilot(T, tbl, arcs, ids):
    challenge = 4294983684
    assert challenge in ids
    V = old.bt.options(challenge, tbl)
    D = read("batchtriples")["batch"]
    assert old.bt.blind(arcs)["lower"] == D["lower"]
    rows = [(w, d, int(m, 16)) for w, d, m in D["rows"]]
    assert all(arcs[q] == d for _, d, q in rows)
    force = (1341, 1425)
    assert arcs[sum(1 << j for j in force)] == 2
    cost, S = charge(rows, force, 17)
    assert cost == 17 * 2304 - D["lower"] == 1269
    available = sorted((*force, *old.indices(S)))
    assert len(available) == 603 and len(V) == 52
    answer, work = old.bt.adaptive(V, available, 5)
    assert answer is None
    x, n = old.bt.adaptive(V, old.STOCK, 5)
    assert x is not None
    known, hist = old.bt.replay(V, x)
    result = {
        "allowance": cost,
        "possible": available,
        "trials": work,
        "witness": [challenge, x, known, hist, n],
    }
    extras = (629, 1419, 652)
    pool, masks = narrow((*force, *extras), arcs, rows)
    result["conditional"] = [
        list(extras),
        charge(rows, (*force, *extras), 18)[0],
        len(pool),
        len(masks),
    ]
    dual = [
        (0, 6),
        (1, 6),
        (4, 6),
        (8, 2),
        (9, 5),
        (14, 1),
        (18, 2),
        (21, 1),
        (28, 5),
        (29, 1),
        (33, 3),
        (38, 2),
        (114, 6),
    ]
    n = sum(w * masks[i][1] for i, w in dual)
    loads = [sum(w for i, w in dual if masks[i][0] >> j & 1) for j in pool]
    assert n == 81 and max(loads) == 6
    result["conditional"].extend(
        [n, max(loads), [[w, masks[i][1], hex(masks[i][0])] for i, w in dual]]
    )
    return result


def filtered():
    # Keep the entire labelled 6 by 5 board at 11 tips, including duplicates.
    import numpy as np

    sample = read("boundarydraws", 55)[0]
    W = sample["words"]
    assert len(W) == 11 and all(len(w) == 6 for w in W)
    source = old.catalogs(W)
    answers = []
    for tip, col in ((0, 0), (1, 1)):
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


def run(times, inputs):
    return {"stock": pilot(*old.tables()), "service": filtered()}
