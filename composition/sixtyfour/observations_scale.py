"""Common-scale restrictions without supposing the responding forest is connected."""

from collections import Counter
from itertools import combinations as c
from itertools import permutations

from ..sixtythree.observations_chord import forest, live
from ._write import emit

P = list(c(range(6), 2))
F = [[i for i, e in enumerate(P) if set(e) <= set(s)] for s in c(range(6), 4)]


def classify(K):
    E = [0] * 15
    hits = [sum((i in A) << j for j, A in enumerate(F)) for i in range(15)]

    def f(i, a, b):
        if i == len(K):
            if (a ^ b).bit_count() <= 2 and b:
                yield [*E]
            return
        j = K[i]
        for q in range(-int(a != 0), 2):
            E[j] = q
            yield from f(
                i + 1, a | (hits[j] if q == 1 else 0), b | (hits[j] if q == -1 else 0)
            )

    yield from f(0, 0, 0)


def part(B=()):
    if len(B) == 6:
        if len(set(B)) > 1:
            yield tuple(B)
        return
    for i in range(max(B, default=-1) + 2):
        yield from part(B + (i,))


parts = list(part())
G = {B: sum((B[u] == B[v]) << i for i, (u, v) in enumerate(P)) for B in parts}


def signs(K):
    S = []
    for A in classify(K):
        a, b = [sum((u == i) << j for j, u in enumerate(A)) for i in (1, -1)]
        B = [x for x in G if not a & ~G[x]]
        C = [x for x in G if not b & ~G[x]]
        T = [(x, y) for x in B for y in C if not (G[x] ^ G[y]) & ~(a | b)]
        for x, y in T:
            S.append((a, b, x, y))
    return S


def key(S):
    return [
        len(S),
        Counter(((a | b).bit_count(), len(set(x)), len(set(y))) for a, b, x, y in S),
    ]


def omitted():
    for n in (9, 8, 7, 6):
        seen = set()
        for K in c(range(15), n):
            if any(sum(u in P[i] for i in K) > 3 for u in range(6)) or K in seen:
                continue
            for M in permutations(range(6)):
                seen.add(
                    tuple(
                        sorted(
                            P.index(tuple(sorted((M[P[i][0]], M[P[i][1]])))) for i in K
                        )
                    )
                )
            yield K


def feature(z, s, sign):
    V = []
    for i in sorted({z[j] for j in s}):
        U = tuple(j for j in s if z[j] == i)
        if len(U) > 1:
            V.append(((sign, U), sign))
    return V


def diff(x, y, s):
    return feature(x, s, 1) + feature(y, s, -1)


def model(a, b, x, y):
    K = list(c(range(6), 4))
    forced = [
        j
        for j, s in enumerate(F)
        if int(any(a >> i & 1 for i in s)) + int(any(b >> i & 1 for i in s)) == 1
    ]
    E = [diff(x, y, s) for i, s in enumerate(P) if not (a | b) >> i & 1]
    Z = [diff(x, y, s) for s in K]
    J = [diff(x, y, s) for i, s in enumerate(P) if (a | b) >> i & 1]
    for mix in c(range(15), 2):
        if not set(forced) <= set(mix):
            continue
        L = E + [Z[j] for j in range(15) if j not in mix]
        U = {}

        def trim(L, U=U):
            D = dict(L)
            while D:
                i = max(D)
                if i not in U:
                    return D
                A = U[i]
                v = D[i]
                D = {
                    u: z
                    for u in set(A) | set(D)
                    if (z := D.get(u, 0) * A[i] - v * A.get(u, 0))
                }
            return D

        for l in L:
            D = trim(l)
            if D:
                U[max(D)] = D
        v = next((i for i, l in enumerate(J) if not trim(l)), -1)
        yield [mix, v]


def run():
    # Keep both cubic omission graphs and every graph on eight omitted edges and maximum degree three.
    summary = []
    for K in omitted():
        if len(K) < 8:
            break
        S = signs(K)
        M = [[a, b, x, y, list(model(a, b, x, y))] for a, b, x, y in S]
        H = Counter(r for *_, T in M for _, r in T)
        summary.append(
            {
                "omit": [P[i] for i in K],
                "tested": len(M),
                "extensions": sum(H.values()),
                "left": H[-1],
                "records": M,
            }
        )
    assert not summary[0]["left"]
    return {"signs": summary, "control": forest(), "gates": live()}


if __name__ == "__main__":
    emit(run)
