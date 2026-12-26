"""Independent paths with named receipts, installations, inventory and final delivery."""

from collections import Counter
from heapq import heappop, heappush
from itertools import pairwise

import numpy as np

from ..fortyseven.common import get
from ._licenses import FIRST, OFFERS, N, classes, panel
from .legprices import one_cost, rates


def search(R, arc, sequence, charges, repeat):
    tick, f, g, p, q, stock = charges
    lst = tuple(int(x) for x in sequence)
    y = FIRST[0]

    def collect(i, u):
        if i < len(lst) and lst[i] == u:
            i += 1
            if not repeat:
                while i < len(lst) and lst[i] == u:
                    i += 1
        return i

    allowed = [[(int(v), 0, tick) for v in np.flatnonzero(row)] for row in R.edges]
    for j, ((u, v), tau) in enumerate(((FIRST, p), (arc, q))):
        allowed[u].append((v, 1 << j, tick + tau))
    initial = (y, 0 if repeat else collect(0, y), 0, 1)
    cost = {initial: len(R.prefix) * tick + stock}
    pred = {}
    Q = [(cost[initial], initial)]
    scores = {}
    while Q:
        bill, s = heappop(Q)
        if bill != cost[s]:
            continue
        u, i, j, k = s
        for v, h, step in allowed[u]:
            # A terminal has no outgoing step.
            if v >= N and i != len(lst):
                continue
            m = max(k, int(R.kind[v]))
            add = 0 if not h or h & j else f if h == 1 else g
            d = bill + step + add + stock * (m - k)
            w = (v, collect(i, v), h | j, m)
            if d >= cost.get(w, 10**18):
                continue
            cost[w] = d
            pred[w] = s
            if v >= N:
                key = w[2:]
                scores[key] = min(scores.get(key, (10**18,)), (d, w))
            else:
                heappush(Q, (d, w))
    # For every subset of available labels, solve with the actual fee
    # charged only on first use. Retain the minimum with each inventory.
    prices = [
        [
            min(
                (a for (j, m), (a, s) in scores.items() if not j & ~h and k == m),
                default=None,
            )
            for k in (1, 2)
        ]
        for h in range(4)
    ]
    best, s = min(scores.values())
    state = s
    path = [state[0]]
    while state in pred:
        state = pred[state]
        path.append(state[0])
    path = R.prefix + tuple(reversed(path))
    assert path[0] in R.seed and path[-1] >= N and all(x < N for x in path[:-1])
    moves = Counter(pairwise(path))
    assert moves[FIRST[::-1]] == 1
    assert all(R.edges[e] or e in (FIRST, FIRST[::-1], arc) for e in moves)
    assert best == tick * (len(path) - 1) + moves[FIRST] * p + moves[arc] * q + f * (
        moves[FIRST] > 0
    ) + g * (moves[arc] > 0) + stock * (1 + int(2 in R.kind[list(path)]))
    return prices, best, path


def model(R, arc, name, sequence, charges, repeat):
    tick, f, g, p, q, stock = charges
    C = classes(R, arc)
    y = FIRST[0]
    legs = list(pairwise([y, *sequence, N]))
    base = tick * (
        len(R.prefix) + sum(int(R.D[i, j]) + 2 * (repeat and i == j) for i, j in legs)
    )
    m = 1 + int(any(R.kind[x] for x in sequence))
    price = base + stock * m
    decisions = []
    U = None
    for flags in range(4):
        t = rates(tick, p if flags & 1 else tick, q if flags & 2 else tick)
        net = sum(int(t[C[e]]) for e in legs)
        decisions.append(price - net + f * (flags & 1) + g * bool(flags & 2))
    if name == "escape" and m == 2 and all(R.kind[x] != 2 for x in sequence):
        valid, L, left, right = one_cost(R, arc)
        assert all(valid[e] for e in legs)
        U = (
            base
            + stock
            + f
            + g
            + sum(int(L[e]) * tick + int(left[e]) * p + int(right[e]) * q for e in legs)
        )
        decisions[3] = min(decisions[3], U)
    return decisions, U, price, [int(C[e]) for e in legs]


def run(times, inputs):
    result = get("legprices", inputs)
    samples = []
    for i in range(2):
        R = panel(i)
        assert len(result["physical"][i][1]) == 4
        for name, arc in OFFERS[i].items():
            C = classes(R, arc)
            neutral = next(k for k in range(N) if not C[:, k].any() and not C[k].any())
            lists = []
            for j in range(1, 6):
                V = np.argwhere(C[:, :N] == j)
                if V.size:
                    a, b = map(int, V[0])
                    lists.append((neutral, a, b))
            example = {
                "series": [(14, 24), (0,)],
                "escape": [(13, 26), (2, 11)],
                "apart": [(11, 16, 34), (11, 4, 12)],
                "parallel": [(11, 4, 12), (11, 2, 11)],
            }[name][i]
            streams = [
                (),
                example,
                (FIRST[0], FIRST[0], 11, 11),
                *lists,
                tuple(x for t in lists for x in t),
            ]
            for j, w in enumerate(streams):
                repeats = [False, True] if j == 2 else [False]
                for repeat in repeats:
                    for fees in (
                        (4, 1, 1, 0, 0, 8),
                        (5, 3, 7, 2, 1, 0),
                        (7, 0, 2, 8, 2, 13),
                    ):
                        D, U, base, types = model(R, arc, name, w, fees, repeat)
                        scores, best, path = search(R, arc, w, fees, repeat)
                        for h in range(4):
                            low = min(a for a in scores[h] if a is not None)
                            assert low == min(D[t] for t in range(4) if not t & ~h)
                        if U is not None:
                            assert scores[3][0] == U
                        assert min(D) == best and D[0] == base
                        record = [i, name, j, w, repeat, fees, types, D, U, scores]
                        if j == 1:
                            record.append(path)
                            if fees[0] == 4:
                                assert D[3] < min(D[:3])
                                if name in ("series", "escape"):
                                    assert D[1] >= base and D[2] >= base
                                if name == "escape":
                                    assert not any(types)
                        samples.append(record)
    return {"runs": samples}
