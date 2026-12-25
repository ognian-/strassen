"""Reach the simultaneous cut and opening floors by four fixed charged prefixes."""

import json
from itertools import product

import numpy as np

from ..fortysix.compiler import model
from ._forests import CLUSTERS, ROOTS, axes, edit, expand, leaves, number, tree
from .radii import physical


def atom(t, i):
    for G, r in zip(CLUSTERS, ROOTS, strict=True):
        if i in G:
            return (r, *leaves(tree(t, i, G)))
    return (i,)


def lookup(t):
    d = {atom(t, i): i for i in range(1, 67)}
    assert len(d) == 66
    return d


def pairings():
    def includes(x, leaves):
        return len(x) == 2 and (x == leaves or any(includes(v, leaves) for v in x))

    return [
        [j for j, x in enumerate(axes()[0]) if includes(x, ((k,), (v,)))]
        for k, v in [(37, 41), (41, 49)]
    ]


def transport(p, k, C):
    moves, t = edit(k)
    codes = lookup(t)
    prefix = [codes[v] for v in p]
    ops, left, _, users = model(t, 0)
    # All products are now available. Always take the first ready gate.
    P = prefix[:]
    for i in P:
        assert left >> i & 1 and not ops[i] & left
        left ^= 1 << i

    def load(u):
        return sum(not b & u and bool(r & (u | 1)) for b, r in users.items())

    suffix = [load(left)]
    while left:
        i = next(i for i, v in ops.items() if left >> i & 1 and not left & v)
        left ^= 1 << i
        P.append(i)
        suffix.append(load(left))
    assert max(suffix) <= 14
    q, _U, _V = physical(t, tuple(P))
    assert q == C
    return [number(k), len(moves), suffix]


def run(times, inputs):
    z = json.loads((inputs / "forests.json").read_text())
    W = expand(z["index"])
    winners = set(np.flatnonzero(W.min(1) == 72).tolist())
    rows = []
    for h, l in product(range(2), repeat=2):
        J = [9, 3][h]
        K = [[12, 97, 98], [14, 103, 104]][h]
        F = pairings()[l]
        B = [(48, 24, 8, 6), (49, 23, 8, 5)][l]
        # A sum is specified by its output tree and its set of leaves.
        first = [
            [
                20,
                22,
                44,
                46,
                47,
                (55, 44, 47),
                (59, 44, 46),
                27,
                45,
                (59, 44, 45, 46),
                23,
                38,
                39,
                (65, 38, 39),
                40,
                41,
                48,
                26,
                36,
                (61, 36, 40),
                (65, 36, 38, 39),
            ],
            [
                23,
                26,
                36,
                39,
                40,
                (61, 36, 40),
                (65, 36, 39),
                27,
                38,
                (65, 36, 38, 39),
                20,
                45,
                46,
                (59, 45, 46),
                47,
                41,
                48,
                22,
                44,
                (55, 44, 47),
                (59, 44, 45, 46),
            ],
        ][h]
        tail = [
            [
                24,
                31,
                37,
                (66, 37, 41),
                19,
                28,
                29,
                30,
                33,
                21,
                35,
                25,
                32,
                34,
                42,
                43,
                49,
            ],
            [
                29,
                35,
                19,
                33,
                49,
                (66, 41, 49),
                53,
                24,
                31,
                37,
                28,
                30,
                21,
                25,
                32,
                34,
                42,
                43,
            ],
        ][l]
        path = [(x,) if isinstance(x, int) else x for x in first + tail]
        checks = []
        for i, k in product(F, K):
            q = (i, 2, k, 2, J)
            assert np.array_equal(
                np.flatnonzero(W[number(q)] == 72),
                [1, 3, 16, 17] if h == 0 else [4, 7, 13, 14],
            )
            checks.append(transport(path, q, B))
            winners.remove(number(q))
        rows.append([h, l, F, K, J, first, tail, B, checks])
    assert not winners
    return rows
