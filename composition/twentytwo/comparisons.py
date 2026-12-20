"""Edits, prefetching and intermediate batch shapes at the frozen K cutoff."""

from random import Random
from string import ascii_lowercase
from time import perf_counter

from ..seventeen import schedules as j
from ..twentyone.comparisons import Planner, acquire, choose, full


def population(seed, n):
    rng = Random(seed)
    small = [j.population(rng, "mixed", rng.choice([4, 32, 128])) for _ in range(48)]
    return small[: 48 - n] + j.perturb(rng)[:n], j.perturb(rng)[:4]


def batch(qs):
    g, roots, _ = j.p.graph()
    flags, work, prices = j.t.compile_batch(g, roots, qs)
    cal, _ = j.e.charge(g, [dict(zip(ascii_lowercase, q)) for q in qs], j.calibration())
    return flags, work, prices, cal, g.support[roots[10]]


def intervene(data, mode, step):
    flags, work, *_ = data
    work = work.copy()
    subset = range(48) if not step else range(4, 52)
    f = [(mask >> (4 if step else 0)) & ((1 << 48) - 1) for mask in flags]
    if step == 2:
        work[4] |= data[-1]
    z = [data[mode][i] for i in subset]
    return f, work, z


def rows(t):
    flags, work, z = t
    return list(j.grouped(work).items()), list(zip(j.failures(flags, len(z)), z))


def direct(t, order):
    flags, work, z = t
    paid = dead = price = 0
    for i in order:
        fresh = list(j.indices(work[i] & ~paid))
        price += sum(sum(r[k] for k in fresh) for h, r in enumerate(z) if not dead >> h & 1)
        paid |= work[i]
        dead |= flags[i]
    return price


def run(times, inputs):
    return evaluate(times, population, range(22022, 22025), [0, 4, 8, 12, 16, 24, 32, 48])


def evaluate(times, make, seeds, values):
    out = []
    for seed in seeds:
        for n in values:
            rec = times[f"{seed}/{n}"] = {}

            def measured(name, fn):
                t = perf_counter()
                x = fn()
                rec[name] = perf_counter() - t
                return x

            q, more = make(seed + n * 10, n)
            data = measured("compile", lambda: batch(q + more))
            for mode in [2, 3]:
                cache = Planner(14)
                prev = None
                for step in range(3):

                    def measure(name, fn):
                        return measured(f"{mode}/{step}/{name}", fn)

                    current = intervene(data, mode, step)
                    groups, r = measure("group", lambda: rows(current))
                    fresh = measure("build", lambda: acquire(groups, r))
                    if prev:
                        old, oldg, oldr = prev

                        def edit():
                            if step == 1:
                                for f, z in oldr[:4]:
                                    old.update(oldg, f, z, -1)
                                for f, z in r[-4:]:
                                    old.update(groups, f, z, 1)
                            else:
                                # Charge only the nodes whose consumer set changed.
                                affected = data[-1] & ~data[1][4]
                                for gs, sign in [(oldg, -1), (groups, 1)]:
                                    part = [
                                        (u, [k for k in ks if affected >> k & 1]) for u, ks in gs
                                    ]
                                    part = [(u, ks) for u, ks in part if ks]
                                    for f, z in r:
                                        old.update(part, f, z, sign)
                            assert old.values == fresh.values and old.base == fresh.base

                        measure("invalidation", edit)
                    prev = fresh, groups, r
                    selected, look = measure("selector", lambda: choose(fresh.values))
                    a = measure("full", lambda: full(fresh))
                    b, counts = measure("fold", lambda: Planner(14).solve(fresh.base, fresh.values))
                    c, warm = measure("warm", lambda: cache.solve(fresh.base, fresh.values))
                    greedy = measure("greedy", lambda: j.t.optimize(current, "weighted", True))
                    assert a == b == c and look == min(counts[0], 257)
                    for answer in [a, greedy]:
                        assert direct(current, answer["order"]) == answer["cost"] >= a["cost"]
                    out.append(
                        dict(
                            seed=seed,
                            n=n,
                            mode=mode,
                            step=step,
                            choice=selected,
                            entries=len(fresh.values),
                            cold=counts,
                            warm=warm,
                            **a,
                            greedy=greedy["cost"],
                            greedy_order=greedy["order"],
                        )
                    )
    return out
