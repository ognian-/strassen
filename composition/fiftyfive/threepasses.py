"""A third license on the registered operation graph, from receipts to purchase memory."""

from collections import Counter
from heapq import heappop, heappush
from itertools import pairwise, product

import numpy as np

from ..fiftyfour._billmachine import minimize
from ..fiftyfour._licenses import (
    FIRST,
    OFFERS,
    N,
    classes,
    panel,
    physical,
    roles,
    update,
)
from ..fiftyfour.common import past

THIRD = {"series": ((1, 3), (13, 3)), "parallel": ((6, 3), (209, 2))}
GROUPS = (1, 2, 4, 3, 5, 7)
FEES = (2, 1, 1)


def subsets(D, offers, tick=1, tolls=(0, 0, 0)):
    out = [D.astype(np.int32) * tick]
    for e, g in zip(offers, tolls, strict=False):
        out.extend([update(u, e, tick, g) for u in out])
    return out


def census(R, name):
    D = R.D
    A = FIRST
    B = OFFERS[R.mode][name]
    old = classes(R, B)
    T = subsets(D, [A, B])
    Z = np.argwhere(D[:, :N] == 2)
    shared = [
        tuple(map(int, e)) for e in Z if set(e) & set(A + B) and tuple(e) not in [A, B]
    ]
    scores = []
    independent = []
    for C in shared:
        V = [*T, *(update(u, C) for u in T)]
        need = V[-1] < np.minimum.reduce(V[:-1])
        if need.any():
            a, b = map(int, np.argwhere(need)[0])
            hist = [int((need & (D - V[-1] == q)).sum()) for q in (1, 2, 3)]
            assert sum(hist) == int(need.sum())
            scores.append([int(need.sum()), C, [a, b], [int(v[a, b]) for v in V], hist])
        elif (
            name == "parallel"
            and np.all((old == 0) | (D == V[4]))
            and all(np.array_equal(V[4 + j] - V[j], V[4] - D) for j in (1, 2, 3))
            and np.array_equal(V[-1][:, N], D[:, N])
            and not (R.kind[C[0]] == 1 and R.kind[C[1]] == 0)
        ):
            K = D != V[-1]
            hub = ~K[:, :N].any(axis=0) & ~K.any(axis=1) & (R.kind[:N] == 2)
            if hub.any():
                independent.append([int((D != V[4]).sum()), C, int(hub.sum())])
    if name == "series":
        assert scores
        C = min(scores, key=lambda q: (-q[0], q[1]))[1]
    else:
        assert not scores
        C = max(independent)[1]
    assert C == THIRD[name][R.mode]
    return {
        "offers": len(shared),
        "pair": roles(old),
        "necessary": scores,
        "independent": len(independent),
        "third": C,
    }


def legs(R, name):
    offers = (FIRST, OFFERS[R.mode][name], THIRD[name][R.mode])
    T = subsets(R.D, offers)
    G = np.stack([R.D - u for u in T], axis=-1)
    assert not G[:, N].any() and not np.diagonal(G, axis1=0, axis2=1).any()
    words, idx, freq = np.unique(
        G[:, :N].reshape(-1, 8), axis=0, return_inverse=True, return_counts=True
    )
    symbols = idx.reshape(N, N)
    assert not words[0].any()
    increments = []
    for w in words:
        if name == "series":
            coeff = []
            for g in GROUPS:
                coeff.append(
                    int(w[g]) - sum(t for k, t in zip(GROUPS, coeff) if k & g == k)
                )
            assert all(t in (0, 1) for t in coeff)
            assert all(
                sum(t for k, t in zip(GROUPS, coeff) if k & g == k) == w[g]
                for g in range(8)
            )
            fields = [g for g, v in zip(GROUPS, coeff) if v]
            assert len(fields) <= 1 or fields in ([1, 2], [1, 4])
        else:
            coeff = [int(w[1]), int(w[2]), 0, int(w[4])]
            if coeff[:2] == [1, 1]:
                coeff[:3] = [0, 0, 1]
            assert sum(coeff) <= 1
        increments.append(tuple(coeff))
    hub = np.flatnonzero(
        ~symbols.any(axis=0) & ~symbols.any(axis=1) & (R.kind[:N] == 2)
    )
    assert len(hub)
    assert all(
        any(v[j] == 1 and sum(v) == 1 for v in increments)
        for j in range(len(increments[0]))
    )
    # Visit a reset after the initial receipt, then pump any increment.
    checks = []
    for tick, tolls in [(1, (0, 0, 0)), (5, (1, 1, 2)), (7, (0, 1, 0)), (7, (8, 0, 3))]:
        for mask, D in enumerate(subsets(R.D, offers, tick, tolls)):
            arcs = [
                (e, p) for j, (e, p) in enumerate(zip(offers, tolls)) if mask & (1 << j)
            ]
            assert np.array_equal(D, physical(R, arcs, tick))
            if tick == 1:
                one = physical(R, arcs, tick, True)
                # With X visited, delivery through X and Y alone is impossible.
                xs = np.where(R.kind[:N] == 1)[0]
                ys = np.where(R.kind[:N] == 0)[0]
                assert np.all(one[xs, N] >= 10**6)
                sel = np.ix_(ys, [*ys, N])
                assert np.array_equal(one[sel], D[sel])

            def gain(g, tick=tick, tolls=tolls, mask=mask):
                return (
                    max(0, tick - sum(t for j, t in enumerate(tolls) if g & (1 << j)))
                    if g & mask == g
                    else 0
                )

            values = (
                [sum(t * gain(g) for g, t in zip(GROUPS, inc)) for inc in increments]
                if name == "series"
                else [
                    x * gain(1) + y * gain(2) + c * max(gain(1), gain(2)) + z * gain(4)
                    for x, y, c, z in increments
                ]
            )
            assert np.array_equal(
                np.array(values)[symbols], R.D[:, :N] * tick - D[:, :N]
            )
            checks.append(int((R.D[:, :N] * tick - D[:, :N]).sum()))
    assert all(
        np.any((R.kind == R.kind[i]) & (R.edges[i] > 0) & (np.arange(287) < N))
        for i in range(N)
    )
    return (
        offers,
        symbols,
        increments,
        {
            "words": words.tolist(),
            "counts": freq.tolist(),
            "increment": increments,
            "hub": int(hub[0]),
            "savings": checks,
        },
    )


