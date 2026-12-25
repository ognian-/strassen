"""Exact cost of fixed dated installations on complete acquisition labels."""

from functools import cache
from itertools import combinations

from ..fortyfive.versions import one
from ..fortynine.versions import old


def rows(i, q):
    ix = [0, 1, 2, 3, 4, 7, 5, 6]
    changes = [q["script"][j] for j in ix]
    ref = q["rows"][8:16]
    seen = {}
    control = []
    for j in ix:
        a = ref[j][:]
        label = j if a[3] < 0 else a[3]
        a[3] = seen.get(label, -1)
        seen.setdefault(label, len(control))
        control.append(a)
    K = tuple(j if t[3] < 0 else t[3] for j, t in enumerate(control))
    R = one((i, 1, 3, changes, control, 3))[-1]
    assert list(K) == [r[0] for r in R]
    return K, R


def allrows():
    return [rows(i, q) for i, q in enumerate(old("comparisons")["runs"])]


def prices(K, R):
    base = sum(r[1][0][1] for r in R)
    rates = {i: {tuple(sorted(t)): z for t, z in R[i][2][-1][0]} for i in set(K)}
    pool = {i: sorted(set(R[i][2][1] + list(R[i][2][2]))) for i in set(K)}

    @cache
    def step(k, h, work):
        if not work:
            return 0
        fee = -rates[k][h]
        return fee + min(
            sum(16 + (t.bit_count() + 1) // 2 for t in now)
            + step(k, tuple(sorted(h + now)), work[1:])
            for now in combinations([t for t in pool[k] if t not in h], work[0])
        )

    def cost(k, V, W):
        return step(k, (), tuple(w for v, w in zip(V, W) if v == k))

    def evaluate(V):
        dates = [{}, {}]
        live = [i for i in range(len(V)) if V[i] in V[i + 1 :]]
        for x in live:
            if x + 1 not in live:
                continue
            for a in (1, 2):
                for y in [None] + [j for j in live if j not in (x, x + 1)]:
                    W = [0] * 8
                    W[x : x + 2] = a, 3 - a
                    if y is not None:
                        W[y] = 1
                    bill = base + sum(cost(k, V, W) for k in pool)
                    for D in dates[int(y is not None) :]:
                        D[x + 1] = min(bill, D.get(x + 1, bill))
        return dates

    return evaluate
