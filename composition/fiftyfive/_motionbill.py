"""Charge prefix stopping and unrestricted subpanels on one installed menu."""

from collections import defaultdict
from functools import cache
from math import perm

import numpy as np

from ..fiftyfour._walkmenus import blockers, ids, mask
from ..fiftyfour.walkbits import bits
from ..liv_pilot.punctures import conjugacy, reduce_word


def local(x, U):
    return sum(1 << j for j, t in enumerate(U) if x >> (t - 1) & 1)


def named(s, U):
    return [U[j - 1] for j in ids(s)]


def measures(W, U, free):
    slots = {x: 1 << j for j, x in enumerate(U)}
    obs = tuple((slots[abs(x)], x) for x in W if abs(x) in slots)
    use = 0
    for t, _ in obs:
        use |= t

    @cache
    def reduced(s):
        w = tuple(x for t, x in obs if s & t)
        return conjugacy(w) if free else reduce_word(w)

    return lambda s: reduced(s & use)


def price(k, length):
    return (bits(9 * k + 1) + bits(2 * k) * length) if k else 0


def choose(C, menus):
    assigned = defaultdict(list)
    for _, _, L, q, h in C:
        j = next(j for j, U in enumerate(menus) if all(mask(U) & x for x in q))
        assigned[j].append((L, q))
    return assigned


def order(rows, U, outcomes, free, R):
    """First sufficient prefix. Per step, price all newly completed classes."""
    m = len(U)
    total = 1 << m
    masks = np.arange(total)
    counts = np.array([i.bit_count() for i in range(total)])
    head = np.array([price(k, 0) for k in range(m + 1)])[counts]
    width = np.array([bits(2 * k) if k else 0 for k in range(m + 1)])[counts]
    sides = 11 + 2 + 5
    add = sides + 7 * counts + head
    charges = np.zeros((total, m), dtype=int)
    maxes = np.zeros_like(charges)
    details = []
    for L, Q in rows:
        failures = tuple(local(x, U) for x in Q)
        valid = np.ones(total, dtype=bool)
        for x in failures:
            valid &= (masks & x) != 0
        assert valid[-1]
        entries = {i: measures(outcomes[i], U, free) for i in L}
        details.append((L, failures, entries))
        if not Q:
            continue
        terminal = valid & np.logical_or.reduce(
            [(valid & ~valid[masks ^ (1 << j)]) for j in range(m)]
        )
        tested = np.flatnonzero(terminal)
        cost = np.zeros(total, dtype=int)
        peak = np.zeros(total, dtype=int)
        for i in L:
            read = entries[i]
            n = np.fromiter((len(read(s)) for s in tested.tolist()), dtype=int)
            value = add[tested] + width[tested] * n
            cost[tested] += value
            peak[tested] = np.maximum(value, peak[tested])
        for j in range(m):
            ends = valid & ~valid[masks ^ (1 << j)]
            charges[ends, j] += cost[ends]
            maxes[ends, j] = np.maximum(maxes[ends, j], peak[ends])

    def optimize():
        # A later high bill can hide a former peak advantage. Keep every
        # nondominated pair until the common bank threshold is known.
        best = [[(0, 0, ())]]
        for s in range(1, total):
            choices = []
            for b in ids(s):
                j = b - 1
                C = int(charges[s, j])
                D = int(maxes[s, j])
                for a, f, h in best[s ^ (1 << j)]:
                    choices.append((max(a, D), f + C, h + (j,)))
            keep = []
            for choice in sorted(choices):
                if not keep or choice[1] < keep[-1][1]:
                    keep.append(choice)
            best.append(keep)
        return best[-1]

    def check(s, entries):
        seen = {}
        for i, read in entries.items():
            w = read(s)
            t = R[i]["free" if free else "word"]
            assert seen.setdefault(w, t) == t

    def bill(strategy):
        # Empty prefix is legal before any measurements on a singleton target class.
        result = []
        for L, Q, entries in details:

            def charges_for(s, entries=entries):
                k = s.bit_count()
                F = [price(k, len(read(s))) for read in entries.values()]
                return [
                    (
                        k,
                        x,
                        7 * k,
                        bits(perm(m, k)),
                        sides + 7 * k + x,
                        sides + x + bits(perm(m, k)),
                        sides + x,
                    )
                    for x in F
                ]

            if strategy is None:

                def score(s):
                    v = [a[4] for a in charges_for(s)]
                    return (sum(v), max(v), s)

                s = min(blockers(Q), key=score)
            else:
                s = 0
                for j in strategy:
                    if all(s & x for x in Q):
                        break
                    s |= 1 << j
            assert all(s & x for x in Q)
            check(s, entries)
            result.extend(charges_for(s))
        return result

    front = {}
    for bound, _, seq in optimize():
        data = bill(seq)
        assert max(r[4] for r in data) == max(bound, sides)
        front[bound] = ([U[j] for j in seq], data)
    return front, bill(None), bill(list(range(m)))


def tariff(C, menus, W, free, R):
    groups = choose(C, menus)
    bills = defaultdict(list)
    setup = []
    fronts = []
    for j, U in enumerate(menus):
        front, any_subset, sorted_order = order(groups[j], U, W, free, R)
        fronts.append(front)
        bills["free_subset"] += any_subset
        bills["sorted"] += sorted_order
        setup.append(
            [
                len(groups[j]),
                sum(len(L) for L, _ in groups[j]),
                bits(perm(54, len(U))),
                {"sorted": U},
            ]
        )
    envelope = []
    points = {}
    for cap in sorted(set().union(*fronts)):
        if any(min(F) > cap for F in fronts):
            continue
        active = [F[max(q for q in F if q <= cap)] for F in fronts]
        total = sum(r[4] for seq, rows in active for r in rows)
        if envelope:
            assert total < envelope[-1][1]
        assert max(r[4] for seq, rows in active for r in rows) == cap
        envelope.append([cap, total, [seq for seq, rows in active]])
        points[cap] = active
    for name, cap in (("peak", min(points)), ("sum", max(points))):
        for i, (seq, rows) in enumerate(points[cap]):
            setup[i][-1][name] = seq
            bills[name] += rows
    out = {"setup": setup, "peak_total_orders": envelope}
    for k, r in bills.items():
        assert len(r) == len(R)
        cols = list(zip(*r, strict=True))
        out[k] = [list(map(sum, cols)), list(map(max, cols))]
    return out