def physical_bill(R, offers, receipts, tick, tolls, fees, stock, repeat):
    """Independent expansion by actual receipt, inventory, and first use."""

    def take(j, v):
        while j < len(receipts) and receipts[j] == v:
            j += 1
            if repeat:
                break
        return j

    moves = [[(int(v), 0, tick, 0) for v in np.flatnonzero(row)] for row in R.edges]
    for i, ((a, b), t, f) in enumerate(zip(offers, tolls, fees)):
        moves[a].append((b, 1 << i, tick + t, f))
    start = (3, 0 if repeat else take(0, 3), 0, 1)
    costs = {start: len(R.prefix) * tick + stock}
    pred = {}
    q = [(costs[start], start)]
    done = []
    while q:
        d, s = heappop(q)
        if costs[s] != d:
            continue
        u, j, p, m = s
        for v, h, step, f in moves[u]:
            if v >= N and j < len(receipts):
                continue
            new = max(m, int(R.kind[v]))
            nxt = v, take(j, v), p | h, new
            value = d + step + (0 if p & h else f) + stock * (new - m)
            if costs.get(nxt, 10**18) <= value:
                continue
            costs[nxt] = value
            pred[nxt] = s
            if v >= N:
                done.append((value, nxt))
            else:
                heappush(q, (value, nxt))
    best, end = min(done)
    path = [end[0]]
    while end in pred:
        end = pred[end]
        path.append(end[0])
    path = R.prefix + tuple(reversed(path))
    H = Counter(pairwise(path))
    assert (
        path[0] in R.seed
        and path[-1] >= N
        and max(path[:-1]) < N
        and H[FIRST[::-1]] == 1
    )
    assert all(R.edges[e] or e in (*offers, FIRST[::-1]) for e in H)
    assert best == tick * (len(path) - 1) + sum(
        H[e] * t + f * (H[e] > 0) for e, t, f in zip(offers, tolls, fees)
    ) + stock * (1 + int(2 in R.kind[list(path)]))
    money = [min(d for d, (_, _, p, _) in done if p & mask == p) for mask in range(8)]
    exact = []
    for mask, D in enumerate(subsets(R.D, offers, tick, tolls)):
        legs = pairwise((3, *receipts, N))
        value = len(R.prefix) * tick + sum(
            int(D[a, b]) + 2 * tick * (a == b and repeat) for a, b in legs
        )
        value += stock * (1 + int(any(R.kind[r] != 0 for r in receipts)))
        value += sum(f for j, f in enumerate(fees) if mask & (1 << j))
        exact.append(value)
        assert money[mask] == min(d for i, d in enumerate(exact) if i & mask == i)
    return [receipts, tick, tolls, fees, stock, repeat, money, path]


