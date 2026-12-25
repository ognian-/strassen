"""Reinstallation after a partial announcement and one change of waiter."""

from itertools import combinations, product

from .common import old


def fee(q):
    return sum(set(q) - {4}), int(4 in q)


def paths(req, S, moves=1, installed=False):
    goal = (2, 3, req)

    def missed(q):
        return sum(t != u for t, u in zip(goal, q))

    def legal(q, j):
        return len({(x, i == j) for i, x in enumerate(q)}) == 3

    k = 3 - sum(S)
    choices = {}
    for q, r in product(product((2, 3, 4), repeat=3), repeat=2):
        if not all(legal(q, j) for j in S) or not legal(r, k):
            continue
        d = sum(x != y for x, y in zip(q, r))
        if not 1 <= d <= moves or installed and not set(r) <= set(q):
            continue
        a, b = fee(q)
        c, e = fee(q + r)
        key = (
            a + int(len(set(q)) < 3),
            b,
            missed(q),
            c + int(len(set(r)) < 3),
            e,
            missed(r),
            d,
        )
        choices.setdefault(key, (q, r))
    return choices


def tariffs(row, p, f, w, h):
    a, b, c, d, e, g, k = row
    return (a + b * p + c * f, d + e * p + g * f + k * w + h)


def frontier(P):
    from z3 import Or, Reals, SolverFor, sat, unsat

    p, f, w, h = Reals("p f w h")
    R = 5 + p + f
    keep = sorted(
        t for t in P if not any(t != v and all(a >= b for a, b in zip(t, v)) for v in P)
    )
    redundant = []
    for row in reversed(keep[:]):
        x = SolverFor("QF_LRA")
        x.add(p >= 0, f >= 0, w >= 0, h >= 0)
        x.add(*(v < R for v in tariffs(row, p, f, w, h)))
        for key in keep:
            if key != row:
                x.add(Or(*(t >= R for t in tariffs(key, p, f, w, h))))
        a = x.check()
        if a == unsat:
            keep.remove(row)
            redundant.append(row)
        else:
            assert a == sat
    return keep


def regions(req, S, p, f, w, h, extra):
    match = S == (req - 2, 2)
    if match:
        return p > 1 + w + h or f + w + h < 2
    cheap = max(f, w + h) < 2 if req == 2 else f + w + h < 2
    late = extra and req == 3 and 1 + 2 * w + h < f < 2
    return p > 1 + max(0, w + h - f) or cheap or late


def run(times, inputs):
    result = []
    assert old("menus")["arms"]
    for req, S in product((2, 3), combinations(range(3), 2)):
        log = []
        for moves, fixed in [(1, True), (1, False), (3, False)]:
            P = paths(req, S, moves, fixed)
            keep = frontier(P)
            for p, f, w, h in product(range(7), repeat=4):
                cheap = any(
                    max(tariffs(k, p / 2, f / 2, w / 2, h / 2)) < 5 + p / 2 + f / 2
                    for k in keep
                )
                assert cheap == regions(req, S, p / 2, f / 2, w / 2, h / 2, moves == 3)
            log.append([len(P), [[r, P[r]] for r in keep]])
        result.append([req, S, log])
    return result
