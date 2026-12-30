"""Cubic address obstruction and square-with-tail toggles."""

from collections import Counter
from functools import reduce
from itertools import combinations
from operator import xor

import numpy as np

from ..fiftysix.axischarge import characters, lift
from ..fiftysix.commonorbit import directed, signvec, support, transfers
from ..fortyseven.common import past


def rank(v):
    B = {}
    for x in v:
        while x and x.bit_length() in B:
            x ^= B[x.bit_length()]
        B[x.bit_length()] = x
    return len(B) - int(0 in B)


def common(labels):
    words = [int(w[j:] + w[:j], 2) for w in labels.values() for j in range(42)]
    assert all(x.bit_count() == 21 for x in words)
    assert rank([x ^ words[0] for x in words]) == 41
    # Polynomial coordinate of the derivative in the raw top direction.
    tests = []
    for d in range(7):
        V = []
        for i in range(64):
            if i.bit_count() > d:
                continue
            u = reduce(xor, (1 << (x % 42) for x in range(64) if x & i == i), 0)
            V.append(u)
        tests.append([d, rank(V), rank(V + [(1 << 42) - 1])])
    full = []
    for j in range(42):
        full.append([support(signvec(w, j, 64)) for w in labels.values()])
    return tests, full


def run():
    T = transfers()
    out = []
    W = characters(64)
    P = sorted(
        {
            tuple(sorted([x, x ^ a, x ^ b, x ^ a ^ b, x ^ c]))
            for x in range(64)
            for a, b in combinations([1 << j for j in range(6)], 2)
            for c in [1 << j for j in range(6)]
            if c not in (a, b)
        }
    )
    for name, n, rows in past(56, "axischarge"):
        if name != "01022313324" or n != 64:
            continue
        for i, j, odd, _, _, one, two, *_ in rows:
            if i != 7 or j not in (0, 7):
                continue
            h = signvec(T[name][i], j, 64)
            assert odd and not two
            A = W * np.array(h, dtype=np.int16)[:, None]
            v = np.count_nonzero(A.sum(0) - 2 * A[np.array(P)].sum(1), axis=1)
            best = min(
                (directed(lift(64, set(P[t]))), P[t])
                for t in np.flatnonzero(v == v.min())
            )
            # Majority after factoring off an axial character on every
            # two-dimensional coordinate fibre. Check the actual support.
            flips = {
                0: [1, 4, 5, 6, 9, 15, 28, 34, 37, 38, 39, 42, 61],
                7: [2, 8, 10, 21, 25, 29, 32, 35, 38, 41, 42, 43, 46],
            }[j]
            paid = directed(lift(64, set(flips)))
            final = support([-u if k in flips else u for k, u in enumerate(h)])
            assert final < one[1]
            out.append(
                [
                    i,
                    j,
                    one,
                    sorted(Counter(v.tolist()).items()),
                    best,
                    flips,
                    paid,
                    final,
                ]
            )
    stock = past(57, "observations")["harmonics"]["common"]["address"]
    return {"exchange": common(T["labels"]), "B": out, "stock": improve(stock)}


def improve(stock):
    a = stock.copy()
    history = [directed(a)]
    for _ in range(10):
        first = len(history)
        for i in range(128):
            for j in range(i + 11, 64 * (i // 64 + 1), 11):

                def score(i=i, j=j):
                    return [
                        2
                        * sum(
                            (a[u] ^ a[u ^ (1 << k)]).bit_count()
                            for u in (i, j)
                            for k in range(7)
                        ),
                        sum(
                            (a[u] ^ a[(u + h) % 128]).bit_count()
                            for u in (i, j)
                            for h in (-1, 1)
                        ),
                    ]

                x, y = score()
                a[i], a[j] = a[j], a[i]
                v, w = score()
                if v <= x and w <= y and v + w < x + y:
                    f, s = history[-1]
                    history.append([f + v - x, s + w - y])
                else:
                    a[i], a[j] = a[j], a[i]
        if len(history) == first:
            break
    assert directed(a) == history[-1]
    assert all(
        stock.index(v) // 64 == i // 64 and stock.index(v) % 64 % 11 == i % 64 % 11
        for i, v in enumerate(a)
    )
    return [history, a]
