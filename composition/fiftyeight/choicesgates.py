"""Greedy priority deadlines with physical stock, and changes of read component."""

from collections import Counter
from heapq import heappop, heappush
from itertools import combinations, permutations

from ..fiftyseven.choicesbase import normalized, past
from ..fiftyseven.groups import calendar
from ..fiftysix import paidbase as b
from ..fiftysix import thirdloan as t


def synchronous(A):
    def play(state):
        avail = []
        for (u, p), (v, q) in combinations(state, 2):
            if sum(x != y for x, y in zip(p, q, strict=True)) == 1:
                r = tuple(x if x == y else x ^ y for x, y in zip(p, q, strict=True))
                avail.append((u | v, r))
        if not avail:
            yield ((state, (), ()),)
            return
        for n in range(1, len(avail) + 1):
            for batch in combinations(avail, n):
                taken = 0
                for m, r in batch:
                    if taken & m:
                        break
                    taken |= m
                else:
                    new = tuple(
                        sorted([p for p in state if not p[0] & taken] + list(batch))
                    )
                    for suffix in play(new):
                        yield (
                            (
                                state,
                                tuple(a for a, r in avail),
                                tuple(a for a, r in batch),
                            ),
                        ) + suffix

    return list(play(tuple((1 << j, tuple(w)) for j, w in enumerate(A))))


def rules(actions, feasible):
    """Test necessity of an individual priority order comparison on the full domain."""

    def decision(order):
        d = 0
        for x in order:
            if any(row & (d | x) == (d | x) for row in feasible):
                d |= x
        return d

    decisions = {
        p: decision(p) for p in permutations(1 << j for j in range(len(actions)))
    }
    needed = {}
    for p, r in decisions.items():
        for j in range(len(actions) - 1):
            a, c = p[j : j + 2]
            if a < c and decisions[p[:j] + (c, a) + p[j + 2 :]] != r:
                needed.setdefault((a, c), p)
    code = {}
    for p, r in decisions.items():
        word = tuple(p.index(a) < p.index(c) for a, c in needed)
        assert code.setdefault(word, r) == r
    return [
        len(code),
        sorted(Counter(decisions.values()).items()),
        [[a, c, p] for (a, c), p in needed.items()],
    ]


def mergers(A):
    runs = synchronous(A)
    acts = sorted({x for t in runs for s, off, w in t for x in w})
    supports = set(acts) | {1 << j for j in range(len(A))}
    closure = set(supports)
    while True:
        extra = {x | y for x, y in combinations(closure, 2) if x & y} - closure
        if not extra:
            break
        closure |= extra
    false = sorted(closure - supports)
    assert false
    policies = []
    for live in (False, True):
        for limit in (1, 2):
            for cap in (len(A) + 1, len(A) + 2):
                req = []
                costs = []
                for T in runs:
                    # Scratch before freeing parents, with the same cap on every round.
                    u = 0
                    for j, (s, off, w) in enumerate(T):
                        if j == limit or len(s) + len(w) > cap or not w:
                            break
                        u |= sum(1 << acts.index(x) for x in w)
                    if live:
                        u = sum(1 << acts.index(x) for x, _ in s if x in acts)
                    req.append(u)
                    costs.append(len(s))
                policies.append(
                    [live, limit, cap, min(costs), sorted(set(req)), rules(acts, req)]
                )
    return {"actions": acts, "false": false, "schedules": runs, "panels": policies}


def neighbors(w):
    for i in range(len(w) - 1):
        yield w[:i] + w[i + 1] + w[i] + w[i + 2 :]


def bridge(values):
    groups = t.classes([v for v in values if not values[v]])
    results = []
    for A, B in combinations(groups, 2):
        for bypass in (False, True):
            # For fixed allowed consecutive failures and peak, minimize total
            # failed visits and swaps, with a precise failure memory.
            outcomes = []
            for peak in sorted(set(values.values()) - {0}):
                for width in range(1, len(values) + 1):
                    work = [(0, 0, 0, [w]) for w in sorted(A)]
                    seen = set()
                    found = None
                    while work:
                        n, d, h, path = heappop(work)
                        w = path[-1]
                        if (w, h) in seen:
                            continue
                        seen.add((w, h))
                        if w in B:
                            found = [peak, width, n, d, path]
                            break
                        for z in neighbors(w):
                            if z not in values or values[z] > peak:
                                continue
                            if (
                                not bypass
                                and not values[z]
                                and z not in A
                                and z not in B
                            ):
                                continue
                            g = 1 + h if values[z] else 0
                            if g <= width:
                                heappush(work, (n + int(g > 0), d + 1, g, path + [z]))
                    if found:
                        outcomes.append(found)
                        break
                    # If the two target sets are disconnected even ignoring widths,
                    # increasing the duration cannot help.
                    todo = sorted(A)
                    possible = set(todo)
                    for w in todo:
                        for z in neighbors(w):
                            if z not in values or values[z] > peak or z in possible:
                                continue
                            if (
                                not bypass
                                and not values[z]
                                and z not in A
                                and z not in B
                            ):
                                continue
                            possible.add(z)
                            todo.append(z)
                    if not possible & set(B):
                        break
            results.append([min(A), min(B), bypass, outcomes])
    return {"sizes": sorted(map(len, groups)), "paths": results}


