"""Before one or two holes, choose one of the optimizers by a single message."""

import json
from itertools import combinations, combinations_with_replacement

from ._units import U
from .retune import compare, set_up

REQUIRES = ("tappairs",)
HOLES = [(), *((i,) for i in range(8)), *combinations(range(8), 2)]


def graph(w, board):
    X, L, R = board
    readings = []
    for holes in HOLES:
        u = [*w]
        for j in holes:
            u[j] = 0
        readings.append(X @ u)
    conflicts = []
    for i, x in enumerate(readings):
        for j, y in enumerate(readings):
            if j < i and any(a == j and b == i for a, b, *_ in conflicts):
                continue
            bad = compare(x, y, L, R)
            if bad is not None:
                conflicts.append([i, j, *bad])
    return conflicts


def variants(W, G):
    for w, C in zip(W, G, strict=True):
        for a in U:
            perm = [U.index(k * a % 30) for k in U]

            def rename(t, perm=perm):
                return HOLES.index(tuple(sorted(perm[j] for j in HOLES[t])))

            adj = [0] * len(HOLES)
            for i, j, *_ in C:
                p, q = rename(i), rename(j)
                adj[p] |= 1 << q
                adj[q] |= 1 << p
            out = [0] * 8
            for i, j in enumerate(perm):
                out[j] = w[i]
            yield out, adj


def color(B):
    F = (1 << len(HOLES)) - 1

    def assign(mark, left):
        if not left:
            return [[] for _ in B]
        E = left
        stop = len(B) + 1
        while E:
            bit = E & -E
            E ^= bit
            n = sum(bool(a & bit) for a in mark)
            if n == 0:
                return None
            if n < stop:
                stop = n
                pick = bit
        index = pick.bit_length() - 1
        for j, m in enumerate(mark):
            if not m & pick:
                continue
            child = mark[:]
            child[j] &= ~B[j][index]
            S = assign(child, left ^ pick)
            if S is not None:
                S[j].append(index)
                return S

    return assign(
        [F ^ sum(1 << j for j, t in enumerate(g) if t >> j & 1) for g in B], F
    )


def run(times, inputs):
    w = [q[0] for q in json.loads((inputs / "tappairs.json").read_text())["winners"]]
    board = set_up()
    G = [graph(t, board) for t in w]
    A = list(variants(w, G))
    assert len({tuple(t) for t, g in A}) == 24
    bills = []
    for k in range(1, 7):
        total = win = 0
        choices = {}
        for I in combinations_with_replacement(range(len(A)), k):
            total += 1
            P = color([A[i][1] for i in I])
            if P is None:
                continue
            win += 1
            choices.setdefault(len(set(I)), [I, [sorted(s) for s in P]])
        bills.append([k, total, win, sorted(choices.items())])
        if win:
            break
    assert win
    return {"laws": HOLES, "conflicts": G, "prices": bills}
