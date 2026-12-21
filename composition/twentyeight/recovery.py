"""Adaptive physical readers with one false answer retained at a single site."""

import json
from collections import Counter
from functools import cache
from itertools import combinations_with_replacement
from time import perf_counter

from ..twentyseven import recovery as old
from .common import get

r = old.r

BITS = (3, 12, 21)


def responses(c, s, k):
    assert not c & s
    return tuple((c & p, (s & p) | (c & ~p)) for p in (63 ^ k, k))


@cache
def bill(m, late):
    return r.maximum(r.branch(m) if late else [m])


def solve_test(terminal):
    @cache
    def best(c, s, k):
        if not (c | s):
            return 0, ()
        costs = [(terminal(c | s), 0)]
        if k:
            for bit in BITS:
                child = responses(c, s, bit)
                costs.append((max(best(a, b, k - 1)[0] for a, b in child), bit))
        low = min(w for w, _ in costs)
        return low, tuple(i for w, i in costs if w == low)

    # Encode every optimal first question and the resulting successor
    # indices. Impossible transcripts need no instruction.
    rows = []

    @cache
    def address(c, s, k):
        if not (c | s):
            return -1
        score, choices = best(c, s, k)
        edges = [
            [b, *(address(u, v, k - 1) for u, v in responses(c, s, b))] if b else [0]
            for b in choices
        ]
        i = len(rows)
        rows.append([c, s, k, score, edges])
        return i

    def fixed(mask, k):
        trials = []
        for questions in combinations_with_replacement(BITS, k):
            # Literal radius-one balls, independently of the adaptive recurrence.
            fibres = {}
            for i in range(6):
                if mask >> i & 1:
                    word = sum((b >> i & 1) << j for j, b in enumerate(questions))
                    for corrupted in [word, *[word ^ (1 << j) for j in range(k)]]:
                        fibres[corrupted] = fibres.get(corrupted, 0) | (1 << i)
            trials.append((max(terminal(v) for v in fibres.values()), questions))
        low = min(v for v, q in trials)
        return [low, [q for v, q in trials if v == low]]

    return rows, best, address, fixed


def run(times, inputs):
    started = perf_counter()
    prev = old.run({}, inputs)
    assert json.loads(json.dumps(prev)) == get("recovery")
    assert [a for a, _ in prev["charts"] if a] == list(BITS)
    assert all(
        w["XY"] == w["XZ"] == bill(w["mask"], False)[0]
        and w["YZ"] == bill(w["mask"], True)[0]
        for w in prev["cases"]
    )
    # The worst zero-allowance union determines the entire vector of prices.
    vector = {bill(m, False)[0][0]: bill(m, False) for m in range(1, 64)}
    assert sorted(vector) == [30, 36, 60, 66, 72]
    assert all(
        bill(m, t) == vector[bill(m, t)[0][0]]
        for t in (False, True)
        for m in range(1, 64)
    )
    assert all(
        all(a <= b for u, v in zip(vector[i], vector[j]) for a, b in zip(u, v))
        for i in vector
        for j in vector
        if i < j
    )
    times["maps"] = perf_counter() - started
    started = perf_counter()
    panels = []
    for late in [False, True]:
        rows, best, address, fixed = solve_test(lambda m: bill(m, late)[0][0])
        cases = []
        hist = Counter()
        for mask in range(1, 64):
            informed = r.maximum([1 << j for j in range(6) if mask >> j & 1])
            target = informed[0][0]
            options = []
            for k in range(6):
                cost = best(mask, 0, k)[0]
                idx = address(mask, 0, k)
                direct = fixed(mask, k)
                assert target <= cost <= direct[0] <= bill(mask, late)[0][0]
                options.append([cost, idx, direct])
            assert options[-1][0] == options[-1][-1][0] == target
            minimum = [
                next(k for k, (a, j, f) in enumerate(options) if (a, f[0])[i] == target)
                for i in range(2)
            ]
            hist[tuple(minimum)] += 1
            cases.append(
                dict(
                    mask=mask,
                    target=target,
                    private_elsewhere=bill(mask, late)[0][0],
                    opt=minimum,
                    fees=options,
                )
            )
        panels.append(
            dict(late=late, rows=rows, cases=cases, histogram=sorted(hist.items()))
        )
    times["adaptive"] = perf_counter() - started
    started = perf_counter()
    universal = []
    for late in [False, True]:
        # A single preinstalled protocol must work for every family.
        edges = [
            (1 << i) | (1 << j)
            for i, j in prev["faults"]["edges"]
            if not late or bool(r.YES >> i & 1) == bool(r.YES >> j & 1)
        ]
        rows, best, address, fixed = solve_test(
            lambda m: int(any(m & e == e for e in edges))
        )
        depth = next(k for k in range(6) if not best(63, 0, k)[0])
        fixed_depth = next(k for k in range(6) if not fixed(63, k)[0])
        index = address(63, 0, depth)
        universal.append(
            dict(
                late=late,
                edges=edges,
                depth=depth,
                fixed=fixed_depth,
                root=index,
                rows=rows,
            )
        )
    # For an arbitrary number e of wrong replies, threshold losses
    # reduce to a common cut (2e+1 readings) or a triangle (3e+2).
    thresholds = []
    for panel, entry in zip(panels, universal, strict=True):
        late = panel["late"]

        def cost(m):
            return bill(m, late)[0][0]

        edges = entry["edges"]
        assert all(sum((bit & e).bit_count() == 1 for bit in BITS) >= 2 for e in edges)
        for case in panel["cases"]:
            mask = case["mask"]
            assert cost(mask) == max(
                [case["target"]] + [cost(e) for e in edges if e & mask == e]
            )
            tests = []
            for budget in vector:
                if budget < case["target"]:
                    continue
                bad = [e for e in edges if e & mask == e and cost(e) > budget]
                cuts = [p for p in BITS if all((e & p).bit_count() == 1 for e in bad)]
                triangle = all(e in bad for e in [10, 18, 24])
                assert triangle == (not cuts)
                depth = [3, 2] if triangle else [2, 1] if bad else [0, 0]
                tests.append([budget, bad, cuts, depth])
            for k, (price, _, _) in enumerate(case["fees"]):
                assert min(y for y, _, _, (u, v) in tests if u + v <= k) == price
            thresholds.append([late, mask, tests])
    times["installed"] = perf_counter() - started
    return dict(
        bits=BITS,
        thresholds=thresholds,
        vector=vector,
        legacy=[prev["masks"], prev["special"]],
        panels=panels,
        universal=universal,
    )
