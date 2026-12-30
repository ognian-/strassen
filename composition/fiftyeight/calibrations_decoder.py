"""An eight-write obstruction and a marked two-presentation transfer."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, product


def normalize(triples):
    # Unweighted long local check g. Normalize row signs and fix y=0.
    A = [
        [Q(int(i in t)) for i in range(6)] + [Q(int(j == h)) for j in range(4)]
        for h, t in enumerate((*triples, tuple(range(6))))
    ]
    for j in range(5):
        h = next((k for k in range(j, 5) if A[k][j + 1]), None)
        if h is None:
            return
        A[j], A[h] = A[h], A[j]
        d = A[j][j + 1]
        A[j] = [z / d for z in A[j]]
        for k in range(5):
            if k != j and A[k][j + 1]:
                a = A[k][j + 1]
                A[k] = [u - a * v for u, v in zip(A[k], A[j], strict=True)]
    b = [Q(1)] + [-r[0] for r in A]
    if any(v.denominator % 3 == 0 or v.numerator % 3 == 0 for v in b):
        return
    V = [[Q(0)] + [r[6 + j] for r in A] for j in range(4)]
    if any(x.denominator % 3 == 0 for row in V for x in row):
        return
    assert all((v - 1).numerator % 3 == 0 for v in b)
    return b, V


def star(b, V, extra):
    options = None
    for v in V:
        if not v[1]:
            if any(x.denominator != 1 for x in v):
                return set()
            continue
        choices = set()
        for t in {-v[i] / b[i] for i in range(2, 6)} - {0}:
            U = [x + t * y for x, y in zip(v, b, strict=True)]
            if (
                not U[1]
                or sum(x != 0 for x in U[2:]) > extra
                or any(x.denominator != 1 for x in U)
            ):
                continue
            ratio = t / U[1]
            if (ratio + 1).numerator % 3 == 0 and ratio.denominator % 3:
                choices.add(ratio * b[1])
        options = choices if options is None else options & choices
    assert options is not None
    return options


def long_checks():
    T = [(0, *p) for p in combinations(range(1, 6), 2)]
    C = Counter()
    profiles = []
    for triples in combinations(T, 4):
        out = normalize(triples)
        if not out:
            continue
        b, V = out
        C[str(b[1])] += 1
        profiles.append((triples, b, V))
        for extra in (2, 3):
            for f in star(b, V, extra):
                assert f / b[1] == -1 and abs(b[1]) in (Q(1, 2), Q(2))
                assert {abs(f * v[1] / b[1] / (1 - f)) for v in V} == {0, 1}
    results = []
    for extra in range(4):
        H = Counter(r for triples, b, V in profiles for r in star(b, V, extra))
        pairs = [
            (str(x), str(y)) for x, y in product(sorted(H), repeat=2) if x * y == 1
        ]
        results.append([extra, sorted((str(x), h) for x, h in H.items()), pairs])
    return {"bases": sum(C.values()), "ratios": sorted(C.items()), "joint": results}


def short_checks():
    V = [v for v in product(range(3), repeat=5) if not sum(v) % 3]
    counts = Counter()
    for pairs in combinations(list(combinations(range(5), 2)), 4):
        R = []
        for j in range(4):
            col = [
                v
                for v in V
                if all((v[a] + v[b]) % 3 == (i == j) for i, (a, b) in enumerate(pairs))
            ]
            if len(col) != 1:
                break
            R.append(col[0])
        if len(R) == 4:
            z = min(
                max(sum(int(x != 0) for x in v) for v in R if v[i]) for i in range(5)
            )
            counts[z] += 1
    assert min(counts) == 4
    return sorted(counts.items())


def overlap():
    # A short path meeting one long hyperplane at its ordinary entry.
    from sympy import Matrix

    supports = [(0, 1, 2, 3, 4), (0, 5, 6, 7, 8, 9)]
    reads = [(i, i + 1) for i in range(4)] + [
        (0, 5, 6),
        (0, 5, 7),
        (0, 5, 8),
        (0, 6, 9),
    ]
    A = Matrix([[int(j in t) for j in range(10)] for t in reads + supports])
    assert abs(A.det()) == 1
    C = A.inv()[:, :8]
    for j in range(10):
        H = A[:8, :].copy()
        for i in range(8):
            if H[i, j]:
                H[i, :] = H[i, :] - A[8 + i // 4, :]
            assert H[i, j] == 0 and sum(x != 0 for x in H[i, :].tolist()[0]) <= 3
        assert H * C == Matrix.eye(8)
    weights = [sum(int(bool(x)) for x in C[:, i]) for i in range(8)]
    assert max(weights) == 9
    return {
        "columns": [[int(v) for v in row] for row in C.T.tolist()],
        "writes": weights,
    }


def transfer():
    from ..fiftyseven.threeread import bank, corrected, np, past, shift

    old = past(57, "threeread")["groups"][0]
    X, A = bank(old["shape"])
    books = []
    for plan in old["batches"]:
        S = plan["labels"]
        g = shift(X, plan["coeff"], plan["offset"])
        assert not any(g[S] % 7)
        assert corrected(np.vstack([A[:, S], g[S] // 7]), 6) == plan["inverse"]
        L = plan["rest"]["lists"]
        assert [corrected(A[:, s], 6) for s in L] == plan["rest"]["inverses"]
        books.append([set(s) for s in [*L, S]])
    a, b = books
    W = [[len(u & v) for v in b] for u in a]

    # The divided label stays at slot seven. All other slots are peers.
    @cache
    def match(i, M):
        if i == 7:
            return W[7][7], (7,)
        return max(
            (W[i][j] + r, (j,) + h)
            for j in range(7)
            if M >> j & 1
            for r, h in [match(i + 1, M ^ (1 << j))]
        )

    peak, assignment = match(0, 127)
    data = []
    for i, j in enumerate(assignment):
        oldcost = W[i][j]
        # With one shared pairing specifically withdrawn, any alternative
        # can keep the integer identities by whole-label reassignment.
        sol = []
        if i < 7:
            for k in range(7):
                if k == j:
                    continue
                W[i][k] += 513
                match.cache_clear()
                n, u = match(0, 127)
                assert u[i] == k
                sol.append([n - 513, u])
                W[i][k] -= 513
                match.cache_clear()
        data.append([i, j, oldcost, max(sol) if sol else None])
    match.cache_clear()
    return {
        "preserved": peak,
        "unchanged": sum(W[i][i] for i in range(8)),
        "overlap": W,
        "moves": data,
    }


def run(times, inputs):
    return {
        "short": short_checks(),
        "long": long_checks(),
        "overlap": overlap(),
        "survey": transfer(),
    }
