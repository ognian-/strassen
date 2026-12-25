"""Compute joint minimal permissions before knowing which domain will disappear."""

from ..fiftytwo.witness import domain
from ._counts import FULL, losses, options, subs, table


def insert(Q, w, v):
    if not v:
        return
    if w in Q:
        Q[w] |= v
    else:
        Q[w] = v


def minimal(A):
    result = {}
    for i in sorted(A):
        z = A[i]
        for j, r in result.items():
            if j & i == j:
                z &= ~r
        if z:
            result[i] = z
    return result


def joint(X, k, clip):
    A = table()[2]
    allsets = {}
    for u, m in options(X, k, clip).items():
        R = {0: m}
        for D in losses(k):
            B = X & ~D
            w = u & B if clip else u
            C = {}
            for v in subs(B):
                o = A[w][v] & m
                if o:
                    key = (domain(w) & domain(v)) << 10 | (w & v)
                    insert(C, key, o)
            P = {}
            for a, x in minimal(C).items():
                for b, y in R.items():
                    insert(P, a | b, x & y)
            R = minimal(P)
        for t, h in R.items():
            insert(allsets, t, h)
    Z = minimal(allsets)
    z = FULL
    for v in Z.values():
        z &= ~v
    assert not z
    out = []
    for mode in range(4):
        T = {}
        for t, h in Z.items():
            key = (t >> 10, domain(t & 1023), t & 1023, t)[mode]
            insert(T, key, h)
        C = minimal(T)
        pre = FULL
        for v in C.values():
            pre &= ~v
        assert not pre
        out.append(
            [153 - C.get(0, 0).bit_count(), sorted((t, h) for t, h in C.items() if t)]
        )
    return out


def run(times, inputs):
    result = []
    for k, c, stocks in (
        (1, True, (762, 766, 1023)),
        (1, False, (86, 582, 762, 766, 1006, 1023)),
        (2, False, (1015, 1023)),
        ((1, 2), False, (1015, 1023)),
    ):
        for X in stocks:
            result.append([k, c, X, joint(X, k, c)])
    return result
