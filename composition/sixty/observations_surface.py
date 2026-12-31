"""Free stopping in seven bits, with a hostile error or flag."""

from functools import cache
from itertools import product

from ..fiftyeight._observations_six import clip, dot
from ..fiftyfive.booleans import cap as oldcap
from ..fiftysix.firstballs import audit, ball, capacity, send
from .observations_paths import code


@cache
def permit(v):
    P, U, A, Z = v
    return tuple((Z - i * P - j * U - 1) // A for i in range(7) for j in range(11))


@cache
def bound(seq, improve=True):
    a = [(diameter(7, d) if improve else oldcap(7, d)) if d >= 0 else 0 for d in seq]
    return len(capacity([a[j : j + 11] for j in range(0, 77, 11)], True)) - 1


def certify():
    edges = (
        (7, 0, 0, -1),
        (-1, 0, 0, 1),
        (0, 11, 0, -1),
        (0, -1, 0, 1),
        (0, 0, 7, -1),
        (0, 0, -1, 1),
    )
    start = tuple(
        (77 // a, 77 // b, 77 // c, 77) for a, b, c in product((1, 7), (1, 11), (1, 7))
    )
    done = []
    miss = []

    def visit(V, H, t):
        z = tuple(map(permit, V))
        upper = tuple(map(max, zip(*z, strict=True)))
        n = bound(upper)
        if n < 128:
            done.append([n, t, V])
            return
        for v in V:
            if bound(permit(v)) >= 128:
                miss.append([v, bound(permit(v))])
                return
        lower = tuple(map(min, zip(*z, strict=True)))
        for k, (a, b) in enumerate(zip(upper, lower, strict=True)):
            if a <= b or a < 0:
                continue
            h = (*divmod(k, 11), a, -1)
            if min(dot(v, h) for v in V) < 0 < max(dot(v, h) for v in V):
                visit(*clip(V, H, h), t)
                visit(*clip(V, H, tuple(-v for v in h)), t)
                return
        miss.append([V, n])

    for t, extra in enumerate(
        [[(0, 10, 0, -1)], [(4, 4, 0, -1), (1, 4, 2, -1), (0, 6, 2, -1)]]
    ):
        V, H = start, edges
        for constraint in [(4, 0, 2, -1), (0, 7, 2, -1), *extra]:
            V, H = clip(V, H, constraint)
        visit(V, H, t)
    return done, miss


def diameter(n, d):
    if d < 0:
        return 0
    if n == d + 1:
        return 1 << d
    return diameter(n - 1, d) + diameter(n - 1, d - 2)


def deploy():
    codes = cache(code)
    C = codes(7)
    groups = tuple(ball(7, c) for c in C)
    index = {x: i for i, H in enumerate(groups) for x in H}

    @cache
    def names(n):
        return {x: c for i, c in enumerate(codes(n)) for x in ball(n, c)}

    def route(z, read, n):
        c = codes(n)[z]
        return codes(n).index(names(n)[send(c, read, n)])

    def send_exact(x, read):
        return route(x, read, 11), 0

    def send_ball(x, read):
        return C[route(index[x], read, 7)], 1

    def protected(x, read):
        return C[send(index[x], lambda y: read(y, True), 4)], 1

    def block(x, read, mode):
        i = send(index[x] // 2, read, 3)
        R = sorted(v for v, t in index.items() if t // 2 == i)
        if read(x in R):
            if mode:
                return C[2 * i + read(index[x] % 2, True)], 1
            return R[send(R.index(x), lambda y: read(y, True), 4)], 0
        T = sorted(v for v, t in index.items() if (t // 2 ^ i).bit_count() <= 1)
        assert len(T) == 64
        return T[send(T.index(x), read, 6)], 0

    def ordinary(x, read):
        i = send(index[x], read, 4)
        R = groups[i]
        T = sorted(v for v, t in index.items() if (t ^ i).bit_count() == 1)
        assert len(T) == 32
        if read(x in R or x in T[:8]):
            if read(x in R):
                return C[i], 1
            V = sorted(R | set(T[:8]))
            return V[send(V.index(x), read, 4)], 0
        V = sorted(R | set(T[8:]))
        return V[send(V.index(x), read, 5)], 0

    return [
        audit(7, f)
        for f in [
            send_exact,
            send_ball,
            protected,
            lambda x, y: block(x, y, False),
            lambda x, y: block(x, y, True),
            ordinary,
        ]
    ]


def run():
    done, miss = certify()
    assert not miss and len(done) == 2
    v = permit((35, 20, 28, 196))
    tables = []
    for n, t, V in done:
        upper = tuple(map(max, zip(*(permit(v) for v in V), strict=True)))
        tables.append([n, t, V, upper])
    return {
        "caps": [diameter(7, d) for d in range(7)],
        "old_and_new": [bound(v, False), bound(v)],
        "audit": deploy(),
        "cells": tables,
    }
