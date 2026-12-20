"""Signed batch edits, with exact induced prices restored on an undo."""

from time import perf_counter
from ..twentysix.comparisons import (
    Index,
    Planner,
    acquire,
    batch,
    choose,
    full,
    population,
    rows,
    packed,
)
from .common import get


def run(times, inputs):
    panel = get("comparisons")
    assert len(panel["records"]) == 64
    result = []
    initial = tuple(range(48))
    A = [(0, 48), (1, 49), (2, 50)]
    B = [(49, 51), (3, 52), (4, 53)]

    def reverse(s):
        return [(j, i) for i, j in s[::-1]]

    script = [[], A, B, reverse(B), reverse(A), A + B, reverse(A + B), A + reverse(A)]
    for n in (1, 2, 4, 6):
        flags, work, z, w, _ = batch(list(population(27023, n, 6)))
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
    return dict(control=len(panel["records"]), script=script, rows=result)
