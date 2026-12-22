"""Exact reload and duration constraints, counted at live cuts."""

from functools import cache
from ..thirtyeight.compiler import model, transitions, c
from .common import get


def bits(mask):
    while mask:
        yield mask & -mask
        mask &= mask - 1


def search(plan, cap):
    data = model(plan, 0)
    ops, full, _, uses = data
    budget = 17 - cap

    @cache
    def live(left):
        return sum(b for b, u in uses.items() if not b & left and u & (left | 1))

    @cache
    def edges(left):
        return sorted(transitions(data, left), key=lambda t: -t[1])

    # The first full spill must occur before any return, by the
    # cap-16 ideal obstruction. Restore only on actual consumption.
    seen = {}

    def visit(left, absent, n, room):
        if not left:
            if n == budget:
                for x in plan["outputs"]:
                    absent &= ~(1 << abs(x))
                    room -= absent.bit_count()
                if room >= 0:
                    return ()
            return
        key = left, absent, n
        if room <= seen.get(key, -1):
            return
        before = live(left).bit_count()
        for i, d in edges(left):
            keep = absent & ~ops[i]
            if keep != absent and n < budget:
                continue
            if before - keep.bit_count() > cap:
                continue
            tail = left ^ (1 << i)
            over = before + 1 - d - keep.bit_count() > cap
            if over and n == budget:
                continue
            fee = keep.bit_count() + over
            if room < fee:
                continue
            for b in bits(live(tail) & ~keep) if over else (0,):
                q = visit(tail, keep | b, n + over, room - fee)
                if q is not None:
                    return ((i, keep | b), *q)
        seen[key] = room

    assert live(full).bit_count() == 15
    low = -1
    high = 200
    best = None
    while low + 1 < high:
        limit = high if best is None else (low + high) // 2
        for first in bits(live(full)) if cap == 14 else [0]:
            path = visit(full, first, int(bool(first)), limit - int(bool(first)))
            if path is None:
                continue
            c.replay(plan, [i for i, _ in path])
            left = full
            out = first
            lengths = [out.bit_count()]
            spills = int(bool(out))
            for i, z in path:
                assert (i, dict(edges(left))[i]) in edges(left)
                keep = out & ~ops[i]
                assert (live(left) & ~keep).bit_count() <= cap
                left ^= 1 << i
                assert not keep & ~z and not z & ~live(left)
                spills += (z & ~keep).bit_count()
                assert (live(left) & ~z).bit_count() <= cap
                lengths.append(z.bit_count())
                out = z
            assert not left and spills == budget
            for x in plan["outputs"]:
                out &= ~(1 << abs(x))
                lengths.append(out.bit_count())
            assert not out and sum(lengths) <= limit
            best = [len(seen), sum(lengths), first, path]
            high = sum(lengths)
            if cap == 14:
                return best
            break
        else:
            if best is None:
                return [len(seen), None]
            low = limit
    return best


def compute(plan):
    return [search(plan, b) for b in (14, 15)]


def run(times, inputs):
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(2) as pool:
        return solve(pool)


def solve(pool):
    result = []
    memo = {}
    for (tag, cut, plan), ref in zip(c.schedules(), get("compiler"), strict=True):
        ops, full, _, uses = model(plan, 0)
        key = (
            tuple(ops.values()),
            tuple(uses.values()),
            tuple(map(abs, plan["outputs"])),
        )
        if key not in memo:
            memo[key] = len(result), pool.submit(compute, plan)
        j, rows = memo[key]
        result.append([tag, j, rows if j == len(result) else None])
    for i, (_, _, plan) in enumerate(c.schedules()):
        tag, j, fut = result[i]
        if fut is not None:
            result[i][2] = fut.result()
        for r in result[j][2]:
            if r[1] is not None:
                c.replay(plan, [i for i, _ in r[-1]])
    return result
