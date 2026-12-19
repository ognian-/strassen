"""Paired batch streams with frozen, once-validated, and rolling decisions."""

import json
from random import Random
from time import perf_counter
from statistics import median
from string import ascii_lowercase
from ..campaign12 import ARCHIVE
from ..twelve.execution import x, accept, population, yields


def primes(times, inputs):
    return yields(times, inputs, archive=ARCHIVE, frozen_start=496, starts=(528, 560))


def run(times, inputs, *, start_seed=1301, switches=(12,)):
    table = json.loads((x.ARCHIVE / "calibration.json").read_text())
    g, roots, _ = x.graph()
    out = []
    seen = set()
    for before, after in (
        ("late", "box"),
        ("late", "late"),
        ("shift", "box"),
        ("shift", "shift"),
        ("box", "late"),
        ("mixed", "mixed"),
    ):
        for width in (256, 1024):
            seed = start_seed + len(out)
            switch = switches[len(out) % len(switches)]
            rng = Random(seed)

            def draw(group, n):
                rows = [population(rng, group, width) for _ in range(n)]
                if len(set(rows)) != n or seen.intersection(rows):
                    raise ArithmeticError("overlap")
                seen.update(rows)
                return rows

            tr = draw(before, 16)
            train = []
            for _ in range(5):
                start = perf_counter()
                order = x.train(g, roots, tr, table)
                train.append(perf_counter() - start)
            # Charge both full evaluations in train (calibration and
            # residuals), plus the masks of all fourteen tests.
            training = 16 * (2 * len(g.nodes) + len(roots))
            rows = []
            ledger = []
            for i in range(24):
                group = before if i < switch else after
                probe = draw(group, 4)
                batch = draw(group, 64)

                def replay(data):
                    envs = [dict(zip(ascii_lowercase, row)) for row in data]
                    truth = [not any(x.constraints(row)) for row in data]
                    durations = [[], []]
                    costs = [None, None]
                    for j in range(6):
                        for k in (0, 1) if j % 2 else (1, 0):
                            o = (x.FROZEN, order)[k]
                            start = perf_counter()
                            answers = [x.replay(g, roots, e, o) for e in envs]
                            dt = perf_counter() - start
                            if j:
                                durations[k].append(dt)
                            if [a for a, n in answers] != truth:
                                raise ArithmeticError("truth")
                            costs[k] = sum(n for a, n in answers)
                    return costs, list(map(median, durations))

                (a, b), (ta, tb) = replay(probe)
                (c, d), (tc, td) = replay(batch)
                live = accept(a, b)
                if i == 0:
                    initial = live
                rows.append([a, b, c, d, live])
                ledger.append([ta, tb, tc, td])

            def totals(values, setup):
                frozen = once = rolling = 0
                for i, (a, b, c, d) in enumerate(values):
                    frozen += c
                    once += (a + b if not i else 0) + (d if initial else c)
                    rolling += a + b + (d if rows[i][-1] else c)
                return [frozen, once + setup, rolling + setup]

            times[seed] = dict(
                train=median(train), batches=ledger, total=totals(ledger, median(train))
            )
            out.append(
                dict(
                    seed=seed,
                    width=width,
                    before=before,
                    after=after,
                    order=order,
                    training=training,
                    batches=rows,
                    nodes=totals([r[:4] for r in rows], training),
                )
            )
    return out
