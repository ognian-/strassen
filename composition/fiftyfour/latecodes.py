"""A receiver sees a fixed-width message only. One lie anywhere, two service limits."""

from itertools import combinations, permutations

from ..fiftythree.queries import outcome, relations
from ..fortyseven.common import get


def binary(n, r):
    if not r:
        return list(range(n))
    k = (n - 1).bit_length()
    while n * (k + 1) > 1 << k:
        k += 1
    if n == 9:
        # Nine disjoint radius-one balls in length six would cover all
        # but one word. A single coordinate count rules this out.
        assert k == 6 and all(5 * j + 9 not in (31, 32) for j in range(10))
        k += 1
    W = []
    for a in range(1 << k):
        if all((a ^ b).bit_count() >= 3 for b in W):
            W.append(a)
    assert len(W) >= n
    return W[:n]


def check(V, L, Q, e):
    n = len(L)
    W = binary(n, e)
    bits = max(W).bit_length()
    assert n <= 1 << bits
    assert min((a ^ b).bit_count() for a, b in combinations(W, 2)) >= 2 * e + 1
    T = Q[1]
    buckets = {}
    lengths = []
    for _, x, D in V:
        F = outcome(D, (0, 1), "pick")
        assert any(tuple(u) in F for u in L)

        def walk(j, x=x, F=F):
            p = t = 0
            while T[p][0] >= 0:
                k, b, c = T[p]
                t += 1
                p = c if (((x >> k) & 1) ^ (t == j)) else b
            a = T[p][1]
            decision = tuple(L[a])
            assert decision in F
            # Every received message must name one whole compatible pair,
            # even if it can arise through two different interrogation paths.
            for y in [W[a]] + (
                [W[a] ^ (1 << i) for i in range(bits)] if e and not j else []
            ):
                if y not in buckets:
                    buckets[y] = [decision, F.copy(), 0]
                G = buckets[y]
                G[1].intersection_update(F)
                G[2] += 1
                assert G[0] in G[1]
            lengths.append(t)
            return t

        d = walk(0)
        if e:
            for j in range(1, d + 1):
                walk(j)
    assert all(
        any(outcome(R, (0, 1), "pick") == {tuple(t)} for _, x, R in V) for t in L
    )
    return [
        max(lengths),
        bits,
        max(lengths) + bits,
        W,
        sorted((y, p, sorted(S), count) for y, (p, S, count) in buckets.items()),
    ]


def run(times, inputs):
    S = get("reassign", inputs)
    out = []
    for shape, panel in [
        ([4, 2, 2], "timingwords"),
        ([3, 3, 2], "thirdlie"),
        ([4, 4], "namedcuts"),
        ([4, 4, 0], "namedcuts"),
    ]:
        if shape[-1] == 0:
            K = get("shelves", inputs)[3][0]
            Q = next(V[-1] for V in get("shortshelf", inputs) if V[:3] == [3, 0, 14335])
            V = [
                (w, relations(w) | (int(w[0] == 0) << 28), r)
                for w, r in zip(sorted(set(permutations(K))), Q, strict=True)
            ]
        else:
            V = next(Z for J, R, Z in S if J == shape)
        if panel == "namedcuts":
            _, _, A, B, T = get(panel, inputs)["programs"][2 if shape[-1] == 0 else 0]
            game = [r for r, z in T]
        else:
            _, A, B, game = get(panel, inputs)[0]
        assert A == B
        out.append([shape, A, [check(V, A, game[e], e) for e in (0, 1)]])
    return out
