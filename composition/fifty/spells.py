"""Attaining the positive variation of the absence demand by interval selection."""

from random import Random

from .common import old, past


def assign(slots):
    expiry = {}
    ends = []
    for i in reversed(range(len(slots))):
        expiry = {b: expiry.get(b, i) for b in slots[i][1]}
        ends.append(expiry)
    active = set()
    out = []
    for i, ((n, A), D) in enumerate(zip(slots, reversed(ends))):
        keep = active & A
        if len(keep) < min(n, len(active)) or n > len(A):
            return None, i

        def rank(v, *, D=D):
            return (-D[v], v)

        active = set((sorted(keep, key=rank) + sorted(A - keep, key=rank))[:n])
        out.append(sum(active))
    return out, None


def audit(p, order, k):
    from ..fortysix.compiler import model

    ops, m, _, users = model(p, 0)
    slots = []
    for i in [*order, 0]:
        V = {b for b, h in users.items() if not b & m and h & (m | 1)}
        slots.append((max(0, len(V) - k), {b for b in V if not b & ops.get(i, 0)}))
        if i:
            m ^= 1 << i
    price = sum(max(0, n - b) for (n, _), (b, _) in zip(slots, [(0, None)] + slots))
    sol, bad = assign(slots)
    if sol is not None:
        assert sum((x & ~y).bit_count() for x, y in zip(sol, [0] + sol)) == price
    return price, bad


def run(times, inputs):
    from ..fortyeight.compiler import programs
    from ..fortysix.compiler import graph, physical, plan

    log = []
    ref = {j: L for j, _, _, L, _ in old("rises")}
    for j, p, _ in programs():
        for h, v, b, T in ref[j]:
            A = [audit(p, T, k) for k in (14, 15)]
            assert h == sum(a for a, d in A) == b and all(d is None for a, d in A)
            log.append([j, h, v, A])
    rng = Random(50)
    controls = []
    for j in (1874, 7):
        p = plan(past(45, "third")["cases"][j][1:])
        m, L, E, V = graph(p)
        first = {}
        if V(m)[2] == 999:
            continue
        for t in range(500):
            order = []
            x = m
            while x:
                i, x = rng.choice([(i, y) for i, y in E(x) if V(y)[2] < 999])
                order.append(i)
            for k in (15, 14, 13, 12):
                if k in first:
                    continue
                h, d = audit(p, order, k)
                if d is not None:
                    b = physical(p, order, k)
                    assert b[1] > h
                    first[k] = [t, h, d, order, b]
        controls.append([j, first])
        E.cache_clear()
        L.cache_clear()
        V.cache_clear()
    return {"cases": log, "controls": controls}
