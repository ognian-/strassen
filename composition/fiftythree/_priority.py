"""Physical word cliques, elementary edits and marked free prefixes."""

from functools import cache
from itertools import combinations, permutations
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fortyeight.links import word
from ._service import instances


def execute(program, data, *args):
    with TemporaryDirectory() as d:
        path = Path(d) / program
        src = Path(__file__).with_name(program + ".cpp")
        check_call(
            [
                "g++",
                "-Wall",
                "-Wextra",
                "-std=c++20",
                "-O3",
                "-march=native",
                src,
                "-o",
                path,
            ]
        )
        out = check_output([path, *args], input=data.encode())
        return [list(map(int, q.split())) for q in out.splitlines()]


@cache
def assemble():
    graphs, perms = instances()
    G, _orig, seed, _x, _y, mode = graphs[1]
    assert mode and graphs[3] == graphs[1]
    W = sorted({word(v) for v in G})
    A = set(W[0])
    assert len(W) == 16 and all(set(w) == A for w in W)
    B = [sorted(u for u in G if word(u) == w) for w in W]
    for b in B:
        assert all(w in G[v] for v, w in combinations(b, 2))
    assert all(v in G[w] for w in G for v in G[w]) and all(
        u in G[v] for u in G for v in G[u]
    )
    assert sum(map(len, B)) == len(G) == 287
    orders = sorted({tuple(t for t in p if t in A) for p in perms})
    active = [p for j, p in enumerate(orders) if not 508 >> j & 1]
    assert len(active) == 9
    P = sorted(permutations(A))

    def agenda(p):
        return tuple(sorted(range(16), key=lambda i: [p.index(w) for w in W[i]]))

    K = sorted(set(map(agenda, P)))
    assert len(K) == 54
    sig = [K.index(agenda(p)) for p in P]
    assert sorted(u[0] for u in seed) == [1, 9]
    assert all(word(u) == W[12] for u in seed)
    assert all(w == 12 or all(u[0] not in (1, 9) for u in b) for w, b in enumerate(B))
    return G, B, W, active, P, K, sig


def prefixes():
    G, orig, seed, x, _y, _ = instances()[0][1]
    free = {u[1] for u in orig}
    out = []
    for a in sorted(seed):
        rows = [[a]]
        for k in range(3):
            hits = [t for t in rows if t[-1] == x]
            if hits:
                assert k == 2 and len(hits) == 18
                out.append([a[0], hits])
                break
            rows = [
                p + [v]
                for p in rows
                for v in sorted(G[p[-1]])
                if v not in orig - seed and v[1] in free
            ]
    assert len(out) == 2
    return out


@cache
def swapcount(p, q):
    if p == q:
        return 0, 1
    a = []
    for j in range(len(p) - 1):
        if p.index(q[j]) > p.index(q[j + 1]):
            z = q[:j] + (q[j + 1], q[j]) + q[j + 2 :]
            a.append(swapcount(p, z))
    d = a[0][0] + 1
    assert all(t + 1 == d for t, w in a)
    return d, sum(w for t, w in a)


@cache
def prices():
    _, _, _, active, P, K, sig = assemble()
    t = [[swapcount(p, q) for q in P] for p in active]
    assert all(
        g == sum(q.index(a) > q.index(b) for a, b in combinations(p, 2))
        for p, row in zip(active, t, strict=True)
        for q, (g, n) in zip(P, row, strict=True)
    )
    D = []
    for h in range(len(K)):
        v = [min((row[i][0], i) for i in range(len(P)) if sig[i] == h) for row in t]
        assert all(
            sum(f == d and sig[j] == h for j, (f, n) in enumerate(row)) == 1
            for (d, i), row in zip(v, t, strict=True)
        )
        D.append(v)
    return t, D
