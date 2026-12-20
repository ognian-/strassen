"""Forecast the exact graph visited by a cold solve or a warm edit."""

from hashlib import sha256
from random import Random
from string import ascii_lowercase
from time import perf_counter

from ..twentythree.comparisons import (
    Planner,
    acquire,
    batch,
    choose,
    direct,
    full,
    j,
    rows,
)
from .common import get


def predict(entries, old):
    shapes = sorted({k // 16 for k, x in entries.items() if x})
    live = {0}
    work = 0
    for s in shapes:
        work += len(live)
        live.update([x | s for x in live])
    changes = {
        k // 16 for k in set(entries) | set(old) if entries.get(k, 0) != old.get(k, 0)
    }
    affected = (
        [m for m in live if any(m & k == k for k in changes)] if old else list(live)
    )
    return dict(
        shape=sha256(str(shapes).encode()).hexdigest(),
        hits=len(changes),
        unions=work,
        states=len(live),
        edges=sum(m.bit_count() for m in live),
        warm=len(affected),
        recompute=sum(m.bit_count() for m in affected),
    )


def population(seed, n, h):
    rng = Random(seed)
    q = j.p.point(0, 0, 11)
    # Change values and, for the larger edits, the incidence of the attached labels.
    for i in range(48 + h):
        r = list(q)
        r[ascii_lowercase.index("wgfvibst"[i % n])] += rng.randint(
            2, 2 ** (48 if i < 48 or h == 1 else 120)
        )
        assert sum(map(bool, j.p.constraints(r))) == 2
        yield r


def run(times, inputs):
    # The largest edge budget of the XXIII cold winner.
    limit = max(
        r["cold"][1] for r in get("comparisons")["records"] if r["cold"][0] <= 4097
    )
    out = []
    matched = {}
    for seed in range(24023, 24026):
        for n in (1, 2, 4, 6):
            for h in (1, 9):
                key = f"{seed}/{n}/{h}"
                start = perf_counter()
                flags, work, z, w, _ = batch(list(population(seed, n, h)))
                times[key] = perf_counter() - start
                for mode, bills in [(2, z), (3, w)]:
                    memo = Planner(14)
                    old = {}
                    for step in (0, h):
                        label = f"{key}/{mode}/{step}"
                        rec = times[label] = {}

                        def record(k, f):
                            t = perf_counter()
                            u = f()
                            rec[k] = perf_counter() - t
                            return u

                        case = (
                            [x >> step & ((1 << 48) - 1) for x in flags],
                            work,
                            bills[step : step + 48],
                        )
                        gs, rs = rows(case)
                        state = record("build", lambda: acquire(gs, rs))
                        if step:

                            def edit():
                                for f, v in was[:h]:
                                    prev.update(gs, f, v, -1)
                                for f, v in rs[-h:]:
                                    prev.update(gs, f, v, 1)
                                assert (
                                    prev.values == state.values
                                    and prev.base == state.base
                                )

                            record("edit", edit)
                        prev, was = state, rs
                        pred = record("forecast", lambda: predict(state.values, old))
                        assert matched.setdefault(n, pred["shape"]) == pred["shape"]
                        old = state.values.copy()
                        controls = []
                        for k in (256, 4097, 7681):
                            v, t = record(str(k), lambda: choose(state.values, k))
                            assert t == min(k + 1, pred["states"])
                            controls.append(v)

                        def solve(p):
                            return p.solve(state.base, state.values)

                        if (seed + step) % 2:
                            x = record("dense", lambda: full(state))
                        y, cold = record("cold", lambda: solve(Planner(14)))
                        z0, warm = record("warm", lambda: solve(memo))
                        if not (seed + step) % 2:
                            x = record("dense", lambda: full(state))
                        assert x == y == z0 and x["cost"] == direct(case, x["order"])
                        assert cold[:2] == [pred["states"], pred["edges"]]
                        assert warm[:2] == [pred["warm"], pred["recompute"]]
                        out.append(
                            dict(
                                id=label,
                                pred=pred,
                                controls=controls,
                                cold=cold,
                                warm=warm,
                                fold=[pred[k] <= limit for k in ("edges", "recompute")],
                                **x,
                            )
                        )
    return dict(limit=limit, records=out)
