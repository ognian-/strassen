"""Exact path and cube orders. Every position is a particular product."""

from collections import defaultdict, deque
from functools import cache

from ..fiftythree._loads import packed
from ..fiftythree.barriers import loads
from ..fiftythree.lineage import build, check
from ..fortyseven.common import get
from ._vertex import guide, local, ports, repeat, setup
from .common import old


@cache
def right(d, p):
    A, M, _ = setup(1, d)
    B, _ = local(1, d)
    X = p << len(A)
    cap = [0, 6, 14, 18][d]
    U = guide(A + M, X, X + (1 << len(A)) - 1, cap)
    T = repeat(B, U)
    assert sorted(T) == sorted(B)
    return T


@cache
def left(d, first):
    B, M = local(0, d)
    if d == 2:
        # Searching from the other end also picks the correct incoming bit.
        L = tuple(sorted(set(B + M)))
        T = repeat(B + M, reversed(guide(L, 0, (1 << len(L)) - 1, 14)))
        assert [x for x in T if x in M] == list(M)
    else:
        assert d == 3
        A, M, _ = setup(0, 3)
        # Subsets of the 84 distinct local masks in increasing mask order.
        # These are upper-bound witnesses. A search over minimum cuts and
        # two-cut minimizers produced the two internal checkpoints.
        D = [0, 1048575] if first else [35747855155068928, 150972621070069321957375]
        Q = (0, 1, 2) if first else (1, 2, 0)
        caps = (0, 10, 20) if first else (10, 18, 16)
        p = X = 0
        T = ()
        for i, Y, h in zip(Q, D + [(1 << len(A)) - 1], caps):
            t = p << len(A)
            U = guide(A + M, t | X, t | Y, h)
            T += repeat(B, U) + (M[i],)
            X = Y
            p |= 1 << i
    assert sorted(T) == sorted(B + M)
    return T


def group(E, script):
    m = len(E)
    n = 2 * m
    _H, G = ports(E)
    T, M, V = build(E, physical=True)
    check((8 * m, 2, 3), T)
    for policy in (0, 1):
        assert build(E, policy)[0] == T
    pool = defaultdict(deque)
    for i, (_, _, z) in enumerate(T):
        pool[packed(z, n)].append(i)
    order = []
    Done = set()
    aliases = []
    for s, k in script:
        v = s, k
        D = G[v]
        d = len(D)
        p = sum((i in Done) << j for j, i in enumerate(D))
        assert not p or s
        Q = right(d, p) if s else left(d, k == 0)
        B, K = local(s, d)
        assert s or not set(B) & set(K)
        start = len(order)
        for t in Q:
            if not s and t in K:
                e = D[K.index(t)]
                assert e not in Done
                Done.add(e)
                z = packed(M[e], n)
            else:
                z = sum(
                    ((t >> (j * 12)) & 4095) << (12 * (2 * e + s))
                    for j, e in enumerate(D)
                )
            order.append(pool[z].popleft())
        aliases.append([s, k, start, p])
    assert len(Done) == m and sorted(order) == list(range(57 * m))
    L = [T[i][2] for i in order]
    counts = list(loads(L))
    check((8 * m, 2, 3), tuple(T[i] for i in order))
    return {
        "script": aliases,
        "order": order,
        "loads": counts,
        "peak": max(counts),
        "shared": V,
    }


def path(r):
    E = [(i // 2, (i + 1) // 2) for i in range(2 * r)]
    P = [(1, 0)] + [v for i in range(r) for v in [(0, i), (1, i + 1)]]
    return group(E, P)


def run(times, inputs):
    z = get("vertexwidth", inputs)["costs"]
    T = old("frequencies")
    C = group(
        T["cycle"][0], [(0, 0), (0, 1), (1, 5), (0, 3), (1, 4), (0, 2), (1, 6), (1, 7)]
    )
    assert C["peak"] == z["cycle"][1][0] == 22
    P = [path(i) for i in [1, 2, 3, 6, 24]]
    assert all(f["peak"] == z["path"][1][0] == 14 for f in P)
    return {"cycle": C, "paths": P}
