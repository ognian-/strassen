"""Verify the two-mark theorem for every length by closing a finite observer."""

from collections import Counter
from itertools import combinations

import numpy as np

from ..fiftythree._priority import assemble, swapcount
from ..fortyseven.common import get
from ._prioritysets import VARIANTS, Memory, build, catalog, signatures


def advance(state, x, y):
    # O allows any binary assignment. P is oriented from the low to the high
    # mark in one slot. B holds unordered, unequal endpoints of one exchange.
    O, P, B = state
    out = {x[u] for u in O} | {y[u] for u in O}
    pairs = {(x[u], y[u]) for u in O}
    swaps = {(min(y[u], x[v]), max(y[u], x[v])) for u, v in P if y[u] != x[v]}
    for f in (x, y):
        pairs.update((f[u], f[v]) for u, v in P)
        swaps.update((min(f[u], f[v]), max(f[u], f[v])) for u, v in B if f[u] != f[v])
    return tuple(sorted(out)), tuple(sorted(pairs)), tuple(sorted(swaps))


def alphabet(M):
    k = len(VARIANTS[M.mode])
    orders = [(M.codes[k * i], M.codes[k * i + 17]) for i in range(54)]
    symbols = list(dict.fromkeys(orders))
    freq = Counter(symbols.index(orders[j]) for j in assemble()[-1])
    return symbols, [freq[j] for j in range(len(symbols))]


def outcomes(M, states):
    def compare(v, O, B):
        return len({v[j] for j in O}) > 1, any(v[j] != v[t] for j, t in B)

    data = []
    for O, P, B in states:
        g, h = compare(M.graphs, O, B)
        x, y = compare(M.counts, O, B)
        data.append((len(O) > 1, g, x, bool(B), h, y))
    return data


def close(M, conditions):
    symbols, weights = alphabet(M)
    links = {i: M.T[:, i].tolist() for p in symbols for i in p}
    states = [((0,), (), ())]
    idx = {states[0]: 0}
    T = []
    for q in states:
        row = []
        for a, b in symbols:
            nxt = advance(q, links[a], links[b])
            if nxt not in idx:
                idx[nxt] = len(states)
                states.append(nxt)
            row.append(idx[nxt])
        T.append(row)
    data = outcomes(M, states)
    sizes = []
    distribution = Counter({0: 1})
    n = 0
    while True:
        n += 1
        D = Counter()
        for i, k in distribution.items():
            for j, h in zip(T[i], weights, strict=True):
                D[j] += h * k
        assert sum(D.values()) == 120**n
        numbers = [sum(k for j, k in D.items() if data[j][z]) for z in range(6)]
        for label, j in (("change", 0), ("permute", 3)):
            assert numbers[j] == sum(v**n * r for v, r in conditions[label]["powers"])
        if n >= 3:
            assert (
                numbers[0] == numbers[1] == numbers[2]
                and numbers[3] == numbers[4] == numbers[5]
            )
        sizes.append([n, len(D), *numbers])
        if D.keys() == distribution.keys():
            break
        distribution = D
    assert n > 3 and sizes[-1][1] == sizes[-2][1]
    return {"symbols": len(symbols), "states": len(states), "lengths": sizes}


def exceptions(M):
    # Compare every original mark, including ones outside the two-mark proof.
    m = len(VARIANTS[M.mode])
    a = np.asarray(M.codes).reshape(54, m)
    r = np.asarray([0, 17])
    s = M.T[0, a]
    pairs = M.T[s[:, None, :, None], a[None, :, None, :]]
    out = []
    for v in (M.A, M.graphs, M.counts):
        names = signatures(v)
        one = names[s]
        two = names[pairs]
        row = []
        for single, double in ((one, two), (one[:, r], two[:, :, r, :][:, :, :, r])):
            same = single.max(axis=1) == single.min(axis=1)
            sym = (double == double.swapaxes(2, 3)).all(axis=(2, 3))
            row.append(
                [np.where(~same)[0].tolist(), [int(x) for x in (~sym).sum(axis=1)], sym]
            )
        out.append(row)
    ledger = []
    for allmarks, binary in out:
        ledger.append([[len(q[0]), sum(q[1])] for q in (allmarks, binary)])
    assert all(ledger[0][j] == ledger[1][j] for j in range(2))
    failures = []
    for j in (0, 1):
        gap = out[2][j][2] & ~out[0][j][2]
        assert np.all(gap == gap.T)
        failures.append(
            {
                "single": sorted(set(out[0][j][0]) - set(out[2][j][0])),
                "swap": [[a, b] for a, b in combinations(range(54), 2) if gap[a, b]],
            }
        )
    return {"orders": ledger, "failures": failures}


def example(M):
    m = len(VARIANTS[M.mode])
    _, _, _, starts, P, _, sig = assemble()
    order = [96, 97, 96, 97, 102, 103, 104, 104, 93]
    cost = sum(swapcount(v, P[i])[0] for v, i in zip(starts, order, strict=True))
    assert cost == 5

    def read(w):
        h = 0
        for i, f in zip(order, w, strict=True):
            h = int(M.T[h, M.codes[sig[i] * m + f]])
        return M.counts[h]

    a, b = read([0] * 8 + [17]), read([17] + [0] * 8)
    assert a != b
    return [order, [sig[j] for j in order], cost, a, b]


def run(times, inputs):
    data = catalog(inputs)
    conditions = get("pairaccess", inputs)["mid"]
    out = {}
    with build("joinflags") as exe:
        for mode in ("mid", "recent", "first"):
            M = Memory(data, mode, exe)
            out[mode] = {
                **close(M, conditions),
                **exceptions(M),
                "threshold": example(M),
            }
    return out
