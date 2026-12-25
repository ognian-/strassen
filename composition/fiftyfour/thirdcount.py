"""Separate full information, fixed pairs, count feedback and fixed triples."""

from functools import cache
from itertools import combinations

from ..fiftytwo.witness import build
from ._counts import subs


def restriction(game, B):
    states, _, cap, q, goals = game
    named = [(1 << j, x) for j, x in enumerate(states) if q >> j & 1]
    obs = {}
    for u in subs(B):
        L = [0] * (u.bit_count() + 1)
        for h, x in named:
            L[(x & u).bit_count()] |= h
        obs[u] = L

    @cache
    def ok(T, k):
        return not T or k > 0 and any(ok(T & ~g, k - 1) for g in goals if T & g & -T)

    return obs, lambda T: ok(T, cap)


def run(times, inputs):
    S = build()
    B = 1023 ^ 204
    P = [restriction(S[i], B) for i in [89, 137]]
    U = subs(B)
    fixed = [[], []]
    feedback = []
    for u in U:
        codes = []
        for j in range(1 + u.bit_count()):
            legal = []
            for v in U:
                if v == u:
                    continue
                if all(all(ok(A[u][j] & y) for y in A[v]) for A, ok in P):
                    legal.append(v)
            codes.append(legal)
        if all(codes):
            assert not set.intersection(*map(set, codes))
            least = [min(T, key=lambda v: (v.bit_count(), v)) for T in codes]
            feedback.append(
                [
                    u.bit_count().bit_length()
                    + max(v.bit_count().bit_length() for v in least),
                    u,
                    least,
                    list(map(len, codes)),
                ]
            )
    for u, v in combinations(U, 2):
        for i, (A, ok) in enumerate(P):
            if all(ok(x & y) for x in A[u] for y in A[v]):
                fixed[i].append([u, v])
    assert not {tuple(x) for x in fixed[0]} & {tuple(x) for x in fixed[1]}
    triples = []
    for u, v, w in combinations(U, 3):
        if all(
            all(ok(x & y & z) for x in A[u] for y in A[v] for z in A[w]) for A, ok in P
        ):
            naive = sum(x.bit_count().bit_length() for x in [u, v, w])
            size = len({tuple((x & k).bit_count() for k in (u, v, w)) for x in U})
            triples.append([(size - 1).bit_length(), naive, u, v, w, size])
    return {
        "B": B,
        "fixed": fixed,
        "feedback": sorted(feedback),
        "triples": [len(triples), min(triples), min(triples, key=lambda l: l[1:])],
    }
