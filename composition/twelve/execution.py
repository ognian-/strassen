"""Pay for validation before reusing a reordering. Evaluate on a separate final batch."""

import json
from math import ceil
from random import Random
from statistics import median
from string import ascii_lowercase
from time import perf_counter

from ..campaign11 import ARCHIVE
from ..eleven.execution import x, population, yields


def primes(times, inputs):
    return yields(times, inputs, archive=ARCHIVE, frozen_start=432, starts=(464, 496))


def split(seed, group, width):
    rng = Random(seed)
    train, validation, test = (group,) * 3
    if group == "switch":
        train, validation, test = "late", "box", "box"
    if group == "drift":
        train, validation, test = "late", "late", "box"
    return [
        [population(rng, k, width) for _ in range(m)]
        for k, m in zip((train, validation, test), (16, 16, 64))
    ]


def accept(frozen, new):
    return new * 10 <= frozen * 9


def run(times, inputs):
    table = json.loads((x.ARCHIVE / "calibration.json").read_text())
    g, roots, _ = x.graph()
    out = []
    seen = set()
    for group in ("box", "shift", "late", "mixed", "switch", "drift"):
        for j in range(6):
            seed = 1201 + len(out)
            width = (256, 1024)[j % 2]
            tr, v, t = split(seed, group, width)
            if set(tr + v + t) & seen or len(set(tr + v + t)) != 96:
                raise ArithmeticError("overlap")
            seen.update(tr + v + t)
            validation = [dict(zip(ascii_lowercase, row)) for row in v]
            test = [dict(zip(ascii_lowercase, row)) for row in t]

            def replay(envs, order):
                result = [x.replay(g, roots, e, order) for e in envs]
                return [val for val, _ in result], sum(n for _, n in result)

            train = []
            for _ in range(3):
                start = perf_counter()
                order = x.train(g, roots, tr, table)
                train.append(perf_counter() - start)
            valid = [not any(x.constraints(w)) for w in v]
            actual = [not any(x.constraints(w)) for w in t]
            validation_times = []
            for _ in range(5):
                start = perf_counter()
                a, old = replay(validation, x.FROZEN)
                b, new = replay(validation, order)
                selected = accept(old, new)
                validation_times.append(perf_counter() - start)
                if valid != a or a != b:
                    raise ArithmeticError("validation")
            orders = [x.FROZEN, order]
            raw = {o: [] for o in orders}
            work = {}
            rng = Random(seed)
            for i in range(16):
                schedule = list(raw)
                rng.shuffle(schedule)
                for o in schedule:
                    start = perf_counter()
                    truth, n = replay(test, o)
                    dt = perf_counter() - start
                    if i:
                        raw[o].append(dt)
                    if actual != truth or work.setdefault(o, n) != n:
                        raise ArithmeticError("held-out")
            training = median(train)
            gate = median(validation_times)
            fresh = median(raw[order])
            frozen = median(raw[x.FROZEN])
            gain = frozen - fresh
            times[seed] = dict(
                train=training,
                decision=gate,
                frozen=frozen,
                fresh=fresh,
                always=ceil(training / gain) if gain > 0 else None,
                selected=ceil((training + gate) / gain) if selected and gain > 0 else None,
            )
            out.append(
                dict(
                    group=group,
                    seed=seed,
                    width=width,
                    order=order,
                    validation=[old, new],
                    accepted=selected,
                    nodes=[work[x.FROZEN], work[order], work[order if selected else x.FROZEN]],
                    positives=sum(actual),
                )
            )
    return out
