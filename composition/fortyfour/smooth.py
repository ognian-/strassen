"""Common fanout statistics and bounded feasibility probes on edited programs."""

from functools import cache

from .common import get
from .compiler import c, pairs


def audit(plan, cap, answer):
    ops = {i: {abs(x), abs(y)} for i, (_, x, y) in enumerate(plan["ops"], 19)}
    outputs = set(map(abs, plan["outputs"]))
    users = {
        v: sum(1 << j for j, t in ops.items() if v in t) + int(v in outputs)
        for v in range(1, 67)
    }
    deps = {i: sum(1 << x for x in t) for i, t in ops.items()}
    full = sum(1 << i for i in ops)

    @cache
    def profile(m):
        h = [0] * 4
        for i, z in users.items():
            if not (m >> i) & 1:
                h[min(3, (z & (m | 1)).bit_count())] += 1
        return tuple(h[1:])

    @cache
    def edges(m):
        return [
            (i, y)
            for i, d in deps.items()
            if m >> i & 1 and not d & m
            for y in [m ^ 1 << i]
            if sum(profile(y)) <= 17
        ]

    @cache
    def value(m):
        return (
            min(
                (max(0, sum(profile(y)) - cap) + value(y) for _, y in edges(m)),
                default=999,
            )
            if m
            else 0
        )

    assert value(full) + 15 - cap == answer
    out = []
    for depth in (0, 1, 2, 3, 6, 12):
        work = 0

        @cache
        def probe(m, k):
            nonlocal work
            if not m or not k:
                return True
            for i, y in edges(m):
                work += 1
                if probe(y, k - 1):
                    return True
            return False

        m = full
        route = []
        regret = 0
        while m:
            opts = []
            for i, y in edges(m):
                work += 1
                if probe(y, depth):
                    p = profile(y)
                    opts.append(((sum(p), -p[0] if depth else 0, i), y))
            if not opts:
                break
            (_, _, i), y = min(opts)
            route.append(i)
            regret += max(0, sum(profile(y)) - cap) + value(y) - value(m)
            m = y
        if not m:
            c.replay(plan, route)
        # Score one decision at every viable reachable cut, even where
        # the walk from the start terminated. Count dead children separately.
        measured = [work]
        seen = {full}
        queue = [full]
        errors = total = 0
        for state in queue:
            choices = []
            for i, y in edges(state):
                work += 1
                if value(y) < 999 and y not in seen:
                    seen.add(y)
                    queue.append(y)
                if probe(y, depth):
                    p = profile(y)
                    choices.append(((sum(p), -p[0] if depth else 0, i), y))
            if not choices:
                continue
            _, child = min(choices)
            if value(child) >= 999:
                errors += 1
            else:
                total += max(0, sum(profile(child)) - cap) + value(child) - value(state)
        out.append(
            [
                depth,
                measured[0],
                route,
                regret if not m else None,
                len(queue) - 1,
                errors,
                total,
                work,
            ]
        )
    return out


def run(times, inputs):
    panel = get("compiler", inputs)
    select = sorted(
        {min(range(len(panel)), key=lambda i: panel[i][3][j][1][-1][2]) for j in (0, 1)}
    )
    out = []
    for i, (a, b, t) in enumerate(pairs(next(iter(c.schedules()))[2])):
        if i not in select:
            continue
        assert [a, b] == panel[i][:2]
        out.append(
            [i, [audit(t, cap, z[1][-1][2]) for cap, z in zip([14, 15], panel[i][3])]]
        )
    return out
