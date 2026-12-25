"""Noisy equality probes. A bounded symbolic proof and held price sweep."""

from functools import cache
from itertools import product


def templates(A, allow=True):
    @cache
    def cheap(p, q):  # p never more expensive
        return p[0] & ~q[0] == 0 and p[1] >= q[1] and p[2] <= q[2]

    @cache
    def easier(P, Q):
        return all(any(cheap(p, q) for q in Q) for p in P)

    def prune(K):
        out = set()
        for X in K:
            U = frozenset(p for p in X if not any(p != q and cheap(p, q) for q in X))
            if any(easier(Y, U) for Y in out):
                continue
            out = {Y for Y in out if not easier(U, Y)}
            out.add(U)
        return out

    M = (1 << len(A)) - 1
    marks = {sum(1 << j for j, x in enumerate(A) if x == v) for v in set(A)}

    @cache
    def solve(C, L, n):
        F = [frozenset({(L | C, int(allow and not C), max(0, n - 1))})]
        if n == 3:
            return F
        for x in marks:
            P, Q = [(C & z, L & z | C & ~z) for z in (x, M ^ x)]
            if not any(P) or not any(Q):
                continue
            F.extend(X | Y for X in solve(*P, n + 1) for Y in solve(*Q, n + 1))
        return prune(F)

    return sorted(sorted(k) for k in solve(M, 0, 0))


def theorem(n):
    M = (1 << n) - 1
    cuts = {tuple(sorted((1 << j, M ^ (1 << j)))) for j in range(n)} if n > 1 else set()
    needed = {((M, 0, 0),)}
    for I in cuts:
        for J in cuts:
            needed.add(tuple(sorted([(v, 0, 1) for v in I] + [(v, 1, 2) for v in J])))
        needed.add(tuple(sorted([(v, 0, 1) for v in I] + [(M, 1, 1)])))
    found = {tuple(v) for v in templates(tuple(range(n)))}
    assert found >= needed
    extra = sorted(found - needed)
    if n == 3:
        assert len(extra) == 3
        for g in extra:
            assert (M, 1, 2) in g and all(
                any((v, 0, j) in g for j in (1, 2)) for v in (1, 2, 4)
            )
    else:
        assert not extra
    return [n, len(needed), extra]


def terms(a, b, r, rent=3):
    g = {}
    for x, y in zip(a, b, strict=True):
        g[x] = max(g.get(x, y), y)
    R = [(x + y, x + r, y + r + rent) for x, y in g.items()]

    def stop(L):
        V = list(map(max, zip(*L)))
        return min(V[:2]), min(V)

    T, W = stop(R)
    perfect = max(min(v[:2]) for v in R)
    P, Q = T, W
    for i, v in enumerate(R):
        if len(R) < 2:
            continue
        X, Y = stop(R[:i] + R[i + 1 :])
        P, Q = min(P, max(X, min(v[:2]))), min(Q, max(Y, min(v)))
    if len(R) == 1:
        P, Q = T, W
    return T, perfect, P, W, Q


def price(U, fee):
    T, _, P, W, Q = U
    return min(T, max(P + fee, min(W + fee, Q + 2 * fee)))


def run(times, inputs):
    from collections import Counter
    from itertools import combinations

    from ..fortyfive.quotes import run as source
    from .common import past

    proof = [theorem(n) for n in range(1, 7)]
    held = [q for q in past(35, "quotes") if q[0] == 9][6:]
    fees = [0, 1, 2, 3]
    counts = [Counter() for _ in fees]
    levels = [Counter() for _ in fees]
    first = {}
    samples = {}
    changed = Counter()
    for i, (_, a0, b0, r, *_) in enumerate(held, 6):
        assert len(a0) == len(b0) == 3
        for j, k in combinations(range(6), 2):
            for h, u in product(range(1, 7), repeat=2):
                v = a0 + b0
                v[j] += h
                v[k] += u
                A, B = v[:3], v[3:]
                z = terms(A, B, r)
                T, F, P, W, Q = z
                assert F == P
                for m, f in enumerate(fees):
                    guarantee = max(0, T - P - 2 * f)
                    pay = T - price(z, f)
                    assert 0 <= guarantee <= pay <= T - F
                    counts[m][T - F, guarantee, pay] += 1
                    levels[m][h + u, int(pay > 0), int(guarantee > 0)] += 1
                    if pay:
                        key = (m, pay > guarantee)
                        witness = [h + u, i, j, k, h, u, A, B, r, z, pay]
                        first[key] = min(witness, first.get(key, witness))
                    if F < T and (m, T - F, pay) not in samples:
                        samples[m, T - F, pay] = [A, B, r]
                    if pay > guarantee:
                        changed[m, int(W + f < Q + 2 * f)] += 1
    # Compare every observed positive-gap outcome type with the older
    # recursive game, and include fresh reversal prices on each example.
    examples = []
    for A, B, r in sorted({(tuple(a), tuple(b), r) for a, b, r in samples.values()}):
        ans = source({}, None, True, False, examples=[[9, list(A), list(B), r]])
        grid = []
        for _, fee, rent, _, _, U, V in ans:
            pair = [price(terms(a, b, r, rent), fee) for a, b in [(A, B), (B, A)]]
            assert pair == [U[0][0], V[0][0]]
            grid.append([fee, rent, pair])
        examples.append([A, B, r, grid])
    return {
        "proof": proof,
        "fees": fees,
        "rates": [sorted(a.items()) for a in counts],
        "levels": [sorted(a.items()) for a in levels],
        "first": sorted(first.items()),
        "extra": sorted(changed.items()),
        "examples": examples,
    }
