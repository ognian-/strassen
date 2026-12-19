"""Evaluate arriving inclusion-exclusion queries with a downward-closed cache."""

import json
from random import Random
from time import perf_counter
from ..seventeen.rdic import ARCHIVE, u, basis


def stream(obs, depth, width, queries):
    zero = u.reduce_flags([], depth=depth)
    states = {0: (zero, [], 0)}
    answers = {}

    def request(m):
        if m not in states:
            i = m.bit_length() - 1
            prev, sep, _ = request(m ^ (1 << i))
            joint = u.reduce_flags(obs[i], prev, depth)
            jt = u.flags(joint)[-1]
            s = jt if not m & (m - 1) else basis(sep + request(1 << i)[1])
            gap = (1 << (width - len(s))) - (1 << (width - len(jt)))
            states[m] = joint, s, (-1) ** m.bit_count() * gap
        return states[m]

    for m in queries:
        if m not in answers:
            v = m
            total = 0
            while v:
                total += request(v)[2]
                v = (v - 1) & m
            answers[m] = total
        yield answers[m], len(states) - 1


def run(times, inputs):
    panel = json.loads((ARCHIVE / "union.json").read_text())
    loops = {c["centre"]: c["loops"] for c in u.charts()}
    rng = Random(1708)
    ticks = [1, 2, 4, 8, 16, 32, 64, 128, 256]
    result = []
    timing = []
    for p in panel["panels"]:
        rows = loops[p["centre"]]
        queries = rng.sample(range(256), 256)
        start = perf_counter()
        obs = [u.observe(rows, b) for b in (*u.BASES, *p["extra"])]
        timeseries = [perf_counter() - start]
        curve = []
        checks = []
        for i, (m, (value, n)) in enumerate(
            zip(queries, stream(obs, p["level"], len(rows), queries), strict=True), 1
        ):
            checks.append(value)
            if i in ticks:
                curve.append(n)
                timeseries.append(perf_counter() - start)
        expected = [
            0 if m & p["neutral"] else sum(x for h, x in p["terms"] if h & m == h) for m in queries
        ]
        if expected != checks:
            raise ArithmeticError("XV")
        timing.append(timeseries)
        result.append(curve)
    times["sum"] = [sum(c) for c in zip(*timing)]
    return dict(
        queries=ticks,
        curves=result,
        requested=[sum(c) for c in zip(*result)],
        evaluations=256 * len(result),
    )
