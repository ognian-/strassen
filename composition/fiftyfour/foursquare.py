"""Simultaneous height and parity decisions on the square with four different deletions."""

from collections import Counter, defaultdict

from ..fortyseven.common import get
from .heights import inclusion


def panel(I, F, H, labels):
    flags = sum(int(F[k][1]) << j for j, k in enumerate(I))
    masks = [
        [[int(H["rows"][dict(H["choices"][k])[s]][m], 16) for s in labels] for k in I]
        for m in (1, 2)
    ]

    def total(L):
        return inclusion([r for j, r in enumerate(L) if flags >> j & 1])

    x = total(masks[0])
    y = total(masks[1])
    assert y == inclusion(masks[1])
    state = {(flags, flags, 0): 1}
    witnesses = {(flags, flags, 0): []}
    for l, s in enumerate(labels):
        avail = Counter()
        first = {}
        for i in range(840 if s == 15 else 3):
            u, v = [
                sum(1 << p for p, t in enumerate(R) if t[l] >> i & 1) for R in masks
            ]
            key = (u, v, int(i != 0))
            avail[key] += 1
            first.setdefault(key, i)
        new = Counter()
        store = {}
        for (u, v, d), t in avail.items():
            for (p, q, e), w in state.items():
                a = p & u, q & v, d + e
                new[a] += t * w
                store.setdefault(a, [*witnesses[p, q, e], first[u, v, d]])
        state, witnesses = new, store
    assert sum(n for (p, q, d), n in state.items() if p) == x
    assert sum(n for (p, q, d), n in state.items() if q) == y
    assert sum(state.values()) == 840 * 3**8
    return state, witnesses, x, y


def run(times, inputs):
    S = get("fourbases", inputs)
    H = get("fourcolumns", inputs)
    F = S["frames"]
    by = defaultdict(list)
    for k, (i, e, X, Y) in enumerate(F):
        by[i].append(k)
    labels = sorted(dict(H["choices"][0]))
    assert len(labels) == 9
    hist = Counter()
    witness = {}
    profiles = Counter()
    for i in range(840):
        I = by[i]
        state, W, x, y = panel(I, F, H, labels)
        profiles[x, y] += 1
        for (p, q, d), m in state.items():
            a = 0 if p else (1 if q else (2 if I else 3))
            hist[d, a] += m
            if (d, a) not in witness:
                witness[d, a] = [
                    i,
                    W[p, q, d],
                    [k for j, k in enumerate(I) if q >> j & 1],
                ]
    total = [sum(hist[d, a] for d in range(10)) for a in range(4)]
    assert sum(total) == 840**2 * 3**8
    return {
        "labels": labels,
        "totals": total,
        "by_number": [[d, *[hist[d, a] for a in range(4)]] for d in range(10)],
        "by_frame": [[x, y, n] for (x, y), n in sorted(profiles.items())],
        "examples": [[d, a, *witness[d, a]] for d, a in sorted(witness)],
    }
