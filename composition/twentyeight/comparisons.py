"""Signed batch edits, with exact induced prices restored on an undo."""

from time import perf_counter

from ..twentysix.comparisons import (
    Index,
    Planner,
    acquire,
    batch,
    choose,
    full,
    packed,
    population,
    rows,
)
from .common import get


def script_run(times, overlap):
    result = []
    initial = tuple(range(48))
    A = [(0, 48), (1, 49), (2, 50)]
    B = [(48 + i if i < overlap else 3 + i, 51 + i) for i in range(3)]

    def reverse(s):
        return [(j, i) for i, j in s[::-1]]

    script = [[], A, B, reverse(B), reverse(A), A + B, reverse(A + B), A + reverse(A)]
    for n in (1, 2, 4, 6):
        flags, work, z, w, _ = batch(list(population(28023, n, 6)))
        for law, bills in [(2, z), (3, w)]:
            active = list(initial)
            index = Index()
            memo = Planner(14)
            history = {}
            for pos, changes in enumerate(script):
                start = perf_counter()
                for x, y in changes:
                    assert x in active and y not in active
                    active[active.index(x)] = y
                gs, rs = rows(
                    (
                        [
                            sum(((x >> i) & 1) << j for j, i in enumerate(active))
                            for x in flags
                        ],
                        work,
                        [bills[j] for j in active],
                    )
                )
                state = acquire(gs, rs)
                v = state.values
                key = tuple(sorted((i, x) for i, x in v.items() if x))
                score = index.update(v)
                assert packed(index.shapes)[0] == index.live
                checks = []
                for cutoff in (256, 4097, 7681):
                    rule, c = choose(v, cutoff)
                    assert c == min(score[3], cutoff + 1)
                    checks.append([rule, c])
                b, t = Planner(14).solve(state.base, v)
                a, q = memo.solve(state.base, v)
                assert a == b and score[3:5] == t[:2] and score[5:] == q[:2]
                if key in history:
                    before, cache = history[key]
                    restored = Planner(14)
                    restored.memo = cache.copy()
                    restored.old = v.copy()
                    r, h = restored.solve(state.base, v)
                    assert r == a and h[:2] == [0, 0]
                else:
                    before = -1
                    history[key] = pos, memo.memo.copy()
                    assert a == full(state)
                result.append([n, law, pos, before, score, checks, a])
                times[f"{n}/{law}/{pos}"] = perf_counter() - start
            assert tuple(active) == initial
    return dict(script=script, rows=result)


def memo(rows, cap, field):
    # The current materialized version occupies a slot until use ends.
    dp = {(): (0, [])}
    for _, _, pos, before, prices, *_ in rows:
        key = before if before >= 0 else pos
        nxt = {}
        for saved, (bill, log) in dp.items():
            hit = key in saved
            available = set(saved) | {key}
            for evict in available - {key} if len(available) > cap else [None]:
                after = tuple(sorted(available - {evict}))
                # A miss can still use the preceding live planner.
                t = (bill + (0 if hit else prices[field]), log + [[int(hit), after]])
                if after not in nxt or t < nxt[after]:
                    nxt[after] = t
        dp = nxt
    return min(dp.values())


def run(times, inputs):
    panel = get("comparisons")
    assert len(panel["rows"]) == 64
    savings = [sum(r[4][j] for r in panel["rows"] if r[3] >= 0) for j in [5, 6]]
    results = []
    for h in range(4):
        info = script_run(times.setdefault(h, {}), h)
        info["prices"] = [
            [
                [memo(info["rows"][j : j + 8], cap, f) for f in [5, 6]]
                for cap in (1, 2, 3)
            ]
            for j in range(0, 64, 8)
        ]
        results.append(info)
    return dict(control=savings, runs=results)
