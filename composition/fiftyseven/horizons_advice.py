"""Advice reused across horizons with a permanent null action and blocked saves."""

from itertools import accumulate

import numpy as np

from ..fiftyfour.common import past
from ..liv_pilot.chronology import replay


def windows(word, start):
    return np.array(
        [
            list(accumulate(word[i : i + 128], initial=0))
            for i in range(start, start + 16384, 128)
        ],
        dtype=np.int32,
    )


def boxes(rows, h, k, w):
    # Formula by balancing an increasing and a decreasing suffix cost.
    assert 0 <= w <= 2
    i = np.arange(h - 1, dtype=np.int32)[:, None]
    t = np.arange(h + 1, dtype=np.int32)[None, :]
    a = np.where(i >= k, k, 0)
    before = np.where(t > i + 1, rows[:, t - 1] - rows[:, a], 0)
    after = rows[:, h - 1, None, None] - rows[:, np.minimum(t, h - 1)]
    costs = rows[:, i] - rows[:, a] + np.maximum(before, after)
    costs[:, t < i] = 1 << 25
    worst = np.minimum(
        costs[:, :, h], np.partition(costs[:, :, :h], w, axis=2)[:, :, w]
    ).max(1)
    good = costs <= worst[:, None, None]
    lo = good.argmax(2).astype(np.int32)
    hi = (h - good[:, :, ::-1].argmax(2)).astype(np.int32)
    assert np.array_equal(hi - lo + 1, good.sum(2))
    # If h survives, h-1 survives too. The null can be used after both denials.
    assert (good[:, :, -2] >= good[:, :, -1]).all()
    upper = np.where(hi == h, h - 1, hi - w)
    assert (lo <= upper).all()
    return int(worst.sum()), lo, upper


def graph(lo, hi):
    a = np.zeros((len(lo), len(lo)), dtype=bool)
    for k in range(0, lo.shape[1], 32):
        a |= (lo[:, None, k : k + 32] > hi[None, :, k : k + 32]).any(2)
    a |= a.T.copy()
    return [
        int.from_bytes(b, "little") for b in np.packbits(a, axis=1, bitorder="little")
    ]


def vertices(bits):
    while bits:
        x = bits & -bits
        yield x.bit_length() - 1
        bits -= x


def bounds(edges):
    active = (1 << len(edges)) - 1
    used = [0] * len(edges)
    nbs = [e.bit_count() for e in edges]
    groups = []
    while active:
        v = max(vertices(active), key=lambda j: (used[j].bit_count(), nbs[j]))
        bit = 1 << v
        color = (~used[v] & (used[v] + 1)).bit_length() - 1
        if color == len(groups):
            groups.append([])
        groups[color].append(v)
        active -= bit
        for w in vertices(edges[v] & active):
            used[w] |= 1 << color

    def greed(q):
        c = []
        while q:
            v = max(vertices(q), key=lambda j: (edges[j] & q).bit_count())
            c.append(v)
            q &= edges[v]
        return c

    clique = greed((1 << len(edges)) - 1)
    for i, e in enumerate(edges):
        if len(clique) == len(groups):
            break
        other = [i] + greed(e)
        if len(other) > len(clique):
            clique = other
    return groups, clique


def late(lo, hi):
    values = []
    for a, b in zip(lo.T, hi.T, strict=True):
        bound = -1
        n = 0
        for j in np.argsort(b, kind="stable"):
            if a[j] > bound:
                n += 1
                bound = b[j]
        values.append(n)
    return values


def migrate(lo, hi, plans):
    return int(
        np.logical_or.reduce([((lo <= x) & (hi >= x)).all(1) for _, x in plans]).sum()
    )


def side_signal(edges, cols):
    # A clique of size three with the same reply certifies no change.
    out = []
    for col in cols:
        hits = []
        equal = [
            int.from_bytes(b, "little")
            for b in np.packbits(
                col[:, None] == col[None, :], axis=1, bitorder="little"
            )
        ]
        for i in range(len(edges)):
            m = edges[i] & equal[i]
            p = next((j for j in vertices(m) if edges[j] & m), None)
            if p is not None:
                hits = [i, p, next(vertices(edges[p] & m))]
                break
        if hits:
            out.append([3, hits])
        else:
            g, c = bounds([x & y for x, y in zip(edges, equal, strict=True)])
            assert len(g) == len(c)
            out.append([len(g), c, g])
    return out


def cert(lo, hi):
    groups, clique = bounds(graph(lo, hi))
    assert len(groups) == len(clique)
    assert all((lo[q].max(0) <= hi[q].min(0)).all() for q in groups)
    assert all(
        (lo[i] > hi[j]).any() or (lo[j] > hi[i]).any()
        for k, i in enumerate(clique)
        for j in clique[:k]
    )
    return {"price": len(groups), "groups": groups, "clique": clique}


def run():
    _, states, word, _ = replay(57344)
    assert len(set(states)) == len(states)
    old = past(56, "advice")["policy"]
    out = {}
    for offset in (40960, 8192, 24576):
        p = windows(word, offset)
        panels = {}
        limits = {}
        for h in (64, 128, 32, 96):
            for w in range(3):
                k = 33 if h == 64 else h // 2
                price, lo, hi = boxes(p, h, k, w)
                forecast = []
                if offset == 40960 and w < 2:
                    forecast = [
                        [t["offset"], migrate(lo, hi, t["actions"][w]["plans"])]
                        for t in old
                        if t["h"] == h
                    ]
                panels[f"{h}:{w}"] = {
                    "k": k,
                    "replay": price,
                    "prior": forecast,
                    "by_date": late(lo, hi),
                    **cert(lo, hi),
                }
                limits[h, w] = lo, hi
        shared = {}
        for hs in [(64, 128), (32, 64, 96, 128)]:
            for w in (0, 1, 2, "all"):
                asks = [(h, u) for h in hs for u in (range(3) if w == "all" else (w,))]
                lo, hi = [np.hstack([limits[key][i] for key in asks]) for i in (0, 1)]
                entry = cert(lo, hi)
                if len(hs) == 2 and w == 2:
                    edges = graph(lo, hi)
                    assert entry["price"] == 3
                    entry["parity"] = side_signal(edges, p[:, 1:].T % 2)
                    entry["priority"] = side_signal(edges, np.diff(p, axis=1).T)
                    entry["elapsed"] = side_signal(
                        edges, p[:, [16, 32, 33, 64, 96, 128]].T
                    )
                shared[f"{len(hs)}:{w}"] = entry
        out[str(offset)] = {"panels": panels, "shared": shared}
    return out
