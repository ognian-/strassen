"""Fitting shorter paid payloads inside the old honest interrogation."""

from functools import cache

from ..fiftyfive.stopaddress import games
from ..fiftysix._datescope import books, instance, replay
from ..fortyseven.common import past
from ._write import emit


def cut(V, A, T, target):
    rows, n = instance(V, A)
    moves = [
        sum(1 << l for l, (_, x) in enumerate(rows) if x >> a & 1) for a in range(28)
    ]
    columns = [
        sum(1 << l for l, (v, x) in enumerate(rows) if v >> a & 1) for a in range(n)
    ]
    full = (1 << len(rows)) - 1

    @cache
    def tail(x, t):
        for a, b in enumerate(columns):
            if not x & ~b:
                return (-1, a, 0)
        if not t:
            return None
        for i, b in enumerate(moves):
            if not x & b or not x & ~b:
                continue
            u = tail(x & ~b, t - 1)
            if u is not None:
                v = tail(x & b, t - 1)
                if v is not None:
                    return i, u, v
        return None

    blocked = []

    def visit(i, x, h, d):
        if not h:
            r = tail(x, target - d)
            if r is None:
                blocked.append([i, d, x])
            return r
        q, a, b = T[i]
        if q < 0:
            assert d <= 11 and not x & ~columns[a]
            return (-1, a, 0)
        z = moves[q]
        left = visit(a, (x & ~z) | h, h & ~z, d + 1)
        right = visit(b, (x & z) | h, h & z, d + 1)
        return (q, left, right)

    Q = visit(0, full, full, 0)
    out = []

    def flatten(t):
        k = len(out)
        q, a, b = t
        out.append(t)
        if q >= 0:
            out[k] = (q, flatten(a), flatten(b))
        return k

    if not blocked:
        flatten(Q)
    return out, blocked, tail.cache_info().currsize


def run():
    (_shape, B, W, _), (_, A, V, _) = list(games())[:2]
    control = replay(
        W, B, past(62, "choicesfix")["tree"], books([7] * 14, [4] * 14, 2), 2
    )
    tries = []
    best = None
    for target in (12, 13):
        for k, r, T, *_ in past(58, "choicesprefix")[1][1]:
            if not T:
                continue
            Q, fail, size = cut(V, A, T, target)
            tries.append([target, r[0], len(T), len(fail), size, fail[:1]])
            if Q and best is None:
                codes = books([4, 4, 5, 5, 5, 5], [4] * 6, 3)
                after = replay(V, A, Q, codes, 3)
                before = replay(V, A, T, books([6] * 6, [3] * 6, 2), 2)
                best = [r[0], target, before, after, codes, Q]
    print(tries, flush=True)
    return {"control": control, "tries": tries, "best": best}


if __name__ == "__main__":
    emit(run)
