"""Two unknown coefficients in the cyclic action lattice, all chart variants."""

from collections import Counter
from math import comb, prod

from ..fortyseven.common import past
from ._erasure import labels, mult, normal, plus, quoted, span, unit


def lifts(p, h, a):
    # Independent fractional coefficient model, modulo integral kernels
    # and the constant vector 1/s. Choose a representative by coordinate zero.
    N = p**h
    s = p**a
    A = []
    for i, r in labels(p, h):
        raw = [unit(p, i, r, t) for t in range(N)]
        U = set()
        for x in range(N):
            v = raw[0] * x % (N // s)
            U.add((v, *(x * (y - raw[0]) % N for y in raw[1:])))
        A.append(U)
    return A


def obstruction(p, h, a):
    N = p**h
    K, fees, blind = quoted(p, h, a)
    mod, A = normal(p, h, a, h)
    S = [span(v, N, mod) for v in A]
    V = lifts(p, h, a)
    assert [len(T) * k for k, T in zip(K, V, strict=True)] == [N] * N
    assert list(map(len, V)) == list(map(len, S))
    X = mult(A[0], N // p, mod)
    surviving = 0
    by = Counter()
    for i, j, declared, positive in fees:
        c = len(S[i] & S[j])
        assert len(V[i] & V[j]) == c and declared == K[i] * K[j] * c
        small, big = sorted([S[i], S[j]], key=len)
        sign = X in big or any(plus(X, z, mod) in big for z in small)
        if not a:
            B = labels(p, h)
            assert sign == (B[i][0] <= 1 or (p == 2 and B[i][0] == B[j][0] == 2))
        else:
            assert sign
        surviving += not sign
        by[declared, positive, c] += 1
    m = N // p
    excluded = m * m * (comb(m - 1, 2) * (p - 1) ** 2 + (m - 1) * comb(p - 1, 2) * p)
    assert m < 5 or N == 16 or excluded > (N - 1) * sum(K) - comb(N, 2)
    return {
        "chart": [p, h, a],
        "orders": sorted(Counter(mod).items()),
        "single": sorted(Counter(K).items()),
        "survives": surviving,
        "pair_types": sorted(by.items()),
        "named": [max(t[j] for t in fees) for j in (2, 3)],
        "zero": blind,
        "old_one": [max(K), 1 + sum(x - 1 for x in K)],
    }


def sparse(p, h, a):
    N = p**h
    D, A = normal(p, h, a, h)
    root = (0,) * N
    hits = [Counter({root: 1}), Counter()]
    K, J, B = quoted(p, h, a)
    C = [Counter(mult(v, x, D) for x in range(1, N)) for v in A]
    for i, V in enumerate(C):
        assert V[root] + 1 == K[i]
        hits[0].update(V)
    for i, j, k, l in J:
        T = Counter()
        for x, f in C[i].items():
            for y, g in C[j].items():
                T[plus(x, y, D)] += f * g
        assert max(T.values()) == l and T[root] + K[i] + K[j] - 1 == k
        for F in hits:
            F.update(T)
    assert [T[root] for T in hits] == B
    assert sum(hits[1].values()) == comb(N, 2) * (N - 1) ** 2
    assert sum(hits[0].values()) == 1 + N * (N - 1) + sum(hits[1].values())
    upper = [max(x for v, x in T.items() if v != root) for T in hits]
    if N > 4:
        assert B[1] > upper[0]
    return [[p, h, a], prod(D), len(hits[0]), B, upper]


def run(times, inputs):
    z = past(56, "chaincost")
    old = [(2, 2), (2, 3), (2, 4), (2, 5), (3, 2), (3, 3), (5, 2)]
    cases = [*old, (2, 6), (3, 4), (5, 3), (7, 2)]
    checks = [obstruction(p, h, a) for p, h in cases for a in range(h + 1)]
    direct = [
        sparse(p, h, a)
        for p, h in [(2, 2), (2, 3), (2, 4), (3, 2), (5, 2)]
        for a in range(h + 1)
    ]
    for p, h in old:
        row = next(r for r in checks if r["chart"] == [p, h, 0])
        earlier = next(
            v["price"] for v in z["chains"] if (v["p"], v["height"]) == (p, h)
        )
        assert row["old_one"] == [earlier["named"], earlier["unnamed"]]
    return {"groups": checks, "small": direct}
