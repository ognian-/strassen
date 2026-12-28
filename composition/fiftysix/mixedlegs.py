"""One triple supports both complementary and competing receipts."""

from itertools import pairwise

import numpy as np

from ..fiftyfive.threepasses import FEES, subsets
from ..fiftyfour._licenses import FIRST, N, physical
from ._cornerread import graph

OFFERS = ((FIRST, (26, 24), (1, 3)), (FIRST, (11, 0), (13, 3)))
LEGS = (((14, 0), (1, 24)), (None, (13, 0)))
HUB = 5


def census(D):
    assert D.max() == 4 and np.all(D[:, N] >= 1)
    pairs = []
    for a, d in np.argwhere(D[:, :N] == 4):
        b = (D[a, :N] == 2) & (D[:, d] >= 3)
        c = (D[a, :N] >= 3) & (D[:, d] == 2)
        n = int((D[:, :N][b][:, c] == 2).sum())
        pairs.append([int(a), int(d), n])
    assert len(pairs) == 16 and sum(r[2] for r in pairs) == 2584
    return pairs


def path(R, D, arcs, src, dst, tick):
    v = src
    out = []
    while v != dst:
        k = int(D[v, dst])
        options = []
        for w in np.flatnonzero(R.edges[v]):
            if w < N:
                if int(D[w, dst]) + tick == k:
                    options.append(int(w))
            elif dst == N and tick == k:
                options.append(int(w))
        for (x, y), t in arcs:
            if x == v and tick + t + int(D[y, dst]) == k:
                options.append(y)
        v = min(options)
        out.append(v)
        if v >= N:
            assert dst == N
            break
    return out


def evaluate(mode, tick, toll, patterns):
    R, _ = graph(mode)
    arcs = OFFERS[mode]
    assert all(R.D[e] == 2 for e in arcs) and R.kind[HUB] == 2
    comp, joint = LEGS[mode]
    V = subsets(R.D, arcs, tick, (0, toll, 0))
    seats = [(3, HUB), (HUB, N)]
    for e in [joint, *([comp] if comp else [])]:
        seats.extend([(HUB, e[0]), (e[1], HUB)])
    deltas = []
    for mask, D in enumerate(V):
        paid = [(e, toll * (i == 1)) for i, e in enumerate(arcs) if mask >> i & 1]
        assert np.array_equal(D, physical(R, paid, tick))
        assert all(D[x, y] == tick * R.D[x, y] for x, y in seats)
        x = int(tick * R.D[joint] - D[joint])
        y = int(tick * R.D[comp] - D[comp]) if comp else 0
        assert x == max(0, tick - toll) * (mask == 7)
        assert y == (
            0
            if not comp
            else tick
            if mask & 1
            else max(0, tick - toll)
            if mask & 2
            else 0
        )
        deltas.append([x, y])
    rows = []
    for m, r in patterns:
        receipts = [HUB, *([*comp, HUB] * m if comp else []), *([*joint, HUB] * r)]
        legs = list(pairwise([3, *receipts, N]))
        # The hub compels both paid inventory orders even when no arc is bought.
        stock = 2 * tick
        base = (len(R.prefix) + sum(int(R.D[i, j]) for i, j in legs)) * tick + 2 * stock
        scores = []
        for mask, D in enumerate(V):
            fee = sum(f * tick for i, f in enumerate(FEES) if mask >> i & 1)
            bill = (
                len(R.prefix) * tick
                + sum(int(D[i, j]) for i, j in legs)
                + 2 * stock
                + fee
            )
            scores.append(bill)
            assert bill == base - r * deltas[mask][0] - m * deltas[mask][1] + fee
        best = min(scores)
        wins = [i for i, v in enumerate(scores) if v == best]
        witnesses = []
        for mask in wins:
            paid = [(e, toll * (i == 1)) for i, e in enumerate(arcs) if mask >> i & 1]
            seq = [*R.prefix, 3]
            for i, j in legs:
                seq.extend(path(R, V[mask], paid, i, j, tick))
            moves = list(pairwise(seq))
            assert moves.count(FIRST[::-1]) == 1
            assert all(e in arcs or e == FIRST[::-1] or R.edges[e] for e in moves)
            assert best == tick * len(moves) + 2 * stock + toll * moves.count(
                arcs[1]
            ) + sum(f * tick for e, f in zip(arcs, FEES, strict=True) if e in moves)
            witnesses.append(seq)
        rows.append([m, r, base, scores, wins, witnesses])
    return [mode, tick, toll, deltas, rows]


def run(times, inputs):
    z = []
    for tick, toll in [(1, 0), (5, 1), (6, 1), (2, 1)]:
        z.append(
            evaluate(0, tick, toll, [(4, 1), (5, 1), (6, 1), (6, 2), (6, 3), (6, 4)])
        )
        z.append(evaluate(1, tick, toll, [(0, 4), (0, 5), (0, 6)]))
    R, _ = graph(1)
    return {"offers": OFFERS, "joint_and_competition": z, "coupled": census(R.D)}
