"""Positive population obstructions, integral bases, and the price of paired readings."""

from collections import defaultdict
from itertools import combinations_with_replacement, product
from math import gcd

from ..fortyseven.common import get
from .pintrees import integral, tail

REQUIRES = ("pintrees",)


def words(N):
    t = [N // gcd(N, x) for x in range(N)]
    B = defaultdict(list)
    for i, v in enumerate(t):
        B[v].append(i)
    for m, n in product(sorted(B), repeat=2):
        x = B[m][0]
        g = gcd(m, n)
        Y = {}
        for y in B[n]:
            Y.setdefault((y * n // N) % g, y)
        yield t, (m, n), x, list(Y.values())


def joint(t, x, y):
    return ((t[x - y], t[(x + y) % len(t)]), *tail(t, x, y))


def terminal(V):
    return (*V[0], *(b for a, b in V[1:]))


def marginal(W):
    return [sorted(a) for a in zip(*W, strict=True)]


def square(V):
    """Minimum mass of a positive ambiguity if there is a trade of size 2."""
    assert len(set(map(terminal, V))) == len(V)
    seen = {}
    for pair in combinations_with_replacement(range(len(V)), 2):
        R = [V[i] for i in pair]
        tag = tuple(map(tuple, marginal(map(terminal, R))))
        if tag in seen:
            L = [V[i] for i in seen[tag]]
            if marginal(L) != marginal(R):
                return seen[tag], pair
        seen[tag] = pair
    return None


def carried():
    amounts = [0] * 16
    restored = []
    example = []
    for t, (m, n), x, Y in words(60):
        V = [joint(t, x, y) for y in Y]
        Q = list(map(terminal, V))
        r, bad = integral(Q)
        assert not bad
        if r == len(Y):
            amounts = [a + r for a in amounts]
            continue
        if not example:
            P = square(V)
            assert P and (m, n) == (20, 20)
            example = [
                x,
                [[Y[i] for i in pair] for pair in P],
                [[V[i] for i in pair] for pair in P],
            ]
        for k in range(16):
            B = [
                (*q, *(v[i + 1] for i in range(4) if (k >> i) & 1))
                for q, v in zip(Q, V, strict=True)
            ]
            rk, bad = integral(B)
            assert not bad
            amounts[k] += rk
        # A binary response and its complement add exactly the scalar bin
        # to a system that already contains the total population.
        for j in range(1, 5):
            H = Q
            c = r
            chosen = []
            for B in sorted({v[j] for v in V}):
                T = [(*q, int(v[j] == B)) for q, v in zip(H, V, strict=True)]
                new, bad = integral(T)
                if new == c + 1 and not bad:
                    H, c = T, new
                    chosen.append(B)
                if c == len(Y):
                    break
            if c == len(Y):
                restored.append([m, n, j, chosen])
                break
        assert c == len(Y)
    assert sum(len(c) for _, _, _, c in restored) == amounts[-1] - amounts[0]
    return {"ranks": amounts, "additions": restored, "positive": example}


def endpoint(N):
    sizes = [0] * 4
    for t, mn, x, Y in words(N):
        W = [joint(t, x, y) for y in Y]
        A, X = integral([v[0] for v in W])
        B, Z = integral(W)
        assert not X and not Z and B == len(Y)
        sizes = [u + v for u, v in zip(sizes, [1, A, B, len(Y)], strict=True)]
    return [N, *sizes]


def mixed(N):
    t = [N // gcd(N, x) for x in range(N)]
    if N == 35:
        P = [(3, 9, 26, 32), (4, 12, 23, 31)]
    else:

        def make(a, b):
            return next(y for y in range(N) if y % 8 == a and y % 7 == b)

        P = [(make(1, 3), make(5, 5)), (make(1, 5), make(5, 3))]
    V = [[joint(t, 1, y) for y in bag] for bag in P]
    assert marginal(V[0]) == marginal(V[1])
    traces = [[(t[1 - y], t[2 - y], t[3 - y]) for y in bag] for bag in P]
    assert sorted(traces[0]) != sorted(traces[1])
    all_pairs = [joint(t, 1, y) for y in range(N) if t[y] == N]
    rank, bad = integral(all_pairs)
    assert not bad and len(set(all_pairs)) == len(all_pairs)
    return [N, len(all_pairs), rank, P, marginal(V[0]), traces]


def run(times, inputs):
    p = get("pintrees", inputs)
    v = carried()
    assert v["ranks"][::15] == next(q["ranks"][1:3] for q in p if q["size"] == 60)
    t = [35 // gcd(x, 35) for x in range(35)]
    original = [[joint(t, 1, y)[0] for y in bag] for bag in [(6, 2), (16, 27)]]
    assert marginal(original[0]) == marginal(original[1])
    assert [w.count((7, 5)) for w in original] == [1, 0]
    return {
        "original": original,
        "maximal": [endpoint(N) for N in (12, 24, 84, 120)],
        "forbidden": [mixed(N) for N in (35, 56)],
        "dates": v,
    }
