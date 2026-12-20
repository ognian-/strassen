"""Cross the planner threshold by changing the overlap of two-failure rows."""

from hashlib import sha256
from random import Random
from string import ascii_lowercase
from time import perf_counter

from ..twentytwo.comparisons import (
    Planner,
    acquire,
    batch,
    choose,
    direct,
    full,
    intervene,
    j,
    rows,
)


def group(seed, n):
    rng = Random(seed)
    q = j.p.point(0, 0, 11)
    qs = []
    for i in range(52):
        v = list(q)
        k = ascii_lowercase.index("wgfv"[i % n])
        v[k] += rng.randint(2, 2**48)
        assert sum(map(bool, j.p.constraints(v))) == 2
        qs.append(tuple(v))
    return qs


def run(times, inputs):
    result = []
    matched = {}
    for seed in range(23023, 23029):
        for n in (1, 2, 3, 4):
            start = perf_counter()
            data = batch(group(seed, n))
            times[f"{seed}/{n}"] = perf_counter() - start
            for mode in (2, 3):
                cache = Planner(14)
                prev = None
                for step in (0, 1):
                    dt = times[f"{seed}/{n}/{mode}/{step}"] = {}

                    def measure(name, fn):
                        t = perf_counter()
                        x = fn()
                        dt[name] = perf_counter() - t
                        return x

                    t = intervene(data, mode, step)
                    gs, rs = rows(t)
                    state = measure("build", lambda: acquire(gs, rs))
                    if prev:

                        def edit():
                            old, ov = prev
                            for f, z in ov[:4]:
                                old.update(gs, f, z, -1)
                            for f, z in rs[-4:]:
                                old.update(gs, f, z, 1)
                            assert old.base == state.base and old.values == state.values

                        measure("update", edit)
                    prev = state, rs
                    selected, visits = measure("choose", lambda: choose(state.values))
                    shape = tuple(
                        sorted({k // 16 for k, v in state.values.items() if v})
                    )
                    assert shape == matched.setdefault(n, shape)

                    def cold():
                        return Planner(14).solve(state.base, state.values)

                    if seed % 2 == step:
                        x = measure("dense", lambda: full(state))
                        y, counts = measure("cold", cold)
                    else:
                        y, counts = measure("cold", cold)
                        x = measure("dense", lambda: full(state))
                    z, warm = measure(
                        "warm", lambda: cache.solve(state.base, state.values)
                    )
                    assert x == y == z and visits == min(counts[0], 257)
                    assert x["cost"] == direct(t, x["order"])
                    result.append(
                        dict(
                            seed=seed,
                            n=n,
                            mode=mode,
                            step=step,
                            rule=selected,
                            cold=counts,
                            warm=warm,
                            **x,
                            entries=len(state.values),
                            supports=len(shape),
                            digest=sha256(str(shape).encode()).hexdigest(),
                        )
                    )
    return dict(records=result, supports=matched)
