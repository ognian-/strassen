"""Measure acquisition, changes of clients and edits of the answer table separately."""

import json
from collections import Counter, defaultdict
from functools import cache
from random import Random
from time import perf_counter

from ..fold_pilot import profile
from ..nineteen.union import ARCHIVE, basis, indices, u


def tables(values):
    keys = profile(values)
    ids = {v: i for i, v in enumerate(sorted(set(keys)))}
    reps = {k: m for m, k in enumerate(keys)}
    active = keys[0]
    transitions = [[ids[keys[reps[k] | (1 << j)]] for j in range(8)] for k in ids]
    output = [values[reps[k]] for k in ids]
    for m in range(256):
        if values[m] != output[ids[keys[m]]] or values[m] != values[m & active]:
            raise ArithmeticError("state")
        for j in range(8):
            b = 1 << j
            if (
                transitions[ids[keys[m]]][j] != ids[keys[m | b]]
                or values[m & ~b] != values[m & active & ~b]
            ):
                raise ArithmeticError("action")
    return keys, active, transitions, output


def run(times, inputs):
    panel = json.loads((ARCHIVE / "union.json").read_text())["panels"]
    charts = {r["centre"]: r["loops"] for r in u.charts()}
    jobs = defaultdict(list)
    rng = Random(1708)
    for i, r in enumerate(panel):
        jobs[r["centre"]].append((i, r, rng.sample(range(256), 256)))
    log = Counter()
    clocks = Counter()
    examples = {}
    for centre, clients in jobs.items():
        loops = charts[centre]

        @cache
        def obs(k):
            return u.observe(loops, k)

        @cache
        def state(axes):
            if not axes:
                return u.reduce_flags([]), [[], [], []], [0, 0, 0]
            prev, sep, _ = state(axes[:-1])
            k = axes[-1]
            lift = u.reduce_flags(obs(k), prev)
            fs = u.flags(lift)
            separate = fs if len(axes) == 1 else [basis(a + b) for a, b in zip(sep, state((k,))[1])]
            vals = [
                (-1) ** len(axes) * ((1 << (len(loops) - len(a))) - (1 << (len(loops) - len(b))))
                for a, b in zip(separate, fs)
            ]
            return lift, separate, vals

        def acquire(axes, level):
            data = [state(tuple(axes[i] for i in indices(m)))[2][level - 1] for m in range(256)]
            for j in range(8):
                for m in range(256):
                    if m >> j & 1:
                        data[m] += data[m ^ (1 << j)]
            return data

        table = {}
        consumers = defaultdict(list)
        fresh = max(k for _, r, _ in clients for k in r["extra"]) + 1
        start = perf_counter()
        for i, r, order in clients:
            axes = (*u.BASES, *r["extra"])
            v = acquire(axes, r["level"])
            if v != [
                0 if m & r["neutral"] else sum(x for h, x in r["terms"] if h & m == h)
                for m in range(256)
            ]:
                raise ArithmeticError("acquire")
            table[i] = v
        clocks["acquire"] += perf_counter() - start
        log["keys"] += state.cache_info().currsize - 1
        start = perf_counter()
        for i, r, order in clients:
            axes = (*u.BASES, *r["extra"])
            arrival = [0] * 256
            for t, m in enumerate(order, 1):
                h = m
                while h:
                    if not arrival[h]:
                        arrival[h] = t
                    h = (h - 1) & m
            for h in range(1, 256):
                consumers[tuple(axes[j] for j in indices(h))].append((arrival[h], i))
        for key, uses in consumers.items():
            uses.sort()
            for h in range(len(uses)):
                if h == 0:
                    continue
                if uses[h] != min(v for v in uses if v not in uses[:h]):
                    raise ArithmeticError("reassign")
                log["reassign"] += 1
                if h == 1:
                    log["shared"] += 1
            if len(uses) > 1 and any(state(key)[2]):
                examples.setdefault("owners", [centre, key, uses[:3]])
        clocks["owners"] += perf_counter() - start
        for i, r, order in clients:
            start = perf_counter()
            values = table[i]
            keys, active, step, out = tables(values)
            log["insert"] += len(step)
            log["clear"] += 1 << active.bit_count()
            clocks["build_validate"] += perf_counter() - start
            start = perf_counter()
            answer = {m: values[m] for m in range(256) if not m & ~active}
            current = 0
            for m in order:
                for j in indices(current ^ m):
                    current ^= (1 << j) & active
                if answer[current] != values[m]:
                    raise ArithmeticError("edits")
                log["queries"] += 1
            clocks["edit_queries"] += perf_counter() - start
            axes = (*u.BASES, *r["extra"])
            for mode, new, level in [
                ("level", axes, 5 - r["level"]),
                ("axis", (*axes[:-1], fresh), r["level"]),
            ]:
                start = perf_counter()
                before = state.cache_info().currsize
                changed = acquire(new, level)
                log[mode + "_new"] += state.cache_info().currsize - before
                clocks[mode] += perf_counter() - start
                if changed != values:
                    log[mode + "_changed"] += 1
                for name, k in [("insert", keys), ("clear", [m & active for m in range(256)])]:
                    seen = {}
                    for m, x in enumerate(k):
                        a = seen.setdefault(x, m)
                        if changed[m] != changed[a]:
                            tag = mode + "_" + name
                            log[tag] += 1
                            examples.setdefault(
                                tag,
                                [
                                    i,
                                    axes,
                                    r["level"],
                                    new,
                                    level,
                                    a,
                                    m,
                                    values[a],
                                    changed[a],
                                    changed[m],
                                ],
                            )
                            break
        obs.cache_clear()
        state.cache_clear()
    times.update(clocks)
    return dict(counts=log, examples=examples)
