"""Grouped minimax schedules and pointwise tests on new windows."""

from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as Q
from itertools import combinations

from ..fiftytwo.policies import candidates
from ._lottery import certify, frac, group, scan, score
from .common import old


def ledger(times, inputs):
    # Each worker compiles the two original physical cost checks privately.
    def job(j):
        return candidates(
            times.setdefault(j, {}), inputs, range(3952 + 32 * j, 5232, 320)
        )

    with ThreadPoolExecutor(max_workers=10) as pool:
        return sorted(z for order in pool.map(job, range(10)) for z in order)


def support(U):
    bad = sorted({sum(1 << j for j, v in enumerate(row) if v == 1) for _, row in U})
    keep = []
    for k in range(1, 16):
        for P in combinations(range(15), k):
            mask = sum(1 << j for j in P)
            if all(w & mask != mask for w in bad):
                keep.append(P)
        if keep:
            return [k, len(keep), keep[0], len(bad)]
    raise AssertionError


def assess(L):
    assert [(d, x) for d, x, _ in L] == [
        (d, x) for d in (4, 5) for x in range(3952, 5232, 32)
    ]
    A, M = group([row for row in L if row[1] < 4336])
    B, W = group([row for row in L if 4336 <= row[1] < 4592])
    X, H = group([row for row in L if 4592 <= row[1]])
    solutions = certify(M)
    for s, legacy in zip(solutions[:3], old("policies")["lottery"][3], strict=True):
        assert abs(s[-1] - legacy[3]) <= 1.0e-8
    for s in solutions:
        x = [Q(int(a), int(b)) for a, b in s[4]]
        S = s[2]
        s.append([scan(group, x, S) for group in (A, W, B, H, X)])
    P = [0, 6, 13, 14]
    w = [Q(1, 4)] * 4
    comparisons = []
    for G in [A, B, X]:
        v = [(idx, score(y, w, P)) for idx, y in G]
        fail = [idx for idx, u in v if u == 1]
        comparisons.append(
            [
                len(G),
                len(fail),
                fail[:10],
                scan(G, w, P),
                float(sum(float(u) for idx, u in v) / len(v)),
                support(G),
            ]
        )
    # Keep the active rows and exact width of each table for rechecking
    # every optimum versus the matching lower certificate.
    rows = sorted({tuple(row) for s in solutions for row in s[3]})
    witnesses = [(idx, list(map(frac, v))) for idx, v in M if idx in rows]
    return {
        "certificates": solutions,
        "rotations": comparisons,
        "strict": support(A + B + X),
        "active": witnesses,
        "fixed": [scan(G, w, P) for G in (M, W, H)],
    }


def run(times, inputs):
    return assess(ledger(times, inputs))
