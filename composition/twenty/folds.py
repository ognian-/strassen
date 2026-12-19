"""Replace rows through optimization and charge each actual first consumer."""

from .comparisons import Planner, acquire, batches, full, indices, perf_counter


def owners(order, groups, rows):
    rank = {k: i for i, k in enumerate(order)}
    total = 0
    uses = {}
    for h, (f, z) in enumerate(rows):
        for u, ids in groups:
            j = min(indices(u | f), key=rank.get)
            if u >> j & 1:
                uses[h, u] = j
                total += sum(z[k] for k in ids)
    return total, uses


def run(times, inputs):
    logs = []
    for name, groups, rows in batches(20100, 2):
        state = acquire(groups, rows[:48])
        plan = Planner(14)
        old, _ = plan.solve(state.base, state.values)
        c, prev = owners(old["order"], groups, rows[:48])
        assert c == old["cost"]
        current = rows[:48]
        changes = []
        elapsed = times[name] = []
        for start, end in [(0, 1), (1, 4), (4, 8)]:
            t = perf_counter()
            for h in range(start, end):
                state.update(groups, *current[h], -1)
                current[h] = rows[h + 48]
                state.update(groups, *current[h], 1)
            u = perf_counter()
            hit, counts = plan.solve(state.base, state.values)
            v = perf_counter()
            rebuilt = acquire(groups, current)
            ref, allcounts = Planner(14).solve(rebuilt.base, rebuilt.values)
            w = perf_counter()
            if (
                hit != ref
                or hit != full(rebuilt)
                or state.base != rebuilt.base
                or state.values != rebuilt.values
            ):
                raise ArithmeticError("update")
            elapsed.append([u - t, v - u, w - v, perf_counter() - w])
            c, now = owners(hit["order"], groups, current)
            if c != hit["cost"]:
                raise ArithmeticError("first consumer")
            reassigned = sum(now[k] != prev[k] for k in now.keys() & prev.keys() if k[0] >= end)
            changes.append(
                dict(
                    **hit,
                    new=counts[0],
                    rebuild=allcounts[0],
                    edges=counts[1],
                    changed=old["order"] != hit["order"],
                    owners=reassigned,
                )
            )
            old, prev = hit, now
        logs.append(dict(name=name, updates=changes))
    return logs
