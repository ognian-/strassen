"""Incremental edge forecasts with dense-step eviction."""

from time import perf_counter
from .common import get
from ..twentyfour.comparisons import (
    Planner,
    acquire,
    batch,
    choose,
    direct,
    full,
    population,
    predict,
    rows,
)


UNIVERSE = (1 << 16384) - 1
PRESENT = [(UNIVERSE // ((1 << d) + 1)) << d for d in (1 << i for i in range(14))]


def packed(shapes):
    live = 1
    containing = {}
    for s in sorted(shapes):
        image = live
        above = UNIVERSE
        for i, col in enumerate(PRESENT):
            if s >> i & 1:
                above &= col
                image = (image & col) | ((image & ~col) << (1 << i))
        live |= image
        containing[s] = above
    return live, {s: v & live for s, v in containing.items()}


class Index:
    def __init__(self, fast=True):
        self.fast = fast
        self.by = {}
        self.old = {}
        self.edges = 0

    def update(self, entries):
        shapes = {k // 16 for k, v in entries.items() if v}
        rebuild = shapes != self.by.keys()
        if rebuild and self.fast:
            bits, self.by = packed(shapes)
            self.total = bits.bit_count()
            self.edges = sum((bits & c).bit_count() for c in PRESENT)
            self.old = {}
        elif rebuild:
            live = {0}
            for s in sorted(shapes):
                live.update([x | s for x in live])
            self.by = {t: sum(1 << m for m in live if t & m == t) for t in shapes}
            self.by_size = [
                sum(1 << m for m in live if m.bit_count() == k) for k in range(15)
            ]
            self.total = len(live)
            self.edges = sum(t.bit_count() for t in live)
            self.old = {}
        dirty = 0
        changes = {
            k // 16
            for k in set(entries) | set(self.old)
            if self.old.get(k, 0) != entries.get(k, 0)
        }
        for s in changes:
            dirty |= self.by[s]
        warm = (
            sum((dirty & c).bit_count() for c in PRESENT)
            if self.fast
            else sum(i * (u & dirty).bit_count() for i, u in enumerate(self.by_size))
        )
        self.old = entries.copy()
        return [
            rebuild,
            self.total,
            self.edges,
            self.total if rebuild else dirty.bit_count(),
            warm,
        ]


def run(times, inputs):
    budget = get("comparisons")["limit"]
    results = []
    matched = {}
    for seed in range(25023, 25026):
        for n in (1, 2, 4, 6):
            h = 1 + (seed + n) % 4
            steps = (0, h, 2 * h + 3, 2 * h + 4)
            flags, work, z, w, _ = batch(list(population(seed, n, steps[-1])))
            for mode, bills in [(2, z), (3, w)]:
                memo = Planner(14)
                index, naive = Index(), Index(False)
                prev = {}
                kept = True
                for pos, step in enumerate(steps):
                    key = f"{seed}/{n}/{mode}/{step}"
                    rec = times[key] = {}

                    def run_one(k, f):
                        start = perf_counter()
                        v = f()
                        rec[k] = perf_counter() - start
                        return v

                    case = (
                        [x >> step & ((1 << 48) - 1) for x in flags],
                        work,
                        bills[step : step + 48],
                    )
                    gs, rs = rows(case)
                    state = acquire(gs, rs)
                    v = state.values
                    inc = run_one("index", lambda: index.update(v))
                    assert inc == run_one("enumerated", lambda: naive.update(v))
                    pred = run_one("forecast", lambda: predict(v, prev))
                    assert matched.setdefault(n, pred["shape"]) == pred["shape"]
                    assert inc[1:] == [
                        pred[i] for i in ("states", "edges", "warm", "recompute")
                    ]
                    choices = []
                    for k in (256, 4097, 7681):
                        a, b = run_one(str(k), lambda: choose(v, k))
                        assert b == min(inc[1], k + 1)
                        choices.append(a)
                    cold = inc[0] or not kept
                    # A required dense pass on the second batch explicitly evicts the table.
                    select = pos != 1 and inc[4] <= budget
                    if (seed + pos) % 2:
                        dense = run_one("dense", lambda: full(state))
                    exact, count = run_one("plan", lambda: memo.solve(state.base, v))
                    if not (seed + pos) % 2:
                        dense = run_one("dense", lambda: full(state))
                    assert count[:2] == inc[3:] and exact == dense
                    assert direct(case, exact["order"]) == exact["cost"]
                    results.append(
                        dict(
                            id=key,
                            counts=count,
                            index=inc,
                            cold=cold,
                            selected=select,
                            controls=choices,
                            full=pred,
                            **exact,
                        )
                    )
                    kept = select
                    if kept:
                        prev = v.copy()
                    else:
                        prev = {}
                        memo = Planner(14)
                        index, naive = Index(), Index(False)
    return dict(records=results, limit=budget, matched=matched)
