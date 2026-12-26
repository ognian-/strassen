"""Minimum disclosure after one erasure and the price of single-normal tests."""

from functools import cache

from ..fortyseven.common import get
from ._hitmenus import narrow
from ._reserve import ALL, STOP, P, bits, mask, quote, replacements, sums


def minimal(req):
    # Return one smallest action menu. Columns agreeing on uncovered
    # obligations are interchangeable at the same cap.
    W = narrow(req)
    if not W:
        return 0
    cols = {}
    for i, t in enumerate(W):
        for j in bits(t):
            cols[j] = cols.get(j, 0) | (1 << i)

    @cache
    def solve(left):
        if not left:
            return 0
        row = W[next(bits(left))]
        cols_here = {}
        for j in bits(row):
            cols_here.setdefault(cols[j] & left, j)
        pool = []
        for t in sorted(cols_here, key=lambda k: (-k.bit_count(), k)):
            if not any(t & u == t for u in pool):
                pool.append(t)
        return min(
            (solve(left ^ v) | (1 << cols_here[v]) for v in pool),
            key=lambda p: (p.bit_count(), p),
        )

    ans = solve((1 << len(W)) - 1)
    solve.cache_clear()
    assert all(t & ans for t in req)
    return ans


def compare(T, q, b, fresh, bill):
    V = [v for v in T if (v & b).bit_count() == q]
    R = replacements(b, q, V)
    assert quote(b, R, fresh) == bill
    assert all(x != STOP for x in R.values())
    A = [v & ~(1 << j) if fresh else v for j, v in R.items()]
    rates = []
    previous = None
    for p in sorted(set(P)):
        if p + sums(b) < bill:
            continue
        allow = mask(i for i, t in enumerate(P) if t <= p)
        true = minimal([a & allow for a in A])
        # Each (lost row, normal) separately gets to see a replacement.
        # This relaxation can use different ones on different normals
        # of the same loss.
        individual = minimal(
            [
                v & allow & ((ALL ^ b) if fresh else ((ALL ^ b) | (1 << j)))
                for v in V
                for j in bits(v & b)
            ]
        )
        counts = (true.bit_count(), individual.bit_count())
        assert counts[0] >= counts[1]
        if counts != previous:
            assert previous is None or all(u <= v for u, v in zip(counts, previous))
            rates.append([p, list(bits(true)), list(bits(individual))])
            previous = counts
    assert rates[0][0] + sums(b) == bill
    return rates


def run(times, inputs):
    result = get("returnflats", inputs)
    U = result["catalogue"]
    out = []
    for q, R in enumerate(result["front"], 1):
        for fresh, p in enumerate(R):
            A = [[b, compare(U, q, b, fresh, p["best"])] for b in p["ties"]]
            if not A:
                assert q == 8 and fresh
                continue
            best = [min(len(v[k][i]) for b, v in A) for k in (0, -1) for i in (1, 2)]
            out.append([q, fresh, best, A])
    return {"requirements": out}
