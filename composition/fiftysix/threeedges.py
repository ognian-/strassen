"""Three edges, two sensor faults and a possibly unknown base."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, pairwise
from pathlib import Path
from shutil import which
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftyfour._section import E, groups
from ..fiftyfour.forestfault import adequate

Q = tuple(sum(1 << j for j in c) for n in range(4) for c in combinations(range(15), n))
B = {q: 1 << i for i, q in enumerate(Q)}
W = sum(B.values())
H = [tuple(1 << E.index(g[e]) for e in E) for g in groups]
E0 = [
    sum(1 << i for i, e in enumerate(E) if e & 3 in (1, 2) and not e & x)
    for x in range(64)
]


@cache
def perm(A):
    L = [[j for j in range(15) if q >> j & 1] for q in A]
    return [sum(B[sum(h[i] for i in l)] for l in L) for h in H]


def make(catalogue):
    G = defaultdict(dict)

    def sides(u, v, z):
        G[u][v] = G[u].get(v, 0) | z
        G[v][u] = G[v].get(u, 0) | z

    def dec(s):
        return tuple(map(int, s.split(",")[:-1]))

    h = Counter()
    counters = []
    low = []
    for l in catalogue:
        if l.startswith("#"):
            counters.append(list(map(int, l.split()[1:])))
            continue
        m, xx, yy, u, v, *L = l.split()
        m = int(m)

        X = dec(xx)
        Y = dec(yy)
        u, v = int(u), int(v)
        A = tuple(map(int, L))
        if m <= 1:
            assert X == Y and (X == (15,) or m == 1 and X in ((6, 25), (7,), (7, 24)))
            low.append([m, X, u, v])
            continue
        if X == Y and len(X) == 1 and X[0].bit_count() == 4:
            T = X[0]
            if m < 4 and T & 3 == 3:
                if not (m == 3 and u ^ v == 3 and (u | v) & T == u | v):
                    continue
                bad = E0[u & v]
                A = tuple(q for q in A if not q & bad)
            elif m >= 4:
                s = 3 if m == 4 else 1
                bad = sum(
                    1 << i
                    for i, e in enumerate(E)
                    if (T & e).bit_count() == 1 and T & e & ~s
                )
                A = tuple(q for q in A if not q & bad)
        assert all(q.bit_count() <= 3 for q in A), (m, X, Y, u, v, A)
        h[m, len(A)] += 1
        for g, z in zip(groups, perm(A), strict=True):
            x = tuple(sorted(g[e] for e in X))
            y = tuple(sorted(g[e] for e in Y))
            s = g[1]
            t = g[2] if m < 5 else s
            a = g[u]
            b = g[v]
            sides((x, s, a), (y, t, b), z)
            if a != b:
                sides((x, s, b), (y, t, a), z)
            if s != t:
                sides((x, t, a), (y, s, b), z)
                if a != b:
                    sides((x, t, b), (y, s, a), z)
    perm.cache_clear()
    return G, {
        "keys": len(G),
        "ordered": sum(map(len, G.values())),
        "LP": counters,
        "low": low,
        "agreement": sorted(h.items()),
    }


def cliques(G, S, mask):
    A = {a: {b for b in S if a != b and G[a].get(b, 0) & mask} for a in S}

    def gen(Q, P, X):
        if not P:
            if not X:
                yield tuple(sorted(Q))
            return
        i = max(P | X, key=lambda j: len(P & A[j]))
        for j in sorted(P - A[i]):
            yield from gen(Q + (j,), P & A[j], X & A[j])
            P.remove(j)
            X.add(j)

    yield from gen((), set(S), set())


def inspect(G):
    H = Counter()
    P = set()
    policy = Counter()
    examples = {}

    def question(S, q):
        mask = B[q]
        U = 0
        for i, a in enumerate(S):
            for b in S[i:]:
                U |= G[a].get(b, 0)
        if not U & mask:
            return True
        if q.bit_count() >= 3:
            return False
        for i in range(15):
            if q >> i & 1:
                continue
            y = q | 1 << i
            if not U & B[y]:
                return True
        if q.bit_count() == 2:
            return False
        for i in range(15):
            if q >> i & 1:
                continue
            y = q | 1 << i
            if all(question(C, y) for C in cliques(G, S, B[y])):
                return True
        return False

    for a in sorted(G):
        if a in P:
            continue
        x, s, e = a
        P.update((tuple(sorted(g[i] for i in x)), g[s], g[e]) for g in groups)
        S = {b for b in G[a] if b > a} | {a}
        for C in cliques(G, S, 1):
            H[len(C)] += 1
            possible = W
            for i, k in enumerate(C):
                for t in C[i:]:
                    possible &= ~G[k].get(t, 0)
            if possible:
                n = Q[(possible & -possible).bit_length() - 1].bit_count()
            else:
                assert question(C, 0)
                n = 4
            policy[n] += 1
            examples.setdefault(n, C)
    return {
        "cliques": sorted(H.items()),
        "query_types": sorted(policy.items()),
        "examples": sorted(examples.items()),
    }


def witness():
    from sympy import Matrix, Rational, eye

    out = []
    values = []
    for a, b, c, d in ((0, 1, 2, 3), (0, 2, 1, 3)):
        path = [a, b, d, c]
        J = Matrix(
            6,
            6,
            lambda i, j, path=path: (
                Rational(1, 4 * 2 ** abs(path.index(i) - path.index(j)))
                if i < 4 and j < 4
                else Rational(int(i == j), 4)
            ),
        )
        H = eye(6) - J
        D = H.inv()
        C = D - eye(6)
        P = J.inv() - eye(6)
        assert P * C == eye(6) and C.is_positive_definite
        assert {
            (1 << i) + (1 << j) for i, j in combinations(range(6), 2) if P[i, j]
        } == {(1 << i) + (1 << j) for i, j in pairwise(path)}
        row = {}
        for e in range(1, 64):
            I = [i for i in range(6) if e >> i & 1]
            row[e] = D.extract(I, I).det()
        out.append([path, [str(t) for t in J], [str(row[i]) for i in range(1, 64)]])
        values.append(row)
    q, r = values
    differences = {
        n: [e for e in q if e.bit_count() == n and q[e] != r[e]] for n in (1, 2, 4)
    }
    assert differences == {1: [2, 4], 2: [10, 12, 18, 20, 34, 36], 4: [58, 60]}
    return {"models": out, "differences": differences}


def run(times, inputs):
    w = witness()
    with TemporaryDirectory() as d:
        exe = Path(d) / "forests"
        check_call(
            [
                which("clang++") or "g++",
                "-ftrapv",
                "-std=c++20",
                "-O2",
                Path(__file__).with_name("_threeloss.cpp"),
                "-o",
                exe,
            ]
        )
        data = check_output([exe], text=True).splitlines()
    G, stats = make(data)
    stats.update(inspect(G))
    stats["fixed"] = [sum(adequate(s) for s in combinations(E, k)) for k in range(6)]
    assert stats["fixed"] == [0, 0, 0, 0, 0, 72]
    stats["switch"] = w
    return stats
