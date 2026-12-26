"""Verify every two-block branch against signed producers and actual service ties."""

from collections import Counter
from functools import cache

from ..fiftythree._expiry import PAY, actual
from ..fortyseven.common import get
from ._clauses import Table, catalog, contains, denied, deploy, serve
from ._tworange import positions


def run(times, inputs):
    A = catalog(get("rangebook", inputs))
    T = Table()
    valid = []
    bad = []

    @cache
    def physical(moves):
        return actual(positions(moves))

    for i, (k, w, p, moves) in enumerate(A):
        P = positions(moves)
        assert all(
            any(a <= j <= b and a <= x <= b and abs(j - x) <= r for a, b, r in w)
            for j, x in moves
        )
        if deploy(k, P):
            v = physical(moves)
            valid.append(i)
        else:
            bad.append(i)
    tests = 0
    results = []
    for j in bad:
        k, w, _p, moves = A[j]
        owed = T.bits(k)
        proofs = []
        for i in valid:
            h, win, _, _ = A[i]
            if not contains(w, win):
                continue
            if owed & T.bits(h):
                proofs.append(i)
                owed &= ~T.bits(h)
                if not owed:
                    break
        assert owed == 0, (k, w)
        results.append([j, proofs])
    # Each maximal request is replayed with the original physical names.
    counts = Counter()
    for i in valid:
        k, w, _, m = A[i]
        v = physical(m)
        for q in denied(k):
            order = serve(v, ((1 << 31) - 1) ^ q)
            assert sorted(order) == list(range(16))
            paid = sum(
                1 << (t + j) for t, j in PAY if v[t][0] > abs(v[order[j]][1]) - 8
            )
            assert not paid & ~q
            counts[q.bit_count(), paid.bit_count()] += 1
            tests += 1
    return {
        "inspected": len(A),
        "valid": valid,
        "replaced": results,
        "layouts": physical.cache_info().currsize,
        "checks": tests,
        "literal": sorted(counts.items()),
    }
