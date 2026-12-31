"""LX. When does the first unpromised aperture lose its calibration?"""

from math import gcd, pi

import numpy as np

from .measured import SPLIT, TICKS, phase, save


def farey(a, n, r):
    j = min(range(1, r + 1), key=lambda t: t * a % n)
    k = min(range(1, r + 1), key=lambda t: -t * a % n)
    assert j + k > r
    p = j * a // n
    q = k * a // n + 1
    assert j * q - k * p == 1 and p * n < j * a and q * n > k * a
    return j, k


def swap(z, ori, s):
    A = np.eye(len(z), dtype=complex)
    i, j = z.index(ori[0]), z.index(ori[1])
    h = (1 - np.exp(1j * pi * s)) / 2
    for v in (0, len(z) // 2):
        a, b = (i + v) % len(z), (j + v) % len(z)
        A[a, a] = A[b, b] = 1 - h
        A[a, b] = A[b, a] = h
    return A


def first(a, n, r):
    # The pair interpolation is evaluated *once*, then translated as a
    # whole. Inspect the literal word in overlapping shifted corrections.
    u, v = farey(2 * a % n, n, r)
    J = u + v
    h = n // 2
    starts = [i * a % n for i in range(J + 1)]
    z = sorted(starts + [(x + h) % n for x in starts])
    assert len(set(z)) == len(z)
    D = np.array([[float(0 < (e - s) % n <= h) for e in z] for s in starts])

    def pair(t, i):
        x = starts[t]
        gap = min((starts[j] - x) % h for j in range(i + 1, i + r + 1))
        return x, (x + gap) % n

    defects = []
    for s in (0.25, 0.5):
        old = np.eye(len(z), dtype=complex)
        transported = [np.diag(d) for d in D[: r + 1]]
        for j in range(r + 1, J + 1):
            t = j - r - 1
            old = old @ swap(z, pair(t, t), s) @ swap(z, pair(j, t), s)
            Q = (old * D[j]) @ old.conj().T
            assert np.max(abs(Q @ Q - Q)) < 1e-10
            # Every previous projected joint cell, not just the means.
            for i, P in enumerate(transported):
                comm = np.linalg.svd(P @ Q - Q @ P, compute_uv=False)[0]
                if j == J and i == 0:
                    trace = np.trace(P @ Q).real - D[0] @ D[j]
                    defects.append([round(float(trace), 10), round(float(comm), 10)])
                    assert comm > 0.1
                else:
                    assert comm < 1e-10
            transported.append(Q)
            # The last verification processes every bit atom.
            if j == J - 1:
                cells = np.unique(D[: j + 1].T, axis=0)
                assert len(cells) == len(z) - 2
                for w in cells:
                    A = np.eye(len(z), dtype=complex)
                    for i, c in enumerate(w):
                        A = (A @ transported[i]) if c else A - A @ transported[i]
                    assert (
                        abs(np.trace(A) - np.all(D[: j + 1].T == w, axis=1).sum())
                        < 1e-8
                    )
    return {
        "promise": r,
        "neighbours": [u, v],
        "first": J,
        "errors": defects,
        "m": min(min(x % h, -x % h) / n for x in starts[1:]),
    }


def finite(s, d):
    # Exact finite smooth control after adjoining its own half-turn group.
    size = d * 2 // gcd(d, 2)
    a = s * size // d
    cells = [
        [(i - j * a) % size < size // 2 for i in range(size)] for j in range(2 * d)
    ]
    assert cells[:d] == cells[d:]
    F = np.fft.fft(np.eye(size), norm="ortho")
    P = np.roll(np.eye(size), a, axis=0)
    K = (F * np.exp(1j * pi * 0.6 * np.arange(size) / size)) @ F.conj().T
    assert np.max(abs(P @ K - K @ P)) < 1e-12
    Q = K @ np.diag(cells[0]) @ K.conj().T
    for w in cells[1:]:
        Q = P @ Q @ P.T
        assert np.max(abs(Q - K @ np.diag(w) @ K.conj().T)) < 1e-12
    return {"length": d, "cells": size, "words": len(set(zip(*cells, strict=True)))}


def dyadic(order):
    from collections import Counter
    from fractions import Fraction as Q
    from itertools import pairwise

    # Reflect the uniform doubled angle at 1/2. Condition on masks
    # 2,4,8,..., omitting 1. In y=2*min(x,1-x) the cells are dyadic.
    cuts = sorted({Q(2 * u, d) for d in range(1, order + 1) for u in range(1 + d // 2)})
    labels = [u.denominator * (1 if u.numerator % 2 == 0 else 2) for u in cuts]
    laws = Counter()
    for i, (l, h) in enumerate(pairwise(cuts)):
        J = labels[i] + labels[i + 1]
        laws[J] += h - l
    assert sum(laws.values()) == 1
    changes = [
        cuts[i] for i in range(1, len(cuts) - 1) if labels[i - 1] != labels[i + 1]
    ]
    rates = []
    for depth in range(13):
        B = 2**depth
        undecided = len({int(v * B) for v in changes if (v * B).denominator > 1})
        lower = B - sum(int(a * B) for a in laws.values())
        assert undecided >= lower
        if order == 4:
            assert undecided == lower == 1
        rates.append([undecided, lower])
    return {
        "changes": list(map(str, changes)),
        "law": {k: str(v) for k, v in laws.items()},
        "cells": rates,
    }


def decision(depth):
    from bisect import bisect
    from fractions import Fraction as Q
    from functools import cache
    from itertools import pairwise

    n = 2**depth
    cuts = sorted({Q(2 * u, d) for d in range(1, 9) for u in range(1 + d // 2)})
    D = [c.denominator * (1 if c.numerator % 2 == 0 else 2) for c in cuts]
    g = {Q(0), Q(1)}
    for c in cuts:
        k = int(n * c)
        t = n * c - k
        g.add(t if k % 2 == 0 else 1 - t)
    trials = []
    for l, h in pairwise(sorted(g)):
        t = (l + h) / 2
        row = []
        for i in range(n):
            x = (i + (t if i % 2 == 0 else 1 - t)) / n
            j = bisect(cuts, x)
            row.append(D[j - 1] + D[j])
        trials.append((h - l, row))
    probes = [
        sum(1 << j for j in range(n) if (j ^ (j >> 1)) & (1 << k)) for k in range(depth)
    ]

    def total(answers):
        groups = {}
        for i, t in enumerate(answers):
            groups[t] = groups.get(t, 0) | (1 << i)
        colors = [groups[t] for t in answers]

        @cache
        def go(S):
            if S & ~colors[(S & -S).bit_length() - 1] == 0:
                return 0
            return S.bit_count() + min(
                go(S & m) + go(S & ~m) for m in probes if 0 < (S & m) < S
            )

        return go

    domain = (1 << n) - 1
    oracle = [(w, total(row)) for w, row in trials]
    lower = sum(w * t(domain) for w, t in oracle) / n
    decision_words = list(zip(*(row for _, row in trials), strict=True))
    upper = Q(total(decision_words)(domain), n)
    tail = Q(2 * sum(len(set(row)) > 1 for row in decision_words), n)
    assert lower <= upper and tail == Q(14, n)
    ambiguous = sum(1 << j for j, row in enumerate(decision_words) if len(set(row)) > 1)

    @cache
    def adaptive(S):
        extra = (S & ambiguous).bit_count()
        after = sum(w * t(S) for w, t in oracle)
        if extra == 0 and after == 0:
            return 0
        ans = S.bit_count() + min(
            [extra + after]
            + [adaptive(S & m) + adaptive(S & ~m) for m in probes if 0 < (S & m) < S]
        )

        # One varying profile forces a nondyadic answer probability.
        return max(ans, 2 * S.bit_count()) if extra == 1 else ans

    coupled = Q(adaptive(domain), n)
    assert lower + tail <= coupled <= upper + tail

    def entropy(t):
        # Expected number of fair bits to classify a set of mass t.
        d = t.denominator
        if d & (d - 1):
            return Q(2)
        return 2 - Q(2, d)

    def tail_branch(bit, side):
        b = 1 << bit
        weights = [0] * len(trials)
        cuts = sorted(g | {Q(j, b) for j in range(1, b)})
        for l, h in pairwise(cuts):
            u = (l + h) / 2
            i = int(b * u)
            if ((i ^ (i >> 1)) % 2) == side:
                weights[bisect(sorted(g), u) - 1] += 2 * (h - l)
        assert sum(weights) == 1
        future = {}
        for i, row in enumerate(decision_words):
            if len(set(row)) > 1:
                mass = sum(w for w, x in zip(weights, row, strict=True) if x == row[0])
                future[1 << i] = entropy(mass)

        order_bits = [73, 74, 86, 85]
        special = sum(1 << p for p in order_bits)
        if (depth, bit, side) == (7, 1, 1):
            # Analytic two-comparison certificate in the angle chapter.
            assert [i ^ (i >> 1) for i in order_bits] == [109, 111, 125, 127]
            assert {Q(6, 7), Q(2, 3)} <= g
            for (l, h), (_, row) in zip(pairwise(sorted(g)), trials, strict=True):
                if l >= Q(1, 2):
                    y = 2 - l - h
                    assert [row[i] - 10 for i in order_bits] == [
                        y < Q(2, 7),
                        0,
                        1,
                        y > Q(2, 3),
                    ]

        @cache
        def post(S):
            if (depth, bit, side, S) == (7, 1, 1, special):
                return 12
            price = sum(w * t(S) for w, (_, t) in zip(weights, oracle, strict=True))
            if not price and not any(U & S and p for U, p in future.items()):
                return 0
            direct = price + sum(max(0, p - 1) for U, p in future.items() if U & S)
            return S.bit_count() + min(
                [direct]
                + [post(S & m) + post(S & ~m) for m in probes if 0 < (S & m) < S]
            )

        return post

    branches = [(tail_branch(j, 0), tail_branch(j, 1)) for j in range(1, 8)]
    prefix = total(decision_words)

    @cache
    def sharp(S):
        extra = (S & ambiguous).bit_count()
        easy = adaptive(S)
        if easy == prefix(S) + 2 * extra:
            return easy
        late = Q(63, 32) * extra + sum(w * t(S) for w, t in oracle)
        infer = [Q(left(S) + right(S), 2) for left, right in branches]
        ans = S.bit_count() + min(
            [late, *infer]
            + [sharp(S & m) + sharp(S & ~m) for m in probes if 0 < (S & m) < S]
        )

        return max(ans, easy)

    tight = Q(sharp(domain), n)
    assert coupled <= tight <= upper + tail
    return {
        "block": depth,
        "tight": str(tight),
        "lower": str(lower + tail),
        "charged": str(coupled),
        "upper": str(upper + tail),
    }


if __name__ == "__main__":
    save(
        {
            "decision": [decision(t) for t in range(4, 8)],
            "masks": {k: dyadic(k) for k in (4, 8)},
            "split": {
                p: [first(phase(p)[0], TICKS, r) for r in range(1, 13)] for p in SPLIT
            },
            "finite": {
                f"{s}/{d}": finite(s, d)
                for s, d in [(1, 2), (1, 3), (1, 4), (2, 5), (2, 15), (5, 21)]
            },
        }
    )
