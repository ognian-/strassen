"""Known positive prediction orbits with changing zero runs, on actual bytes."""

from fractions import Fraction
from itertools import product

import numpy as np

from ..fiftyseven._runio import G, L, grammar, price
from ..liv_pilot.frames import VALUES


def orbits(chart):
    states, A = grammar(chart)
    seen = set()
    for i in range(len(A)):
        positions = []
        while i not in positions:
            positions.append(i)
            i = A[i][states[i][1]]
        positive = tuple(
            VALUES[states[j][1] - 1] for j in positions[positions.index(i) :]
        )
        seen.add(min(positive[k:] + positive[:k] for k in range(len(positive))))
    return sorted(seen)


def transitions(positive, gaps, tell):
    """Emit (tail, head, byte, offline charge) on a finite graph."""
    z = []
    for i, x in enumerate(positive):
        j = (i + 1) % len(positive)
        if tell:
            for n in gaps:
                a = (i, 0)
                for k in range(1, n + 1):
                    b = (i, k, n)
                    z.append((a, b, 0, int(k == 1)))
                    a = b
                z.append((a, (j, 0), x, 4))
        else:
            for k in range(max(gaps)):
                z.append(((i, k), (i, k + 1), 0, int(k == 0)))
            for n in gaps:
                z.append(((i, n), (j, 0), x, 4))
    return z


def solve(chart, positive, gaps, preview, allow=True, tell=False):
    """One step for each byte, including the forced continuation of a pair."""
    S, A = grammar(chart)
    edges = transitions(positive, gaps, tell)
    pairs = [
        (i, j)
        for i, (_, a, *_) in enumerate(edges)
        for j, (b, *_) in enumerate(edges)
        if a == b
    ]
    head, tail = np.asarray(pairs).T
    starts = np.searchsorted(head, np.arange(len(edges)))
    assert np.array_equal(head[starts], np.arange(len(edges)))
    charge = np.array([c for _, _, x, c in edges])[:, None]
    labels = np.array([x for _, _, x, c in edges])
    A = np.array(A)

    def table(X, w):
        t = {
            int(x): [[price(q, int(x), w, j) for j in range(10)] for _, q in S]
            for x in np.unique(X)
        }
        return np.array([t[x] for x in X])

    singles = table(labels, 1)
    if preview:
        double = table(256 * labels[head] + labels[tail], 2)
        if not allow:
            double[labels[head] > 0] = 10**7
    V = np.zeros((len(edges), len(S)), dtype=np.int64)
    Q = V.copy()
    seen = {}

    def worst(vals):
        return np.maximum.reduceat(vals, starts, axis=0)

    for k in range(1025):
        d = int(V.min())
        tag = (V - d).tobytes() + ((Q - d).tobytes() if preview else b"")
        if tag in seen:
            r, initial = seen[tag]
            return [r, k, d - initial, str(Fraction(d - initial, k - r))]
        seen[tag] = k, d
        if not preview:
            V = (singles + worst(V[tail])[:, A]).min(axis=2) - charge
        else:
            one = (singles[head] + V[tail][:, A]).min(axis=2)
            two = (double + Q[tail][:, A]).min(axis=2)
            V, Q = worst(np.minimum(one, two)) - charge, worst(V[tail]) - charge
    return ["cap", 1024]


def run(times, inputs):
    result = []
    for chart in (L, G):
        for orbit, gaps in product(
            orbits(chart), [(0, 1, 3), (0, 3), (1, 3), (0, 1), (3,)]
        ):
            prices = [
                solve(chart, orbit, gaps, d, allow, tell)
                for d, allow, tell in (
                    (0, False, False),
                    (1, True, False),
                    (1, False, False),
                    (0, False, True),
                    (1, True, True),
                )
            ]
            result.append([chart, orbit, gaps, prices])
    return result
