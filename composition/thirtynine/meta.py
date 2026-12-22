"""Share negative chart entries across modes and preserve the original first result."""

from ..thirtyfour.meta import m
from ._guard import try_bank
from ..thirtyfive.common import get
from .common import get as control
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
    physical = m.project(visit)
    times["physical"] = perf_counter() - start
    assert physical == panel["projection"]
    out = {}
    for arm, group in banks.items():
        rec = []
        for policy in ("lazy", "shared", "prefix", "third", "gate"):
            negative = {}
            bill = Counter()
            rows = []
            stamp = perf_counter()
            for mode, box, data, mask in group:
                prev = bill["chart_calls"]
                i = try_bank(
                    data,
                    "chart",
                    False,
                    bill,
                    True,
                    negative if policy != "lazy" else None,
                    mode,
                    policy,
                )
                rows.append([mode, box, i, bill["chart_calls"] - prev])
                assert bool(mask) == bool(i) and (not i or m.win(mask, i))
                if i is not None:
                    assert i == ((mask & -mask).bit_length() or None)
            times[arm + " " + str(policy)] = perf_counter() - stamp
            rec.append([bill, rows, len(negative)])
        assert rec[0][1] == rec[1][1]
        assert rec[0][0]["joins"] == rec[1][0]["joins"]
        assert rec[0][1] == control("meta")[arm][0][1]
        assert rec[1][1] == rec[2][1]
        assert all(t[1] == rec[0][1] for t in rec)
        out[arm] = rec
    return out
