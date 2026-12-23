"""Common fanout statistics and bounded feasibility probes on edited programs."""

from functools import cache

from ..fortyfour.compiler import c
from .common import get


def audit(plan, cap, answer, rule=None):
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
    trained = {}
    for depth in (0, 4, 5, 6, "adaptive"):
        if depth == "adaptive" and rule is None:
            rule = trained.copy()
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

        def admit(y):
            nonlocal work
            if depth != "adaptive":
                return probe(y, depth)
            work += 1
            return probe(y, rule.get(profile(y), 6))

        m = full
        route = []
        regret = 0
        while m:
            opts = []
            for i, y in edges(m):
                work += 1
                if admit(y):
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
        dead = []
        for state in queue:
            choices = []
            for i, y in edges(state):
                work += 1
                if value(y) < 999 and y not in seen:
                    seen.add(y)
                    queue.append(y)
                if admit(y):
                    p = profile(y)
                    choices.append(((sum(p), -p[0] if depth else 0, i), y))
            if not choices:
                continue
            _, child = min(choices)
            if value(child) >= 999:
                errors += 1
                if depth == 6:
                    dead.append(child)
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
        if depth == 6 and rule is None:
            saved = work
            for y in dead:
                threshold = next(d for d in range(7, 50) if not probe(y, d))
                trained[profile(y)] = max(threshold, trained.get(profile(y), 0))
            out[-1].append(dict(training=work - saved, rule=sorted(trained.items())))
    return out


def run(times, inputs):
    from ..fortyfour.compiler import alternatives

    z = get("third", inputs)
    out = {}
    rules = [None, None]
    for j in (19, 7, 231):
        t = next(iter(c.schedules()))[2]
        for edit in z["cases"][j][1:]:
            t = next(p for e, p in alternatives(t) if e == edit)
        out[j] = [
            audit(t, cap, z["records"][str(j)][-1][-1][cap - 13], rules[cap - 14])
            for cap in (14, 15)
        ]
        if j == 19:
            rules = [dict(q[3][-1]["rule"]) for q in out[j]]
    return sorted(out.items())
