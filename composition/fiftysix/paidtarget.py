"""Price particular cheapest endpoints inaccessible at a lower reserve."""

from functools import cache

from ..fiftyfive.editsquare import roots
from ..fiftyfour._excess import Near, corridor, replay
from ..fiftyfour.endprice import components
from ..fiftythree._cut import check, preprocess, source, table
from .maskprice import exact


def select(D, h):
    """Eligible unit-excess endpoints outside the lower-reserve component."""
    M = Near((D[0] - 1, D[1]))
    O = Near((D[0] - h, D[1]))
    O.front = [O.total]
    Q = M.conv(O)
    C = components(M)
    J = Near((D[0] - h + 1, D[1]))
    J.front = [J.total]
    j = M.conv(J)
    (F,) = [q for q in C if M.shared(q, Q)]
    f = exact(M, j, F, True)
    return M, O, f


def choose(M, f, O, l):
    @cache
    def rec(u, v):
        if u == 1:
            return ()
        for x, a in M.nodes[u]:
            for y, b in O.nodes[v]:
                if x & ~y if l else y & ~x:
                    continue
                if (w := rec(a, b)) is not None:
                    return ((x, y), *w)
        return None

    g = rec(f, O.total)
    rec.cache_clear()
    return tuple(zip(*g, strict=True))


def closest(V, L, goal):
    left = [L]
    right = roots(V, goal, 0)
    while (x := V.shared(left[-1], right[-1])) is None:
        side = right if len(right) <= len(left) else left
        w = V.image(side[-1])
        assert w != side[-1]
        side.append(w)
    V.front = left
    prefix = V.trail(len(left) - 1, x)
    V.front = right
    suffix = V.trail(len(right) - 1, x)
    return x, prefix, suffix, [[V.sizes[w] for w in row] for row in [left, right]]


def reverse(word):
    return [[a, b, y, x] for a, b, x, y in reversed(word)]


def solve(S, W, p, l):
    h = [3, 4][l]
    D = corridor(W[l], p, h)
    M, O, f = select(D, h)
    bill = D[0] - h
    bill2, G = corridor(W[1 - l], p, 0)
    other = Near((bill2, G))
    target, held = choose(M, f, other, l)
    assert check(S, 1 - l, p, held) == bill2
    assert check(S, l, p, target) == bill + 1
    V = Near(D)
    middle, first, last, sizes = closest(V, V.conv(O), target)
    start, _ = replay(S, l, p, bill, middle, reverse(first))
    steps = first + reverse(last)
    dst, fees = replay(S, l, p, bill, start, steps)
    assert tuple(dst) == target and fees[0] == 0 and max(fees) == h and fees[-1] == 1
    assert all(not (x & ~y if l else y & ~x) for x, y in zip(dst, held, strict=True))
    return {
        "side": 12 + l,
        "reserve": h,
        "outside": M.sizes[f],
        "balls": sizes,
        "target": target,
        "other": held,
        "start": start,
        "fees": fees,
        "length": len(steps),
        "steps": steps,
    }


def run(times, inputs):
    S, P = next(source())[2:]
    W = [preprocess(table(S, l)) for l in range(2)]
    return [solve(S, W, P[9], l) for l in [0, 1]]
