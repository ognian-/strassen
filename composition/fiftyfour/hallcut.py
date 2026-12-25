"""Capped Hall profiles. Direct response classes and partial or complete joins."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement, product
from math import comb

from ..fiftythree.intervals import check
from ._hall import (
    arc_count,
    partition,
    rank,
    representative,
    slots,
    states,
    to_rooks,
    update,
    words,
)


@cache
def count(left, seen, target, need):
    if left < target - seen + need:
        return 0
    if seen == target:
        return sum(
            comb(left, i) * (target - 1) ** (left - i) for i in range(need, left + 1)
        )
    return seen * count(left - 1, seen, target, need) + count(
        left - 1, seen + 1, target, need
    )


def code(m, n, t, index=None, word=None):
    """Bidirectional enumerative code in first-appearance order, live only."""
    assert (word is not None) ^ (index is not None)
    perm = {}
    need, k = m - n, n - t + 1
    w = []
    pos = 0 if index is None else index
    for i in range(m + 1):
        a = len(perm)
        oldest = min(perm, key=perm.get) if a == k else None
        for c in range(min(k, a + 1)):
            n1 = max(0, need - int(c == oldest))
            span = count(m - i, max(a, c + 1), k, n1)
            if pos < span if word is None else word[i] == c:
                assert span
                need = n1
                w.append(c)
                perm[c] = i
                break
            pos += -span if word is None else span
        else:
            raise ValueError("outside code")
    assert len(perm) == k and need == 0
    if index is None:
        return pos
    assert pos == 0
    return tuple(w)


def direct(F, m, n):
    V = {}
    f = n - len(F)
    for i in range(1, m + 1):
        for j in range(m, i - 1, -1):
            V[i, j] = min(
                V.get((i - 1, j), f),
                V.get((i, j + 1), f),
                j - i + 1 - sum(i <= l and r <= j for l, r in F),
            )
    if min(V.values()) < 0:
        return None
    return tuple(V[I] for I in slots(m))


def profile(R):
    return tuple(rank(R, *I) for I in slots(len(R)))


def combine(m, n, t, *rows):
    """Merge tables of independent sets of jobs, t jobs in total."""
    if any(a is None for a in rows):
        return None
    bounds = {
        I: sum(raw) - (len(rows) - 1) * (I[1] - I[0] + 1)
        for I, raw in zip(slots(m), zip(*rows, strict=True), strict=True)
        if I[1] - I[0] + 1 <= n
    }
    V = {}
    f = n - t
    for i in range(1, m + 1):
        for j in range(m, i - 1, -1):
            V[i, j] = min(
                V.get((i - 1, j), f), V.get((i, j + 1), f), bounds.get((i, j), f)
            )
    return None if min(V.values()) < 0 else tuple(V[I] for I in slots(m))


def audit(m, n):
    tally = Counter()
    W = slots(m)
    banks = [{} for _ in range(n + 1)]
    for w in words(m + 1):
        t = n - max(w)
        if t < 0 or arc_count(w) < m - n:
            continue
        i = len(banks[t])
        assert code(m, n, t, index=i) == w and code(m, n, t, word=w) == i
        V = profile(to_rooks(w))
        rep = representative(w, m - n)
        assert direct(rep, m, n) == V and len(rep) == t and V not in banks[t]
        banks[t][V] = rep
    counts = []
    data = {}
    for t, b in enumerate(banks):
        assert len(b) == states(m, n, t) == count(m + 1, 0, n - t + 1, m - n)
        counts.append(len(b))
        if m > 5:
            continue
        seen = {}
        signatures = {}
        for F in combinations_with_replacement(W, t):
            V = direct(F, m, n)
            data[F] = V
            A = [(i + n + 1 if i + n + 1 <= m else 0) for i in range(m)]
            ok = all(update(A, e) for e in F)
            assert V == (profile(A) if ok else None)
            assert V in b or V is None
            tally["raw"] += 1
            if V is not None:
                key = partition(A)
                assert code(m, n, t, word=key) < counts[-1]
            # Test all actual future multisets by an independent scheduler.
            bits = tuple(
                check(F + G, m + 1) for G in combinations_with_replacement(W, n - t)
            )
            tally["schedules"] += len(bits)
            assert seen.setdefault(V, bits) == bits
            assert signatures.setdefault(bits, V) == V
        assert len(seen) == len(signatures) == len(b) + int(t >= 2)
    if m <= 5:
        for i, j in product(range(1, n), repeat=2):
            if i + j > n:
                continue
            for A, B in product(banks[i].items(), banks[j].items()):
                assert data[tuple(sorted(A[1] + B[1]))] == combine(
                    m, n, i + j, A[0], B[0]
                )
                tally["joins"] += 1
        for i in range(1, n):
            for j in range(1, n - i):
                for A, B, C in product(
                    banks[i].items(), banks[j].items(), banks[n - i - j].items()
                ):
                    assert data[tuple(sorted(A[1] + B[1] + C[1]))] == combine(
                        m, n, n, A[0], B[0], C[0]
                    )
                    tally["ternary"] += 1
    return [m, n, counts, tally]


def run(times, inputs):
    return [audit(m, n) for m in range(1, 8) for n in range(1, m + 1)]
