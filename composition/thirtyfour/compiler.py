"""Checked schedule rewrites, including a complete prefix antichain at cap 16."""

from functools import cache
from time import perf_counter
from collections import Counter
from ..thirtythree import compiler as c
from ..thirtytwo.peak import live
from .common import past


def model(plan, cut):
    ops = {
        i: sum(1 << j for j in {abs(a), abs(b)})
        for i, (_, a, b) in enumerate(plan["ops"], 19)
    }
    full = sum(1 << j for j in ops)
    end = sum(1 << abs(x) for x in plan["outputs"])
    uses = {
        1 << j: sum(1 << i for i in ops if ops[i] >> j & 1) | ((end >> j) & 1)
        for j in range(1, len(ops) + 19)
    }
    return ops, full, (2 << cut) - 1, uses


def transitions(data, left):
    ops, full, bar, uses = data
    options = (left & bar) or left
    while options:
        b = options & -options
        options ^= b
        i = b.bit_length() - 1
        args = ops[i]
        if args & left:
            continue
        drop = 0
        while args:
            j = args & -args
            args -= j
            drop += not uses[j] & ((left ^ b) | 1)
        yield i, drop


def obstruction(plan, cut):
    data = model(plan, cut)
    ops, full, _, uses = data
    # No retiring-first reduction. Record the entire reachable ideal at 16.
    current = {full}
    layers = []
    dead = []
    while current:
        after = set()
        layers.append(sorted(full ^ q for q in current))
        for left in sorted(current):
            load = sum(1 for b, u in uses.items() if not b & left and u & (left | 1))
            nxt = [i for i, d in transitions(data, left) if load + 1 - d <= 16]
            if not nxt:
                assert left and load == 16
                dead.append([full ^ left, [i for i, _ in transitions(data, left)]])
            after.update(left ^ (1 << i) for i in nxt)
        current = after
    return [layers, dead]


def solve(plan, cut, dates, reuse, urgent):
    data = model(plan, cut)
    ops, full, _, uses = data
    built = 0

    def due():
        nonlocal built
        built += 1
        rows = []
        mask = 0
        for t, i in sorted((t, i) for i, t in dates.items()):
            mask |= 1 << i
            for j in reversed(ops):
                if mask >> j & 1:
                    mask |= ops[j] & full
            rows.append((mask, t))
        return rows

    static = due() if reuse else None
    start = sum(1 for b, u in uses.items() if u and not b & full)
    visits = []
    for cap in range(start, 23):

        @cache
        def rec(left, load):
            if not left:
                return ()
            pos = (full ^ left).bit_count()
            active = [
                (m & left, t - pos) for m, t in (static if reuse else due()) if m & left
            ]
            if any(m.bit_count() > t for m, t in active):
                return None
            force = next((m for m, t in active if m.bit_count() == t), left)
            choices = []
            for i, d in transitions(data, left):
                if not force >> i & 1 or load + 1 - d > cap:
                    continue
                if d and not active:
                    # Moving a ready retiring operation to the front cannot increase load.
                    choices = [(0, 0, i, d)]
                    break
                date = next((t for m, t in active if m >> i & 1), 999)
                choices.append((date, -d, i, d) if urgent else (-d, date, i, d))
            for _, _, i, d in sorted(choices):
                r = rec(left ^ (1 << i), load + 1 - d)
                if r is not None:
                    return (i, *r)

        path = rec(full, start)
        visits.append(rec.cache_info().currsize)
        rec.cache_clear()
        if path:
            prog, ren = c.replay(plan, path)
            assert live(prog) == cap and all(ren[i] - 18 <= t for i, t in dates.items())
            return [cap, visits, built, path]
    return [None, visits, built, ()]


def run(times, inputs):
    hist = Counter()
    certificates = []
    results = []

    def test(plan, cut, dates, opt):
        arms = []
        for reuse, urgent in [(False, False), (True, False), (True, True)]:
            k = str((reuse, urgent))
            start = perf_counter()
            q = solve(plan, cut, dates, reuse, urgent)
            times[k] = times.get(k, 0) + perf_counter() - start
            assert q[0] == opt, (opt, q[:3])
            arms.append(q)
        assert arms[0][:2] == arms[1][:2] and arms[0][-1] == arms[1][-1]
        return arms

    for (tag, cut, plan), row in zip(c.schedules(), past(32, "peak"), strict=True):
        assert row[2] == 17
        cert = obstruction(plan, cut)
        if cert not in certificates:
            certificates.append(cert)
        j = certificates.index(cert)
        hist[j] += 1
        results.append([tag, cut, j, test(plan, cut, {}, 17)])
    _, k, pos, *_ = c.prev("schedules")["example"]
    j = next(r[4] for r in c.prev("schedules")["rows"] if r[:2] == [k, pos])
    rows, inv, b, *_ = c.earlier("boundary")["winners"][k]
    base, slots = c.c.make(
        list(c.c.blocks()), c.c.get("compiler", c.c.XXV)["records"][pos]
    )
    choices = list(c.alternatives(tuple(map(tuple, rows)), tuple(map(tuple, inv)), b))
    faces = []
    for f, h, peak, *_ in past(32, "deadlines"):
        (_, cut, *_), plan = c.reverse(base, slots, choices[j], f)
        prod = c.labels(plan)
        dates = {
            prod[sorted(prod)[i]]: past(32, "schedules")["deadlines"][i] for i in h
        }
        faces.append([f, h, dates, test(plan, cut, dates, peak)])
    assert len(faces) == 118
    bad = {min(prod.values()): 0}
    assert c.minimum(plan, cut, bad)[0] is None
    return dict(
        certificates=certificates,
        usage=hist,
        rows=results,
        faces=faces,
        impossible=test(plan, cut, bad, None),
    )
