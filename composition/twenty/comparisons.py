"""Optimizing repeated first-use prices on the unhit supports."""

import tracemalloc
from math import factorial
from random import Random
from time import perf_counter

from ..fold_pilot import Support, indices, jobs, letters, shuffle_first
from ..nineteen.comparisons import restore


class Planner:
    def __init__(self, m):
        self.m = m
        self.memo = {}
        self.old = {}

    def solve(self, base, entries):
        m = self.m
        supports = sorted({k // 16 for k, x in entries.items() if x})
        changed = {
            k // 16 for k in set(entries) | set(self.old) if self.old.get(k, 0) != entries.get(k, 0)
        }
        self.old = dict(entries)
        # Each memoized price uses only the induced problem on its active
        # labels. Recompute the root and every new child mask before lookup.
        self.memo = {s: v for s, v in self.memo.items() if not any(t & s == t for t in changed)}
        hit = [sum(1 << j for j, t in enumerate(supports) if t >> i & 1) for i in range(m)]
        count = [0, 0, 0]

        def active(live):
            return sum(1 << i for i, b in enumerate(hit) if b & live)

        def price(mask, live):
            if mask in self.memo:
                count[2] += 1
                return self.memo[mask]
            count[0] += 1
            if not mask:
                self.memo[0] = (0, (), 1)
                return self.memo[0]
            best = None
            for i in indices(mask):
                count[1] += 1
                child = live & ~hit[i]
                sub = active(child)
                c, order, n = price(sub, child)
                c += sum(entries.get(16 * supports[j] + i, 0) for j in indices(live & hit[i]))
                if best and c > best[0]:
                    continue
                seq = (i, *shuffle_first(order, mask ^ sub ^ (1 << i)))
                ways = n * (factorial(mask.bit_count() - 1) // factorial(sub.bit_count()))
                if not best or c < best[0]:
                    best = (c, seq, ways)
                else:
                    best = (c, min(best[1], seq), best[2] + ways)
            self.memo[mask] = best
            return best

        live = (1 << len(supports)) - 1
        root = active(live)
        c, order, n = price(root, live)
        return dict(
            cost=c + base,
            order=list(shuffle_first(order, ((1 << m) - 1) ^ root)),
            ties=n * (factorial(m) // factorial(root.bit_count())),
        ), count


def batches(seed, stress):
    g, roots, _ = jobs.p.graph()
    cal = jobs.calibration()
    rng = Random(seed)
    for name in [
        "box",
        "late",
        "shift",
        "mixed",
        *[f"perturb{i}" for i in range(4)],
        *[f"stress{i}" for i in range(stress)],
    ]:
        qs = (
            jobs.perturb(rng)
            if name.startswith(("perturb", "stress"))
            else [jobs.population(rng, name, rng.choice([4, 32, 128])) for _ in range(48)]
        )
        more = jobs.perturb(rng)[:8]
        masks, work, width = jobs.t.compile_batch(g, roots, qs + more)
        costs, _ = jobs.e.charge(g, [dict(zip(letters, q)) for q in qs + more], cal)
        groups = list(jobs.grouped(work).items())
        for mode, charges in [("width", width), ("calibrated", costs)]:
            if mode == "width" and name.startswith("stress"):
                continue
            yield (
                name + "_" + mode,
                groups,
                list(zip(jobs.failures(masks, len(charges)), charges, strict=True)),
            )


def acquire(groups, rows):
    state = Support(14, False)
    for f, z in rows:
        state.update(groups, f, z, 1)
    return state


def full(state):
    return restore(14, False, state.send())


def sample(times, name, fn, trace):
    start = perf_counter()
    r = fn()
    times[name] = [perf_counter() - start]
    if trace:
        tracemalloc.start()
        x = fn()
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        assert x == r
        times[name].append(peak)
    return r


def run(times, inputs):
    logs = []
    for name, groups, rows in batches(20001, 10):
        rec = times[name] = {}
        trace = name in ("box_width", "mixed_calibrated", "perturb0_width", "stress9_calibrated")
        state = sample(rec, "build", lambda: acquire(groups, rows[:48]), False)
        exact = sample(rec, "full", lambda: full(state), trace)
        hit, counts = sample(
            rec, "fold", lambda: Planner(14).solve(state.base, state.values), trace
        )
        if exact != hit:
            raise ArithmeticError("optimum")
        logs.append(
            dict(name=name, **hit, entries=len(state.values), states=counts[0], edges=counts[1])
        )
    return logs
