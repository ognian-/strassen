"""Share negative chart entries across modes and preserve the original first result."""

from ..thirtyfour.meta import m
from ..forty._guard import try_bank
from ..thirtyfive.common import get
from ..thirtynine.common import get as control
from collections import defaultdict, Counter
from time import perf_counter


def run(times, inputs):
    panel = get("metasearch_pilot")
    banks = defaultdict(list)

    def visit(arm, mode, box, digits, start, states, ban, labels, n, idx, mask):
        banks[arm].append(
            (
                mode,
                box,
                (
                    digits,
                    start,
                    {j: states[j] for j in [start, *digits]},
                    ban,
                    labels,
                    n,
                    idx,
                ),
                mask,
            )
        )

    start = perf_counter()
    samples = []
    physical = m.project(visit, lambda *t: samples.append(t))
    times["physical"] = perf_counter() - start
    assert physical == panel["projection"]
    used = {tuple(sorted(q[0])) for group in banks.values() for _, _, q, _ in group}
    from .common import get as control40

    used.update(tuple(sorted(r[3])) for r in control40("meta")["samples"])
    held = []
    skipped = []
    from random import Random

    for mode, box, kids, V, ban, labels, n in samples:
        rng = Random(41000 + box)
        for t in range(512):
            order = sorted(kids)
            rng.shuffle(order)
            tail = order[:6]
            key = tuple(sorted(tail))
            if key in used:
                continue
            u = order[-1]
            x = V[u]
            for k in order[-2:5:-1]:
                u |= k
                if u in ban:
                    break
                x = m.join(x, V[k])
            else:
                used.add(key)
                mask, work = m.enumerate_bank(u, tail, {**V, u: x}, ban, labels, n)
                visit("held", mode, box, tail, u, {**V, u: x}, ban, labels, n, 0, mask)
                held.append([mode, box, t, tail, work])
                break
        else:
            skipped.append([mode, box, len(kids)])
    out = {"samples": held, "skipped": skipped}
    for arm, group in banks.items():
        rec = []
        for policy in ("lazy", "shared", "prefix", 4, 8, 16):
            negative = {}
            bill = Counter()
            rows = []
            stamp = perf_counter()
            for mode, box, data, mask in group:
                prev = bill["chart_calls"]
                rule = policy
                if isinstance(policy, int):
                    # Sample coordinate tuples before deciding to build an index.
                    from itertools import combinations, islice, chain

                    digits, start, states, ban, labels, n, idx = data
                    keys = [
                        tuple(states[digits[i]][idx] for i in s)
                        for s in islice(
                            chain.from_iterable(
                                combinations(range(6), k) for k in (3, 2)
                            ),
                            policy,
                        )
                    ]
                    bill["sample"] += sum(map(len, keys))
                    rule = "prefix" if 2 * len(set(keys)) <= len(keys) else "shared"
                    bill[rule + "_chosen"] += 1
                i = try_bank(
                    data,
                    "chart",
                    False,
                    bill,
                    True,
                    negative if policy != "lazy" else None,
                    mode,
                    rule,
                )
                rows.append([mode, box, i, bill["chart_calls"] - prev])
                assert bool(mask) == bool(i) and (not i or m.win(mask, i))
                if i is not None:
                    assert i == ((mask & -mask).bit_length() or None)
            times[arm + " " + str(policy)] = perf_counter() - stamp
            rec.append([bill, rows, len(negative)])
        assert rec[0][1] == rec[1][1]
        assert rec[0][0]["joins"] == rec[1][0]["joins"]
        if arm != "held":
            assert rec[0][1] == control("meta")[arm][0][1]
        assert rec[1][1] == rec[2][1]
        assert all(t[1] == rec[0][1] for t in rec)
        out[arm] = rec
    return out
