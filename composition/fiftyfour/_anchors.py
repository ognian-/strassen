"""Critical cores and equality expansion at individual vertices."""

from collections import Counter
from functools import cache
from math import comb

from ..fortyseven.common import get
from .cores import native


def graph(n, m):
    return [
        (i, j)
        for k, (i, j) in enumerate([(i, j) for j in range(n) for i in range(j)][::-1])
        if m >> k & 1
    ]


def catalogue(inputs, limit=11):
    raw = (
        str(limit)
        + "\n"
        + "".join(
            f"{r[0]} {m}\n"
            for r, c, L in get("cores", inputs)
            if r[0] <= limit
            for m, a in L
        )
    )
    for line in native("anchors", [], raw):
        n, p, m, a, d, op, f, t, *b = map(int, line.split())
        H = list(zip(b[: 2 * t : 2], b[1 : 2 * t : 2]))
        support, num, *tail = b[2 * t :]
        assert len(tail) == 2 * num and t == 1 and support.bit_count() == 1
        yield [
            n,
            p,
            m,
            a,
            d,
            op,
            f,
            H[0],
            support.bit_length() - 1,
            list(zip(tail[::2], tail[1::2])),
        ]


def factors(row):
    n, p, m, _a, _d, op, _f, _H, _s, Z = row
    E = graph(n, m)
    A = [[] for _ in range(n)]
    for i, j in E:
        if j >= p:
            A[i].append(j)
            A[j].append(i)
    for i, L in enumerate(A):
        banned = set()
        for v, w in Z:
            if v == i:
                r = sum(1 << j for j, z in enumerate(L) if w >> z & 1)
                assert r.bit_count() == w.bit_count() and 0 < r < (1 << len(L)) - 1
                banned.add(r)
                if i >= p:
                    banned.add(((1 << len(L)) - 1) ^ r)
        yield len(L), op >> i & 1, tuple(sorted(banned))


@cache
def leaf(t, m, optional):
    if t == 1:
        return 1
    return sum(
        (-1) ** i * comb(t - optional, i) * (t - i) ** (m + t - 2)
        for i in range(t - optional + 1)
    )


@cache
def rooted(t, M, full, optional, banned):
    if t == 1:
        return 1
    z = 0
    S = M
    while S:
        if S not in banned and (S != full or optional):
            for b in range(1, t):
                z += (
                    comb(t - 2, b - 1)
                    * b
                    * rooted(b, S, full, optional, banned)
                    * rooted(t - b, M ^ S, full, optional, banned)
                )
        S = (S - 1) & M
    return z


def local(t, m, optional, banned):
    if not banned or t == 1:
        return leaf(t, m, optional)
    return rooted(t, (1 << m) - 1, (1 << m) - 1, optional, banned)


@cache
def multiply(sites, extra, p):
    # Sequentially allocate fresh labels and count all trees and endpoints.
    ordinary = len(sites) - p
    stock = ordinary + extra
    Z = Counter({(): 1})
    for i, (m, o, T) in enumerate(sites):
        W = Counter()
        for shape, r in Z.items():
            used = sum(shape)
            available = stock - max(i - p, 0) - used
            for b in range(extra - used + 1):
                q = comb(available, b + int(i >= p)) * local(b + 1, m, o, T)
                if q:
                    a = tuple(sorted((*shape, b))) if b else shape
                    W[a] += q * r
        Z = W
    return Z
