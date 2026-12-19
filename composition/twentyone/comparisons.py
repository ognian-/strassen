"""Choose between the two exact Jones planners before pricing a single edge."""

from ..twenty.comparisons import Planner, acquire, batches, full, sample


def choose(entries, limit=256):
    supports = sorted({k // 16 for k, x in entries.items() if x})
    hit = [sum(1 << j for j, t in enumerate(supports) if t >> i & 1) for i in range(14)]
    seen = {(1 << len(supports)) - 1}
    work = list(seen)
    while work:
        mask = work.pop()
        for h in hit:
            child = mask & ~h
            if child not in seen:
                seen.add(child)
                if len(seen) > limit:
                    return "full", len(seen)
                work.append(child)
    return "fold", len(seen)


def run(times, inputs):
    results = []
    for name, groups, rows in batches(21001, 10):
        state = acquire(groups, rows[:48])
        rec = times[name] = {}
        mode, n = sample(rec, "predict", lambda: choose(state.values), False)

        def plan(key):
            if key == "full":
                return full(state), None
            return Planner(14).solve(state.base, state.values)

        answer, counts = sample(rec, mode, lambda: plan(mode), False)
        other = "fold" if mode == "full" else "full"
        check, alt = sample(rec, other, lambda: plan(other), False)
        work = counts or alt
        if answer != check or n != min(257, work[0]):
            raise ArithmeticError("price or state count")
        results.append(
            dict(name=name, choice=mode, lookahead=n, states=work[0], edges=work[1], **answer)
        )
    return results