def counter(name, tick):
    # tick zero denotes equal tolls. For tick>0 only B charges 1/tick.
    d = tick or 1
    eps = int(tick > 0)
    if name == "series":
        fees = [sum(f for j, f in enumerate(FEES) if k & (1 << j)) * d for k in GROUPS]
        gains = [d - eps * bool(k & 2) for k in GROUPS]
        caps = tuple(f // g + 1 for f, g in zip(fees, gains))

        def verdict(x):
            return [
                sum(c * g for c, k, g in zip(x, GROUPS, gains) if k & mask == k)
                for mask in range(8)
            ]
    else:
        caps = (3, d // (d - eps) + 1, 2 * d + 1 if eps else 2, 2)

        def verdict(x):
            a, b, c, z = x
            return [
                a * d * bool(mask & 1)
                + b * (d - eps) * bool(mask & 2)
                + c * (d if mask & 1 else (d - eps) if mask & 2 else 0)
                + z * d * bool(mask & 4)
                for mask in range(8)
            ]

    U = list(product(*(range(k + 1) for k in caps)))
    idx = {x: i for i, x in enumerate(U)}
    charges = [
        sum(f * d for i, f in enumerate(FEES) if mask & (1 << i)) for mask in range(8)
    ]
    scores = np.array([verdict(x) for x in U]) - np.array(charges)

    def advance(inc):
        return [idx[tuple(min(t + s, b) for t, s, b in zip(x, inc, caps))] for x in U]

    return U, scores, advance, caps


def stateprice(R, name, W, inc, tick):
    _U, scores, advance, caps = counter(name, tick)
    D = np.array([advance(v) for v in inc]).T
    # Characterize reachable one-kind states before any X or Z.
    Y = np.flatnonzero(R.kind[:N] == 0)
    live = [(0, 3)]
    known = set(live)
    for i, v in live:
        for j in Y:
            z = (int(D[i, W[v, j]]), int(j))
            if z not in known:
                known.add(z)
                live.append(z)
    rows, idx = np.unique(W, axis=0, return_inverse=True)
    idx = idx.ravel()
    result = []
    for verdicts in (
        np.argmax(scores, axis=1),
        (scores == scores.max(axis=1)[:, None]) @ (1 << np.arange(8)),
    ):
        C, trace = minimize(verdicts, D)
        keys = C[D]
        reps = np.unique(C, return_index=True)[1]
        assert all(
            np.unique(keys[C == i], axis=0).shape[0] == 1 for i in range(len(reps))
        )

        # Count normalized successor patterns, including the neutral increment.
        def signature(key):
            return tuple(
                [0] + [1 + list(key).index(x) if x != key[0] else 0 for x in key[1:]]
            )

        patterns = Counter(signature(keys[i]) for i in reps)
        total = sum(
            v * len(set(map(bytes, np.asarray(k)[rows]))) for k, v in patterns.items()
        )
        low = len({(int(C[i]), bytes(keys[i][rows[idx[v]]])) for i, v in live})
        result.append([len(reps), total, total + low, trace])
    return [tick, caps, *result]


def line(W, inc):
    # The six AB projections for a positive vanishing toll from LIV.
    entries = [
        ((0, 0, 0, 0), 0, 1),
        ((0, 0, 2, 0), 0, 2),
        ((0, 1, 0, 1), 0, 1),
        ((0, 1, 2, 1), 0, 4),
        ((0, 1, 0, 3), 2, 0),
        ((0, 1, 2, 3), 4, 3),
    ]
    result = []
    for active in (False, True):
        out = []
        for (z, x, y, c), m, n in entries:
            K = np.asarray([0, x, y, c, 4 if active else 0])
            key = K[[0 if sum(v) == 0 else 1 + v.index(1) for v in inc]]
            out.append([m, n, len(np.unique(key[W], axis=0))])
        result.append(out)
    return result


def run(times, inputs):
    result = []
    for i in (0, 1):
        R = panel(i)
        for name in ("series", "parallel"):
            c = census(R, name)
            offers, W, inc, z = legs(R, name)
            paths = []
            if name == "series":
                a, b = (1, 0) if not i else (13, 0)
                examples = [(a, b), (a, a, b, b), (3, a, b, a, b)]
            else:
                a, b = map(int, np.argwhere(np.array([v[2] for v in inc])[W])[0])
                examples = [(a, b), (a, a, b, b), (offers[2][0], offers[2][1], a, b)]
            for q in examples:
                for repeat in (False, True):
                    for tariff in [
                        (5, (0, 0, 0), (1, 1, 1), 10),
                        (7, (0, 1, 0), (14, 7, 7), 7),
                    ]:
                        paths.append(physical_bill(R, offers, q, *tariff, repeat))
            if name == "series":
                assert min(paths[0][-2][:-1]) == paths[0][-2][-1] + 2
            sizes = [stateprice(R, name, W, inc, d) for d in [0, *range(2, 13)]]
            if name == "parallel":
                stats = line(W, inc)
                for d, _, (n, total, _, _), _ in sizes[2:]:
                    assert n == 3 * (6 * d + 11)
                    assert total == sum(
                        (a * d + b) * v * (1 + int(j == 1))
                        for j, V in enumerate(stats)
                        for a, b, v in V
                    )
                assert [v[-1] for v in stats[0][1:]] == past(54, "tollgap")[i]["rows"]
            else:
                stats = []
            result.append(
                {
                    "mode": i,
                    "family": name,
                    "census": c,
                    "proof": z,
                    "paths": paths,
                    "states": sizes,
                    "projection": stats,
                }
            )
    return result
