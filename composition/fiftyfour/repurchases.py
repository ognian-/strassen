"""Which observation forces a sixth order, and what must be discarded?"""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import factorial

from ..fiftythree._lottery import frac
from ..fortyseven.common import get
from ._window import fixed, schedule

ALL = (1 << 15) - 1


def bitset(t):
    return sum(1 << j for j in t)


def decode(m):
    return tuple(i for i in range(15) if (m >> i) & 1)


def covers(M, worst):
    return all(M & ~q for q in worst)


def strong(X):
    H = set(X)
    return tuple(sorted(q for q in H if all(q == r or q & ~r for r in H)))


@cache
def options(B, k):
    return [t for t in (bitset(z) for z in combinations(range(15), k)) if covers(t, B)]


def repair(M, B):
    for k in range(M.bit_count(), 16):
        V = options(B, k)
        if V:
            return min(V, key=lambda m: (M ^ m).bit_count())
    raise ValueError


def individual(book, m, fee):
    I = decode(m)
    costs = []
    effect = []
    totals = 0
    count = 0
    first = None
    for R in book:
        d, start, G = schedule(R)
        H = schedule(R, fee)[2] if fee else G
        for j, (A, B) in enumerate(zip(zip(*G), zip(*H))):
            a = max(A)
            b = max(1, a - min(A))
            val = sum(A[i] for i in I)
            v = sum(B[i] for i in I)
            assert v <= val
            costs.append(Fraction(a * len(I) - v, b * len(I)))
            effect.append(Fraction(val - v, b * len(I)))
            totals += val - v
            if val != v:
                count += 1
                if first is None:
                    first = [d, start, j, val - v]
    peak = max(costs)
    return [
        float(peak),
        frac(peak),
        count,
        totals,
        len(I),
        first,
        frac(max(effect)),
        sum(c >= 1 for c in costs),
    ]


def policy(old, F, book, M, O, mode):
    B = old
    n = M
    if mode == "foresight":
        n = O
    fee = total = (M ^ n).bit_count()
    rows = []
    for s, (W, A) in F.items():
        B = strong(B + W)
        hits = [q for q, m in A if m & n == n]
        R = individual(book[s], n, fee)
        if hits and mode in ("retain", "current"):
            p = repair(n, B if mode == "retain" else W)
        else:
            p = n
        if mode in ("retain", "foresight"):
            assert covers(p, B)
        if mode == "current":
            assert covers(p, W)
        q = (n ^ p).bit_count()
        rows.append([s, decode(n), fee, hits, R, decode(p), q, covers(p, B)])
        n = p
        fee = q
        total += q
    return [mode, total, sum(len(r[3]) for r in rows), rows]


def trajectory(old, F, M, order):
    B = old
    path = []
    cost = hits = 0
    current = M
    for k in order:
        W, A = F[k]
        B = strong(B + W)
        n = sum(current & m == current for q, m in A)
        next_m = repair(current, B)
        assert bool(n) == (current != next_m)
        cost += (current ^ next_m).bit_count()
        hits += n
        current = next_m
        path.append(decode(current))
    return [cost, hits, path]


def run(times, inputs):
    S = get("baskets", inputs)
    V = get("pricebook", inputs)["book"]
    old = strong(q for _, s, D, _ in S["windows"] if s < 5232 for q, c in D)
    historical = options(old, 5)
    M = bitset(fixed()[0][1])
    assert M == historical[0]
    F = {}
    book = {}
    active = []
    for s in range(5232, 5744, 32):
        A = [
            ([d, k, j], m)
            for d, k, C, L in S["windows"]
            if k == s
            for j, m in enumerate(L)
        ]
        W = strong(m for a, m in A)
        assert len(A) == 1024
        F[s] = W, A
        book[s] = [R for R in V if R[1] == s]
        if strong(W + old) != old:
            active.append(s)
    assert active == [5232, 5264]
    # The other fourteen windows add no condition after the historical
    # antichain, even if they arrive first. Their rotations cost no strikes.
    cases = []
    totals = []
    for order in (active, active[::-1]):
        A = [trajectory(old, F, m, order) for m in historical]
        totals.append(
            [[*key, v] for key, v in sorted(Counter(tuple(r[:2]) for r in A).items())]
        )
        cases.append(A)
    K = old
    widths = []
    for s, (W, A) in F.items():
        K = strong(W + K)
        if s in active:
            widths.append(
                [
                    s,
                    [decode(m) for m in options(K, 5)],
                    [decode(m) for m in options(K, 6)],
                ]
            )
    all6 = options(K, 6)
    assert (
        not options(K, 5) and [list(decode(m)) for m in all6] == S["tests"][-1][3][-1]
    )
    core = []
    for q in sorted(K, key=lambda q: (-q.bit_count(), q)):
        witness = min((d, s, L.index(q)) for d, s, C, L in S["windows"] if q in L)
        core.append([decode(q ^ ALL), witness])
    lower = next(
        t
        for t in combinations(range(len(core)), 6)
        if len({j for i in t for j in core[i][0]}) == sum(len(core[i][0]) for i in t)
    )
    prior = [(m, (M ^ m).bit_count()) for m in all6]
    O = min(all6, key=lambda m: (M ^ m).bit_count())
    assert len({m for m, c in prior if c == 1}) == 1
    trials = [
        policy(old, F, book, M, O, kind)
        for kind in ("constant", "retain", "current", "foresight")
    ]
    return {
        "core": core,
        "disjoint": lower,
        "old": [decode(m) for m in historical],
        "widths": widths,
        "orders": [active, active[::-1]],
        "multiplicity": factorial(16) // 2,
        "cases": cases,
        "scores": totals,
        "decisions": trials,
    }
