"""One failed physical sensor disables every copy. Price new three-input readings."""

from functools import cache
from itertools import combinations, product

from ..sixtytwo.rightsets_outage import native, read, requirements, routed
from ._write import emit


def trial(rows, K, p):
    bank = []
    cliques = []
    should = set()
    for r in K:
        R, w = rows[r]
        cols, demands = requirements(R, w, p)
        D = iter(demands)
        for col in cols:
            I = {i for i, x in enumerate(col) if x}
            C = [next(D) for _ in range((1 << (len(I) - 1)) - 1)]
            bank.extend((I, d) for d in C)
            if len(I) == 2:
                should.update(C[0])
            cliques.append(sorted(I))
        assert not list(D)
    S = sorted(should)
    G = range(len(rows[0][0]))
    candidates = []
    for T in combinations(G, 3):
        for h, k in product([1, -1], repeat=2):
            v = dict(zip(T, (1, h, k), strict=True))
            pairs = frozenset((a, b, v[a] * v[b]) for a, b in combinations(T, 2))
            cover = sum(1 << j for j, t in enumerate(S) if t in pairs)
            if cover:
                candidates.append((cover, T, h, k, pairs))
    reps = {}
    for i, (V, *_) in enumerate(candidates):
        reps.setdefault(V, i)

    @cache
    def solve(U):
        if not U:
            return ()
        q = U & -U
        return min(
            ((i, *solve(U & ~a)) for a, i in reps.items() if q & a),
            key=lambda t: (len(t), t),
        )

    L = solve((1 << len(S)) - 1)
    triples = [candidates[i] for i in L]
    assert all(any(e in x[-1] for x in triples) for e in S)
    old = set.intersection(*(set(native(rows[r][0])) for r in K))
    cuts = sorted({d for _, d in bank}, key=lambda d: (len(d), sorted(d)))
    q = (1 << len(S)) - 1
    assert [next(iter(v)) for v in cuts[: len(S)]] == S
    I = [{v for a, b, h in d for v in (a, b)} for d in cuts]
    assert all(frozenset(C) == I[cuts.index(d)] for C, d in bank)

    def impact(P):
        _, T, _h, _k, E = P
        mask = sum(
            1 << j
            for j, d in enumerate(cuts)
            if E & d and len(I[j].intersection(T)) == 2
        )
        assert mask & q == P[0]
        return mask

    # Distinct signed pairs incident on a common cut belong to the same component.
    components = []
    for d in cuts:
        components = [C for C in components if not C & d] + [
            set(d).union(*(C for C in components if C & d))
        ]
    assert max(map(len, components)) <= 6
    m = []
    tables = []
    for C in components:
        U = sum(1 << j for j, d in enumerate(cuts) if d & C)
        m.append(U)
        table = []
        for i in range(len(C) + 1):
            for R in combinations(sorted(C), i):
                one = two = 0
                for e in R:
                    x = sum(1 << j for j, d in enumerate(cuts) if e in d)
                    two |= one & x
                    one |= x
                table.append((i, len(set(R) - old), R, one, two))
        tables.append(sorted(table))

    @cache
    def fill(i, A, B):
        return next(v[:3] for v in tables[i] if v[4] | (A & v[3]) | B == m[i])

    def cost(A, B):
        V = [fill(i, A & U, B & U) for i, U in enumerate(m)]
        return (
            sum(t[0] for t in V),
            sum(t[1] for t in V),
            sorted(v for t in V for v in t[2]),
        )

    def first(T):
        A = B = 0
        for e in T:
            x = impact(e)
            B |= A & x
            A |= x
        return cost(A, B)

    baseline = first(triples)
    ids = {impact(P): i for i, P in enumerate(candidates)}
    family = sorted(v for v in ids if not any(w != v and v & w == v for w in ids))
    counts = [0, 0]

    def walk(A, B, L):
        z = q & ~A
        if not z:
            counts[0] += 1
            yield cost(A, B), L
            return
        t = len(solve(z))
        for x in family:
            if x & (z & -z) and len(solve(z & ~x)) == t - 1:
                counts[1] += 1
                yield from walk(A | x, B | (A & x), (*L, ids[x]))

    ans, indices = min(walk(0, 0, ()))
    triples = [candidates[i] for i in indices]
    assert len(triples) == len(L) and first(triples) == ans and ans[:2] <= baseline[:2]
    installed = set(ans[2])
    for I, d in bank:
        n = len(installed & d) + sum(
            bool(E & d) and len(I.intersection(Y)) == 2 for _, Y, h, k, E in triples
        )
        assert n >= 2
    return {
        "order": K,
        "mandatory": S,
        "candidates": len(reps),
        "depth": solve.cache_info().currsize,
        "triples": [t[:4] for t in triples],
        "pairs": ans,
        "cliques": cliques,
        "closure": fill.cache_info().currsize,
        "components": list(map(len, components)),
        "profile": [len(ids), len(family), *counts],
        "first": baseline,
    }


def run():
    old = read("rightsets_outage", 62)["routes"]
    result = []
    for c, V in zip(read("rightsets_programs", 61)["exchange"], old, strict=True):
        rows = [
            routed(path, t)
            for path, t in zip(
                V["routing"],
                [range(len(c["permutation"])), c["permutation"]],
                strict=True,
            )
        ]
        result.append([c["p"], [trial(rows, K, c["p"]) for K in ((0,), (1,), (0, 1))]])
    return result


if __name__ == "__main__":
    emit(run)
