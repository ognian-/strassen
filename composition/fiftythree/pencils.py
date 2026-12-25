"""Minimum joint binary inverse panels and exact certificates."""

from collections import Counter
from itertools import combinations

from ._frames import FRAMES, MENU, basis, direct, old_queries, physical
from ._priority import execute

FULL = 32767


def transpose(u):
    return sum(
        ((u >> (4 * i + j)) & 1) << (4 * j + i) for i in range(4) for j in range(4)
    )


def support(X):
    return (
        len(basis([(u >> k) & 15 for u in X for k in (0, 4, 8, 12)])).bit_length() - 1
    )


def combine(X, t):
    y = 0
    for j, u in enumerate(X):
        if t >> j & 1:
            y ^= u
    return y


def units(m):
    return [i + 1 for i in range(15) if (m >> i) & 1]


def pencils(X, m=FULL):
    R = [[u >> (4 * j) & 15 for j in range(4)] for u in X]
    return [[combine(v, i) for v in R] for i in units(m)]


def eqs(X, m=FULL):
    for A in pencils(X, m):
        for j in range(4):
            w = sum((A[r] >> j & 1) << (4 * r) for r in range(4))
            for u in A:
                yield sum(w << i for i in range(4) if u >> i & 1) | ((u >> j & 1) << 16)


def solve(X, m=FULL):
    # Return one solution C and rank, or the positions of a contradictory sum.
    P = {}
    for i, a in enumerate(eqs(X, m)):
        s = 1 << i
        while a & 65535:
            r = a & -a
            if r not in P:
                P[r] = a, s
                break
            b, t = P[r]
            a ^= b
            s ^= t
        else:
            if a:
                return None, [k for k in range(i + 1) if s >> k & 1]
    c = 0
    for r, (a, _) in sorted(P.items(), reverse=True):
        if (a >> 16) ^ ((a & c).bit_count() % 2):
            c |= r
    # The binary solution encodes the four rows of C in order.
    Y = [(c >> i) & 15 for i in (0, 4, 8, 12)]
    for A in pencils(X, m):
        for u in A:
            v = sum(((r & u).bit_count() % 2) << j for j, r in enumerate(Y))
            assert combine(A, v) == u
    return c, len(P)


def catalog():
    supportCounts = Counter()
    small = []
    records = {}
    for d, r, S in old_queries():
        records.setdefault(tuple(sorted(S)), tuple(r))
    K = []
    for S, X in sorted(records.items()):
        assert not direct(S)
        Y = list(map(transpose, X))
        a, b = support(X), support(Y)
        supportCounts[a, b] += 1
        if a == 4:
            K.append(list(X))
        elif b == 4:
            K.append(Y)
        else:
            assert solve(X)[0] is None and solve(Y)[0] is None
            small.append(list(X))
    assert len(records) == 29649
    return K, small, sorted(supportCounts.items())


def fixed(K):
    table = execute("pencils", "".join(" ".join(map(str, X)) + "\n" for X in K))
    hist = table[:16]
    assert sum(h[1] for h in hist) == len(K)
    for h in hist:
        if h[1]:
            k, _n, r, m, v = h
            X = K[r - 1]
            c, t = solve(X, m)
            assert m.bit_count() == k and c is None
            for z in units(m):
                assert solve(X, m ^ (1 << (z - 1)))[0] is not None
            h.extend([X, t])
    V = table[16:]
    assert len(V) == FULL + 1
    best = []
    for k in range(16):
        entries = [(v, m, w) for m, v, w in V if m.bit_count() == k]
        a = min(entries)[0]
        allBest = [m for v, m, w in entries if v == a]
        best.append([a, len(allBest), allBest[0], max(entries)[0]])
    t = next(i for i, row in enumerate(best) if row[0] == 0)
    controls = []
    for _, v, m, w in best[:t]:
        x = K[V[m][2] - 1]
        c, y = solve(x, m)
        assert c is not None
        controls.append([m, x, c, y])
    return {
        "n": len(K),
        "obstructions": hist,
        "envelope": best,
        "first": t,
        "controls": controls,
        "winners": [m for m, v, w in V if not v and m.bit_count() == t],
    }


def bits(rows):
    return sum(1 << (u - 1) for u in rows)


def planes():
    return sorted({bits((a, b, a ^ b)) for a, b in combinations(range(1, 16), 2)})


def quad(m):
    # rank of the evaluation array of homogeneous quadratics
    H = {}
    for v in units(m):
        r = sum(v << (4 * i) for i in range(4) if v >> i & 1)
        while r:
            x = r & -r
            if x not in H:
                H[x] = r
                break
            r ^= H[x]
    return len(H)


def table_for(x, y, u, v):
    # A combination of the following four operators with
    # coefficients x(w), y(w), u(w), v(w), in that order.
    # Projections P,Q do not commute. R commutes with both.
    return list(
        map(transpose, [x ^ u, (y | (y << 4)) ^ (u << 4), (u ^ v) << 8, u << 12])
    )


def universal():
    D = planes()
    G = sorted(FULL ^ (a | b) for a, b in combinations(D, 2) if not a & b)
    assert len(set(G)) == len(G) == 280
    assert all(quad(m) == 9 for m in G)
    fail = {}
    for x, y in combinations(range(1, 16), 2):
        m = bits(
            [z for z in range(1, 16) if ((x & z).bit_count() & (y & z).bit_count() & 1)]
        )
        if m in fail:
            continue
        u, v = next(
            (i, j)
            for i, j in combinations(range(1, 16), 2)
            if len(basis((x, y, i, j))) == 16
        )
        X = table_for(x, y, u, v)
        assert (
            not direct(basis(X))
            and support(X) == 4
            and support(list(map(transpose, X))) == 4
        )
        c, dim = solve(X, FULL ^ m)
        assert c == 0x8421 and dim == 16 and solve(X)[0] is None
        fail[m] = X
    assert len(fail) == 105
    passing = []
    for m in range(32768):
        if all(m & f for f in fail):
            assert quad(m) == 10 or any(m & g == g for g in G)
            passing.append(m)
    assert all(m.bit_count() >= 9 for m in passing)
    return {
        "blockers": len(fail),
        "example": min(fail.items()),
        "sufficient": sorted(Counter(m.bit_count() for m in passing).items()),
        "minCases": G,
        "unresolvedByNine": [m for m in passing if not any((g & m) == g for g in G)],
    }


def controls():
    small = [1, 2, 16, 32]
    assert direct(basis(small)) and solve(small)[0] is None and support(small) == 2
    from ._frames import product_vector

    # Full dimension on one side suffices even without any
    # invertible contraction. Include one example without a graph.
    noGraph = [1, 2 << 4, 4 | 4 << 4, 8 << 8]
    assert all(product_vector(u) for u in noGraph)
    assert solve(noGraph) == (0x8421, 16)
    assert max(len(basis(P)) for P in pencils(noGraph)) < 16
    return [small, noGraph]


def run(times, inputs):
    A = universal()
    K, R, M = catalog()
    fresh = []
    for j in range(len(MENU)):
        for h in range(2):
            X = physical((2 * j + h) * FRAMES)
            a, t = solve(X)
            assert direct(basis(X)) == (a is not None) == (h == 0)
            if h:
                fresh.append(X)
            else:
                assert t == 16
    return {
        "globalTest": A,
        "local": controls(),
        "supports": M,
        "exceptions": R,
        "old": fixed(K),
        "new": fixed(fresh),
        "together": fixed(K + fresh),
    }
