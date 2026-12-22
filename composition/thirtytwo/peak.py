"""Exact retiring-first search, preserving the seven-adjoint barrier."""

from functools import cache

from ..thirtyone.schedules import alternatives, c, live, reverse, verify
from .common import earlier, prev


def minimum(plan, cut, deadlines=None, released=()):
    deps = [sum(1 << j for j in {abs(x), abs(y)}) for op, x, y in plan["ops"]]
    all_ops = sum(1 << i for i in range(19, len(deps) + 19))
    end = sum(1 << abs(x) for x in set(plan["outputs"]))
    users = {
        i: sum(1 << j for j, d in enumerate(deps, 19) if d >> i & 1)
        | (1 if end >> i & 1 else 0)
        for i in range(1, len(deps) + 19)
    }
    start = sum(bool(users[i]) for i in range(1, 19))
    first = (1 << (cut + 1)) - 1
    free = sum(1 << i for i in released)
    visits = []
    ancestors = {}
    for i, parents in enumerate(deps, 19):
        stack = 1 << i
        for j in range(19, i):
            if parents >> j & 1:
                stack |= ancestors[j]
        ancestors[i] = stack
    due = []
    prior = 0
    for i, t in sorted((deadlines or {}).items(), key=lambda z: z[1]):
        prior |= ancestors[i]
        due.append((prior, t))
    for cap in range(start, 23 if deadlines else 19):

        @cache
        def rec(left, load):
            if not left:
                return ()
            options = []
            pos = (all_ops ^ left).bit_count()
            active = [(k & left, t - pos) for k, t in due if k & left]
            if any(k.bit_count() > t for k, t in active):
                return None
            v = left & (first | free) if left & first else left
            for k, t in active:
                if k.bit_count() == t:
                    v &= k
                    break
            while v:
                b = v & -v
                v -= b
                i = b.bit_length() - 1
                if deps[i - 19] & left:
                    continue
                x, y = map(abs, plan["ops"][i - 19][1:])
                loss = sum(not users[j] & (left ^ b | 1) for j in {x, y})
                if loss and not active:
                    p = rec(left ^ b, load + 1 - loss)
                    return None if p is None else (i, *p)
                if load + 1 - loss <= cap:
                    options.append(
                        (-loss, next((t for k, t in active if k & b), 999), i)
                    )
            for neg, _, i in sorted(options):
                p = rec(left ^ (1 << i), load + 1 + neg)
                if p is not None:
                    return (i, *p)

        path = rec(all_ops, start)
        visits.append(rec.cache_info().currsize)
        rec.cache_clear()
        if path is not None:
            ren = {i: i for i in range(1, 19)}

            def label(x):
                return ren[abs(x)] * (1 if x > 0 else -1)

            ops = []
            for j in path:
                op, a, b = plan["ops"][j - 19]
                ops.append([op, label(a), label(b)])
                ren[j] = len(ops) + 18
            obj = dict(plan, ops=ops, outputs=list(map(label, plan["outputs"])))
            assert all(ren[i] - 18 <= t for i, t in (deadlines or {}).items())
            verify(obj)
            assert live(obj) == cap
            return [cap, visits, path]
    if deadlines:
        return [None, visits, []]
    raise ValueError()


def run(times, inputs):
    panel = prev("schedules")
    cells = c.get("compiler", c.XXV)["records"]
    lib = list(c.blocks())
    trials = earlier("boundary")["winners"]
    out = []
    for k, pos, mult, peak, j, f, r in panel["rows"]:
        if peak != 18:
            continue
        rows, inv, b, n, proof = trials[k]
        base, slots = c.make(lib, cells[pos])
        choices = list(alternatives(tuple(map(tuple, rows)), tuple(map(tuple, inv)), b))
        (wire, cut, *_), plan = reverse(base, slots, choices[j], f)
        out.append([k, pos, *minimum(plan, cut)])
    return out
