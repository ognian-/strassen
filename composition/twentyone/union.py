"""Joint continuation across two depths and four choices of final axis."""

import json
from collections import Counter, defaultdict
from functools import cache, reduce
from operator import or_

from ..twenty.union import ARCHIVE, basis, indices, profile, u


def joint(tables):
    # The union of the unused supports across all observers determines
    # every component class. Each still-live support lies inside that union.
    ids = list(zip(*(profile(v) for v in tables)))
    ins = [reduce(or_, k) for k in ids]
    active = ins[0]
    clear = [i & active for i in range(256)]
    assert len(set(ins)) == len(set(ids))
    vals = list(zip(*tables))
    for states in [ins, clear]:
        reps = {}
        for m, k in enumerate(states):
            r = reps.setdefault(k, m)
            assert vals[m] == vals[r]
            for i in range(8):
                b = 1 << i
                assert states[m | b] == states[r | b]
                if states is clear:
                    assert states[m & ~b] == states[r & ~b]
    return ins, clear


def run(times, inputs):
    panel = json.loads((ARCHIVE / "union.json").read_text())["panels"]
    charts = {r["centre"]: r["loops"] for r in u.charts()}
    jobs = defaultdict(list)
    for i, r in enumerate(panel):
        jobs[r["centre"]].append((i, r))
    log = Counter()
    records = []
    examples = {}
    for c, clients in jobs.items():
        loops = charts[c]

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

        fresh = max(k for _, r in clients for k in r["extra"]) + 1
        for i, r in clients:
            a = (*u.BASES, *r["extra"])
            menus = [
                ((*a[:-1], k), d)
                for k in (a[-1], fresh, fresh + 1, fresh + 2)
                for d in (r["level"], 5 - r["level"])
            ]
            data = [acquire(*case) for case in menus]
            if data[0] != [
                0 if m & r["neutral"] else sum(x for h, x in r["terms"] if h & m == h)
                for m in range(256)
            ]:
                raise ArithmeticError("starting table")
            row = [i, c, fresh]
            steps = [joint(data[:k]) for k in [1, 2, 4, 8]]
            for j, name in enumerate(("insert", "clear")):
                sizes = [len(set(t[j])) for t in steps]
                row.extend(sizes)
                if sizes[-1] > sizes[0]:
                    log[name] += 1
                    seen = {}
                    for m, k in enumerate(steps[0][j]):
                        l = seen.setdefault(k, m)
                        if steps[-1][j][l] != steps[-1][j][m]:
                            # In the clear model retain one differing bit and
                            # overwrite all others. Both masks see the same edits.
                            keeps = [255] if not j else [1 << h for h in indices(l ^ m)]
                            z, keep, add = next(
                                (z, k, t)
                                for z, v in enumerate(data)
                                for k in keeps
                                for t in range(256)
                                if v[(l & k) | t] != v[(m & k) | t]
                            )
                            examples.setdefault(name, [i, l, m, menus[z], keep, add])
                            break
            records.append(row)
        log["acquisitions"] += state.cache_info().currsize - 1
        state.cache_clear()
        obs.cache_clear()
    return dict(counts=log, example=examples, records=sorted(records))
