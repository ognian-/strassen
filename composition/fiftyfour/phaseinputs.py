"""Separate reports for a signed comparison. Check paths and all small partitions."""

from fractions import Fraction as Q
from functools import cache
from itertools import product

from ..fortyseven.common import get


def price(X, Y, M, N):
    a, b = X
    c, d = Y
    k = 2 * min(M, N) - 1
    options = [(Q(max(0, b - c), k), 0, k), (Q(max(0, d - a), k), 1, k)]
    for i, w, l in ((0, d - c, 2 * min(M - 1, N)), (1, b - a, 2 * min(M, N - 1))):
        if l:
            options.append((Q(w, l), i, l))
    return min(options)


def realize(X, Y, M, N):
    r, i, k = price(X, Y, M, N)
    begin = [X[0], Y[0]]
    stops = [X[1], Y[1]]
    groups = [[], []]
    for _ in range(k):
        a, b = begin[i], min(stops[i], begin[1 - i] + r)
        if b >= stops[i]:
            groups[i].append((a, b))
            groups[1 - i].append((begin[1 - i], stops[1 - i]))
            break
        if b > a:
            groups[i].append((a, b))
            begin[i] = b
        i = 1 - i
    else:
        raise AssertionError((X, Y, M, N, r, i, k))
    assert len(groups[0]) <= M and len(groups[1]) <= N
    actual = max(max(0, min(v - s, t - u)) for (u, v), (s, t) in product(*groups))
    assert actual == r
    return r, groups


def sequences(M, N):
    # Every monotone route before its final step has at least one free
    # interval on each side. Include repeats.
    def walk(k, l, t):
        if not k or not l:
            yield t
        else:
            yield from walk(k - 1, l, t + (0,))
            yield from walk(k, l - 1, t + (1,))

    return tuple(walk(M, N, ()))


def last(X, Y, seq):
    # Propagate upper endpoints from the original opposite starts.
    t = None
    n = 0
    for d in seq:
        if t != d:
            t = d
            n += 1
    goal = (X, Y)[seq[-1]][1]
    base = (X, Y)[1 - seq[0]][0]
    return Q(max(0, goal - base), n)


@cache
def partitions(n):
    if n == 1:
        return (((0, 0),),)
    out = []
    for blocks in partitions(n - 1):
        for k, (a, b) in enumerate(blocks):
            out.append(blocks[:k] + ((a, n - 1),) + blocks[k + 1 :])
        out.append(blocks + ((n - 1, n - 1),))
    return out


def grid(n):
    # All partitions, including noncontiguous ones. Store extrema only
    # since a comparison on a product block attains its losses there.
    T = partitions(n)
    pairs = []
    for shift in (-1, 0, 1):
        menus = set()
        count = 0
        for A, B in product(T, repeat=2):
            if all(
                2 * (v - s) <= shift or 2 * (t - u) <= -shift
                for (u, v), (s, t) in product(A, B)
            ):
                count += 1
                menus.add((len(A), len(B)))
        edge = sorted(
            (i, j)
            for i, j in menus
            if not any(a <= i and b <= j and (a, b) != (i, j) for a, b in menus)
        )
        if shift:
            assert edge == [(n, n)]
        else:
            x = (n + 1) // 2
            assert edge == sorted({(x, n + 1 - x), (n + 1 - x, x)})
        pairs.append([shift, count, edge])
    return [n, len(T), pairs]


def run(times, inputs):
    # Verify both physical separations used in the reduction.
    tests = [
        get("phaseflags", inputs)["strict"][3],
        get("phasepairs", inputs)["separation"],
    ]
    for a, b in tests:
        assert a and b and set(map(tuple, a)).isdisjoint(map(tuple, b))
    runs = []
    for M, N in product(range(1, 7), repeat=2):
        paths = sequences(M, N)
        n = 0
        center = Q(10, min(2 * M, 2 * N, M + N - 1))
        assert price((0, 10), (0, 10), M, N)[0] == center
        for a, b in ((0, 0), (0, 2), (0, 4)):
            for c, d in (
                (0, 4),
                (1, 3),
                (-1, 4),
                (-2, 6),
                (0, 1),
                (3, 7),
                (2, 2),
                (-2, 0),
                (1, 1),
            ):
                x, y = (a, b), (c, d)
                r, _ = realize(x, y, M, N)
                assert r == min(last(x, y, w) for w in paths)
                n += 1
        runs.append([M, N, n, len(paths), str(center)])
    return {"runs": runs, "grids": [grid(n) for n in range(1, 7)]}