def read():
    compiler = []
    for p in past(57, "groups")["schedules"][:2]:
        charges = p["marks"]
        for reserve in sorted(set(charges)):
            orders = calendar(charges, reserve)
            if not orders:
                continue
            marks = {w: int(int(w[0]) // 2 != int(w[1]) // 2) * 2 for w in orders}
            if len(t.classes([w for w in marks if not marks[w]])) == 3:
                compiler.append([reserve, len(marks), bridge(marks)])
    stock = []
    for key, k, j, h, d, g, params in t.cases():
        if key != 539:
            continue
        _, legal, _ = t.walks(k, h, d, g, params, True)
        for date in (2, 4):
            prices = {
                w: sum(p[date][-1].count(q) for q in (2873145, 2868793))
                for w, p in legal.items()
            }
            assert len(prices) == 176
            stock.append([date, bridge(prices)])
    return {"compiler": compiler, "stock": stock}


def reversals(params, w, indices):
    """Which adjacent reversals can improve the installed base on this exact set?"""
    live, _, T = params
    path = b.retime(params, [w[i] for i in indices])
    assert not t.s.ledger(path)
    states = [b.advance(T, 0, frozenset(live), ())]
    for q in path:
        states.append(b.take(T, states[-1], q))
    n = len(path)
    axis = [1 << t.s.axis(*t.s.label(*q[1:])) for q in path]
    forward = [[] for _ in states]
    for j in range(n):
        forward[j].append((j + 1, 1))
        if j == 0:
            continue
        mask = 0
        for k in range(j + 1, n + 1):
            mask |= axis[k - 1]
            if states[j][0] != states[k][0] or mask == 7:
                break
            if states[j] == states[k]:
                forward[j].append((k, 0))
    left = [0] + [n] * n
    right = [n] * n + [0]
    for i in range(n):
        for j, c in forward[i]:
            left[j] = min(left[j], left[i] + c)
    for i in reversed(range(n)):
        right[i] = min(c + right[j] for j, c in forward[i])
    assert left[n] == right[0]
    count = 0
    legal = 0
    improves = []
    for i in range(1, n - 1):
        m = b.take(T, states[i], path[i + 1])
        if m is None or b.take(T, m, path[i]) is None:
            continue
        legal += 1
        if b.take(T, m, path[i]) != states[i + 2]:
            continue
        count += 1
        a = left[i] + 1
        mask = axis[i + 1]
        for j in range(i, 0, -1):
            if states[j][0] != m[0] or mask == 7:
                break
            if states[j] == m:
                a = min(a, left[j])
            mask |= axis[j - 1]
        z = right[i + 2] + 1
        mask = axis[i]
        for j in range(i + 2, n + 1):
            if states[j][0] != m[0] or mask == 7:
                break
            if states[j] == m:
                z = min(z, right[j])
            if j < n:
                mask |= axis[j]
        if a + z < left[n]:
            order = indices[:]
            order[i], order[i + 1] = indices[i + 1], indices[i]
            moved = b.retime(params, [w[u] for u in order])
            real = b.planar(params, moved)
            assert not t.s.ledger(moved) and 2 * real["base"] == a + z
            improves.append([i, indices[i : i + 2], (a + z) // 2])
    return [n // 2, left[n] // 2, legal, count, improves]


def run(times=None, inputs=None):
    panels = [mergers(r[-1]) for _, r in past(49, "obstructions")]
    params, w, _, _ = b.instance()
    cases = past(57, "scans")["witnesses"]
    swaps = [[width, *reversals(params, w, z)] for width, z, base in cases]
    control = reversals(params, w, sorted(cases[1][1]))
    return normalized(
        {"priority": panels, "adjacent": swaps, "ordered": control, **read()}
    )
