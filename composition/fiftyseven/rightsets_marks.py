"""A selectable fifth-count example on an inherited game-14 prefix."""

from functools import cache

from ..fiftyfive._receiptcheck import branch, cash, options
from ..fiftyfour._warmplans import source
from .rightsets import read


def instance(index):
    G, _ = source()
    states, bit, _ = G[0]
    plan = read("receipts", 55)["rules"]["full"]["plans"][index][-1]
    it = iter(plan)
    S = (1 << len(states)) - 1

    @cache
    def done(S, i):
        return any(not S & ~g for g in G[i][2])

    def decode(S, i):
        v = next(it)
        if i == 2 and (done(S, 2) or done(S, 3)):
            assert v == -2
            return (-2, decode(S, 0), decode(S, 1))
        if i < 2 and done(S, i):
            assert not v
            return (0,)
        x = v % 4096 // 4
        _, groups = branch(states, S, x, bit)
        return (v % 4096, *(decode(a, i) for a in groups))

    return states, bit, done, decode(S, 2)


def run():
    states, bit, done, tree = instance(1)
    return [audit(states, bit, done, tree, x) for x in (596, 636)]


def audit(states, bit, done, tree, fifth):
    records = []

    def visit(S, i, N, p, h, used, w, c, due, reset, v, paid):
        disclosure = i == 2 and (done(S, 2) or done(S, 3))
        if disclosure:
            assert N is None or N[0] == -2
            both = [
                visit(
                    S,
                    j,
                    None if N is None else N[j + 1],
                    p,
                    h,
                    used,
                    w,
                    c,
                    due,
                    reset,
                    v,
                    paid,
                )
                for j in (0, 1)
            ]
            return tuple(map(sum, zip(*both, strict=True)))
        if i < 2 and done(S, i):
            assert N is None or N[0] == 0
            records.append([p, v, paid])
            return 0, 0
        if p == (1, 0, 1):
            N = None
            x, k = 556, 1
        elif p == (1, 0, 1, 1):
            x, k = fifth, 1
        elif p == (2, 0):
            N = None
            x, k = 296, 0
        elif p == (2, 0, 1):
            x, k = 363, 2
        else:
            assert N and N[0] > 0
            x, k = divmod(N[0], 4)
        l, D = branch(states, S, x, bit)
        collision = bool(x & used)
        assert not collision or len(h) >= 2
        a, m, e, _f, c1, r = options(x, w, c, due, collision, 5 - len(h), bit, k, 0)
        if reset and collision:
            savings = {}
            for t, y in enumerate(h, 1):
                if cash(x, y, l, bit):
                    _, Q = branch(states, S, x ^ y, bit)
                    assert D == (Q if x > y else Q[::-1])
                    savings[t] = x.bit_count() - (x ^ y).bit_count()
            paid = [*paid, [x, savings]]
        marks = m.bit_count()
        for j, G in enumerate(D):
            u, bill = visit(
                G,
                i,
                None if N is None else N[j + 1],
                (*p, j),
                (*h, x),
                x if collision else used | x,
                k,
                c1,
                r,
                collision,
                v + a,
                paid,
            )
            marks += u
            e += bill
        return marks, e

    z = visit((1 << len(states)) - 1, 2, tree, (), (), 0, 1, 0, 3, False, 0, [])

    def height(slots):
        return max(
            v
            - sum(
                max((m for j, m in q.items() if j in slots), default=0) for x, q in paid
            )
            for p, v, paid in records
        )

    fixed = [[slot, height((slot,))] for slot in range(1, 5)]
    pairs = [[i, j, height((i, j))] for i in range(1, 5) for j in range(i + 1, 5)]
    peak = max(v for p, v, paid in records)
    return {
        "fifth": fifth,
        "control": z,
        "peak": peak,
        "fixed": fixed,
        "pairs": pairs,
        "paths": records,
    }
