"""Preserve the original first chart result, verify a separate six-trial hybrid."""

from ..thirtyfour.meta import m, try_bank
from ..thirtyfour._proposals import trial
from .common import get
from collections import defaultdict, Counter
from time import perf_counter


def hybrid(data, bill):
    digits, start, states, ban, labels, n, idx = data
    # A single membership query. Scan names until the matching slot is known.
    for slot, h in enumerate(digits):
        bill["names"] += 1
        if h == m.MARK:
            seq = [m.retag(i, slot) for i in [9, 1, 720, 7, 62, 10]]
            break
    else:
        bill["frequency"] += 1
        bill["state_reads"] += sum(len(states[h]) for h in digits)
        sizes = Counter((k, v) for h in digits for k, v in enumerate(states[h]))
        w = tuple(
            sorted(
                range(6),
                key=lambda j: sum(sizes[k, v] for k, v in enumerate(states[digits[j]])),
            )
        )
        seq = [m.RANK[w[j:] + w[:j]] for j in range(6)]
    for i in seq:
        if trial(data, i, bill) == n:
            return i
    return try_bank(data, "chart", False, bill, True)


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
        for policy in ("chart", "lazy", "hybrid"):
            bill = Counter()
            rows = []
            stamp = perf_counter()
            for mode, box, data, mask in group:
                prev = bill["chart_calls"]
                i = (
                    hybrid(data, bill)
                    if policy == "hybrid"
                    else try_bank(data, "chart", False, bill, policy == "lazy")
                )
                rows.append([mode, box, i, bill["chart_calls"] - prev])
                assert bool(mask) == bool(i) and (not i or m.win(mask, i))
                if policy != "hybrid":
                    assert i == ((mask & -mask).bit_length() or None)
            times[arm + " " + policy] = perf_counter() - stamp
            rec.append([bill, rows])
        assert rec[0][1] == rec[1][1]
        assert rec[0][0]["joins"] == rec[1][0]["joins"]
        out[arm] = rec
    return out
