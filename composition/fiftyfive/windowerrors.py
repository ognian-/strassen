"""One damaged bit in advice alone, or in the advice and answer together."""

from collections import Counter
from functools import reduce
from itertools import combinations
from operator import xor

from ..fiftyfour.dateadvice import D
from .windowcost import WINDOWS

BALL = [sum(1 << j for j in range(64) if (i ^ j).bit_count() <= 1) for i in range(64)]


def linear(n, syndrome=0):
    return [
        word
        for word in range(1 << n)
        if reduce(xor, (i + 1 for i in range(n) if (word >> i) & 1), 0) == syndrome
    ]


def four():
    # A query cannot help four earlier messages. Translate the first
    # centre to zero and inspect all sets of four isolated centres.
    def perfect(Q):
        return not Q or any(
            BALL[Q[0]] & BALL[y] and perfect(Q[1:i] + Q[i + 1 :])
            for i, y in enumerate(Q[1:], 1)
        )

    result = Counter()
    room = [x for x in range(64) if x.bit_count() >= 3]
    for v in combinations(room, 3):
        barriers = sum(BALL[x] for x in (0, *v))
        if barriers.bit_count() != 28:
            continue
        Q = [x for x in room if not BALL[x] & barriers]
        assert len(Q) <= 8 and len(Q) % 2 == 0 and perfect(Q)
        result[len(Q)] += 1
    return [list(z) for z in sorted(result.items())]


def two():
    # When a service reply is also vulnerable, distinct centres at
    # distance >=2 are compulsory. Two isolated messages suffice.
    trials = []
    for d in range(3, 7):
        blocked = BALL[0] | BALL[(1 << d) - 1]
        Q = [p for p in range(64) if not BALL[p] & blocked]
        best = []
        calls = 0

        def search(P, X, single, double):
            nonlocal best, calls
            calls += 1
            if len(P) + len(X) <= len(best):
                return
            if len(X) > len(best):
                best = X
            for i, k in enumerate(P):
                b = BALL[k]
                assert not double & b
                occupied = double | (b & single)
                cand = [
                    p for p in P[i + 1 :] if not (b >> p) & 1 and not BALL[p] & occupied
                ]
                search(cand, [*X, k], single | b, occupied)

        search(Q, [], 0, 0)
        assert len(best) < 11
        trials.append([d, len(Q), len(best), best, calls])
    return trials


def question(window, causal, u, v):
    a, b = window
    j = max(a, u)
    return j if j <= b and j < v and (not causal or j == u) else None


def certify(words, n, w, causal, joint):
    shared = 0
    for received in range(1 << n):
        G = [
            d for d, v in zip(D, words, strict=True) if (v ^ received).bit_count() <= 1
        ]
        if len(G) <= 1:
            continue  # Ignore the answer, even when it could be damaged.
        assert len(G) == 2
        if joint:
            assert received not in words
        j = question(w, causal, *G)
        assert j and [d <= j for d in G] == [True, False]
        shared += 1
    return shared


def witness(w, causal, joint):
    a, b = w
    width = b - a + 1
    ok = (width >= 5 and a <= (7 if joint else 9)) if causal else (a <= 13 and b >= 10)
    if not ok:
        n, words = 7, linear(7)[:13]
    else:
        n = 6
        X, Y = linear(6), linear(6, 7)
        assert len(X) == len(Y) == 8
        if causal and not joint:
            words = [None] * 13
            left = list(range(a, a + 5))
            right = list(range(14, 19))
            for u, v in zip(left, right, strict=True):
                words[u - 6] = words[v - 6] = X.pop()
            for i, k in enumerate(words):
                if k is None:
                    words[i] = X.pop()
        elif causal:
            if a == 7:
                Y = [y for y in Y if y.bit_count() > 2]
            # One possible isolated centre at zero. All later
            # unpairable centres lie in the same Hamming coset.
            head = X[: a - 6]
            words = head + Y[:5] + X[a - 6 :]
        else:
            j = max(10, a)
            words = X[: j - 5] + Y[: 18 - j]
    return [n, words, certify(words, n, w, causal, joint)]


def run(times, inputs):
    result = []
    for w in WINDOWS:
        result.append(
            [list(w), *[witness(w, c, j) for c in (False, True) for j in (False, True)]]
        )
    return {"isolated_four": four(), "isolated_two": two(), "codes": result}
