"""Cross-panel acquisition by exact selected axes, retaining every lifted row."""

import json
from collections import Counter, defaultdict
from functools import lru_cache
from random import Random
from time import perf_counter

from ..campaign18 import ARCHIVE as XVIII
from ..seventeen.rdic import ARCHIVE, basis, indices, u


def run(times, inputs):
    panel = json.loads((ARCHIVE / "union.json").read_text())["panels"]
    old = json.loads((XVIII / "union.json").read_text())
    loops = {c["centre"]: c["loops"] for c in u.charts()}
    rng = Random(1708)
    ticks = old["queries"]
    jobs = defaultdict(list)
    for i, r in enumerate(panel):
        jobs[r["centre"]].append((i, r, rng.sample(range(256), 256)))
    # Have one joint computation supply both depths. Charge first use to
    # the earliest (round, panel) and preserve all other consumers.
    curve = Counter()
    clocks = Counter()
    changes = allkeys = 0
    example = None
    for centre, clients in jobs.items():
        rows = loops[centre]
        obs = {}
        owners = defaultdict(dict)
        start = perf_counter()

        @lru_cache(None)
        def state(axes):
            if not axes:
                return u.reduce_flags([]), ([], [], []), [0, 0, 0]
            prev, sep, _ = state(axes[:-1])
            k = axes[-1]
            if k not in obs:
                obs[k] = u.observe(rows, k)
            joint = u.reduce_flags(obs[k], prev)
            fs = u.flags(joint)
            g = (
                fs
                if len(axes) == 1
                else [basis(a + b) for a, b in zip(sep, state((k,))[1], strict=True)]
            )
            values = [
                (-1) ** len(axes) * ((1 << (len(rows) - len(a))) - (1 << (len(rows) - len(b))))
                for a, b in zip(g, fs, strict=True)
            ]
            return joint, g, values

        for t in range(1, 257):
            for i, r, requests in clients:
                mask = requests[t - 1]
                axes = (*u.BASES, *r["extra"])
                total = 0
                sub = mask
                while sub:
                    key = tuple(axes[j] for j in indices(sub))
                    owners[key].setdefault(i, t)
                    total += state(key)[2][r["level"] - 1]
                    sub = (sub - 1) & mask
                expected = (
                    0 if mask & r["neutral"] else sum(x for h, x in r["terms"] if h & mask == h)
                )
                if expected != total:
                    raise ArithmeticError("union")
            if t in ticks:
                curve[t] += len(owners)
                clocks[t] += perf_counter() - start
        if state.cache_info().misses != len(owners) + 1:
            raise ArithmeticError("unused intersection")
        allkeys += len(owners)
        for key, order in owners.items():
            uses = sorted((t, i) for i, t in order.items())
            if len(uses) > 1:
                changes += 1
                if example is None and len(key) > 1 and any(state(key)[2]):
                    # Remove the first consuming panel, recompute its successor
                    # from the original stream, and verify both lift dimensions.
                    first = uses[0][1]
                    replay = min(
                        (t, i)
                        for i, r, requests in clients
                        if i != first
                        for t, m in enumerate(requests, 1)
                        if set(key) <= {(*u.BASES, *r["extra"])[j] for j in indices(m)}
                    )
                    if replay != uses[1]:
                        raise ArithmeticError("owner deletion")
                    direct = u.flags(u.reduce_flags([row for b in key for row in obs[b]]))
                    if list(map(len, direct)) != list(map(len, u.flags(state(key)[0]))):
                        raise ArithmeticError("joint")
                    example = dict(
                        centre=centre, axes=key, before=uses[0], after=uses[1], values=state(key)[2]
                    )
        state.cache_clear()
    if not example:
        raise ArithmeticError("deletion")
    times["cumulative"] = [clocks[t] for t in ticks]
    return dict(
        queries=ticks,
        separate=old["requested"],
        shared=[curve[t] for t in ticks],
        evaluations=len(panel) * 256,
        keys=allkeys,
        shared_owners=changes,
        deletion=example,
    )
