"""First temporary two-block advantage. Physical release peaks and two-stage advice."""

from collections import Counter
from itertools import product

import numpy as np

from ..fiftyseven import horizons_advice as adv
from ..fiftyseven import horizons_levels as lev


def obstruction():
    X = [1, 3, 9, 0, 0, 0, 0, 0, 4]
    Y = [2, 6, 18, 0, 0, 0, 7, 3, 13]
    X = [x + 27 * (i + 1) for i, x in enumerate(X)]
    Y = [y + 27 * (i + 10) for i, y in enumerate(Y)]
    assert len(set(X + Y)) == 18

    def profile(p):
        c = Counter(lev.layer(x, Y[j], 3) for x, j in zip(X, p, strict=True))
        return [c[i] for i in range(4)]

    def walk(v):
        p = list(range(9))

        def step(i, j):
            p[i], p[j] = p[j], p[i]

        if v == 1:
            step(8, 3)
        trail = [profile(p)]
        for i, j in [
            (0, 3 if v == 2 else 4),
            (1, 4 if v == 2 else 5),
            (2, 5 if v == 2 else 8),
        ]:
            step(i, j)
            trail.append(profile(p))
        if v == 1:
            step(3, 8)
            trail.append(profile(p))
        assert trail[-1] == [3, 3, 3, 0]
        assert all(min(t[:3]) >= 1 and t[3] <= v for t in trail[1:])
        return trail

    return {"X": X, "Y": Y, "one": walk(1), "two": walk(2)}


def calendar(data, first, latest):
    V = lev.visits
    clock, types, need = data
    seq = [
        sorted(clock, key=lambda x, k=k: (clock[x][k], x), reverse=latest)
        for k in range(2)
    ]

    def extend(path, old, fees):
        if len(path) == 4:
            yield "".join(str(v + 1) for v in path), fees
        for t in range(4):
            if t in path:
                continue
            add = [2 * t + first, 2 * t + 1 - first]
            new = old.copy()
            for g in add:
                left = need[g]
                for i in seq[g % 2]:
                    if not left:
                        break
                    if new[i] == V.FREE and V.can(types[i], g):
                        new[i] = g
                        left -= 1
                if left:
                    break
            fee = 0
            if left:
                dem = [need[i] if i in add else 0 for i in range(8)]
                new, _, dual = V.improve(
                    old, types, dem, add if 7 in add else [*add, 7]
                )
                fee = sum(V.lost(v, new[x]) for x, v in old.items())
                prices = sum(dual[j] for j in new.values())
                for (g, r), n in Counter((v, types[i]) for i, v in old.items()).items():
                    prices += n * min(
                        V.lost(g, j) - dual[j] for j in range(9) if V.can(r, j)
                    )
                assert prices == fee
            seen = Counter(new.values())
            assert all(
                seen[g] == (need[g] if g // 2 in path + [t] else 0) for g in range(8)
            )
            assert all(V.can(types[i], v) for i, v in new.items())
            yield from extend(path + [t], new, fees + [fee])

    return dict(extend([], dict.fromkeys(clock, V.FREE), []))


def releases():
    cells = [lev.supplies(t) for t in [23, 53]]
    out = {}
    for first, rev in product([0, 1], repeat=2):
        a, b = [calendar(v, first, rev) for v in cells]
        assert len(a) == len(b) == 24
        for k in a:
            m = tuple(x + y for x, y in zip(a[k], b[k], strict=True))
            # Mandatory trit repair already due cannot itself be postponed.
            pe = []
            for deadline in range(-1, 4):
                pe.append(
                    [
                        min(
                            max(
                                x + pre - post + int(j == deadline)
                                for j, (x, pre, post) in enumerate(
                                    zip(m, (0, *D), (*D, 0), strict=True)
                                )
                            )
                            for D in product(*(range(1 + min(w, x)) for x in m[:-1]))
                        )
                        for w in range(3)
                    ]
                )
            out[f"{k}/{first}/{rev}"] = [a[k], b[k], pe]
    return out


def refine(short, long, both):
    n = len(short)
    assert len(adv.bounds(short)[0]) == len(adv.bounds(long)[0]) == 2
    # Literals i and n+i say color 0 and 1. In either orientation color zero cannot contain a long edge.
    edges = [1 << i for i in range(2 * n)]
    for i in range(n):
        edges[i] |= both[i] << n
        edges[n + i] |= short[i]
    for i in range(2 * n):
        bit = 1 << i
        for j in range(2 * n):
            if edges[j] & bit:
                edges[j] |= edges[i]
    for i in range(n):
        if edges[i] >> (i + n) & edges[n + i] >> i & 1:
            return {"leaves": 4, "obstruction": i}
    z = 0
    for i in range(n):
        t = z | edges[i]
        z = z | edges[i + n] if t & (t >> n) else t
    assert not (z & (z >> n))
    zero = list(adv.vertices(z & ((1 << n) - 1)))
    one = list(adv.vertices(z >> n))
    assert all(not both[i] & (z & ((1 << n) - 1)) for i in zero)
    assert all(not short[i] & (z >> n) for i in one)
    return {"leaves": 3, "zero": zero, "one": one}


def advice():
    _, states, word, _ = adv.replay(73728)
    assert len(set(states)) == len(states)
    rows = adv.windows(word, 57344)
    costs = []
    separate = []
    L = []
    H = []
    for h, k in [(64, 33), (128, 64)]:
        cost, a, b = adv.boxes(rows, h, k, 2)
        costs.append(cost)
        separate.append(adv.cert(a, b))
        L.append(a)
        H.append(b)
    G, J = [adv.graph(a, b) for a, b in zip(L, H, strict=True)]
    lo, hi = np.hstack(L), np.hstack(H)
    common = adv.cert(lo, hi)
    edges = adv.graph(lo, hi)
    parity = adv.side_signal(edges, rows[:, 1:].T % 2)
    pre = adv.side_signal(edges, rows[:, [96]].T)
    dates = np.r_[np.arange(63), np.arange(127)]
    reply = [
        int.from_bytes(b, "little")
        for b in np.packbits(
            rows[:, 96, None] == rows[None, :, 96], axis=1, bitorder="little"
        )
    ]
    used = dates < 96
    early = adv.graph(lo[:, used], hi[:, used])
    late = adv.graph(lo[:, ~used], hi[:, ~used])
    observed = [e | x & j for e, x, j in zip(early, late, reply, strict=True)]
    blocks, clique = adv.bounds(observed)
    assert len(blocks) == len(clique)
    # Sender told just the relative date, without knowing which horizon.
    delayed = []
    for i in range(127):
        if i >= 96:
            delayed.append(
                max(
                    adv.late(
                        lo[rows[:, 96] == p][:, dates == i],
                        hi[rows[:, 96] == p][:, dates == i],
                    )[0]
                    for p in set(rows[:, 96].tolist())
                )
            )
        else:
            delayed.append(adv.cert(lo[:, dates == i], hi[:, dates == i])["price"])
    return {
        "costs": costs,
        "separate": separate,
        "common": common,
        "parity": parity,
        "advance": pre,
        "reached": [blocks, clique],
        "dated": delayed,
        "refinement": refine(G, J, edges),
    }
