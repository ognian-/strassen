"""Exact crossings on the strict ray with one changed stride."""

from collections import Counter
from math import gcd

from . import _tracelimit as cl
from .raykeys import antisym, moments, r, series, tally


def samples(D, n, e):
    return [
        [1, 1, n],
        *[
            [p, q, cl.evaluate(D, p, q)]
            for p, q in (
                (33, 32),
                (17, 16),
                (35, 32),
                (9, 8),
                (19, 16),
                (5, 4),
                (11, 8),
                (3, 2),
                (7, 4),
                (2, 1),
                (3, 1),
                (4, 1),
                (8, 1),
            )
        ],
        [1, 0, e],
    ]


def prove(D, n, e):
    v, d, h = cl.upper(D, int(n != e), passes=2)
    if v < 2:
        return [v, d, h, [], None]
    S = samples(D, n, e)
    c = cl.changes(x[-1] for x in S)
    assert c <= v
    if c == v:
        return [v, d, h, S, None]
    v, d, h = cl.upper(D, c, passes=32)
    assert c <= v
    if c == v:
        return [v, d, h, S, None]
    U = cl.transformed(D)
    u = cl.changes(U)
    assert c <= u
    if u == c:
        return [u, d, h, S, u]
    return [None, d, h, S, [v, u, c]]


def run(times, inputs):
    result = []
    for k in (4, 6, 8, 10):
        n = 4 * k + 1
        for step in range(1, n // 2 + 1):
            if step == 7 or gcd(step, n) != 1:
                continue
            for w in r.family(k):
                T = r.trace(series(w, step))
                D = antisym(T)
                M = moments(D)
                assert D and not M[0] and M[1]
                start = r.sign(M[1])
                end = r.sign(D[-1][1])
                x = r.local(T)
                price = prove(D, start, end)
                assert price[0] is not None
                if price[3]:
                    assert [p for p in price[3] if p[0:2] == [2, 1]] == [[2, 1, x[4]]]
                result.append([w, step, M, [start, end], x, price])
    return {
        "data": result,
        "all": [
            [
                k,
                sorted(
                    Counter(
                        str(row[5][0]) for row in result if len(row[0]) == k
                    ).items()
                ),
            ]
            for k in (4, 6, 8, 10)
        ],
        "moments": tally([x[:5] for x in result]),
        "distinctions": classify(result),
    }


def classify(result):
    from collections import defaultdict

    out = []
    for scope in (2, 1, 0):
        for indices in ((1,), (2,), (1, 2), (1, 2, 3)):
            K = defaultdict(list)
            for w, s, M, e, x, p in result:
                key = (*[len(w), s][:scope], *(M[i] for i in indices))
                K[key].append([w, s, p[0], x[-3:]])
            R = [v for v in K.values() if len({q[2] for q in v}) > 1]
            U = [v for v in K.values() if len({q[3][0] for q in v}) > 1]
            full = []
            for g in K.values():
                if len(g) < 2:
                    continue
                if len({tuple(antisym(r.trace(series(w, s)))) for w, s, *_ in g}) > 1:
                    full.append(g)
            out.append(
                [scope, indices, len(K), *[[len(z), z[:1]] for z in (R, U, full)]]
            )
    return out
