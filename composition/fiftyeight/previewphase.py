"""Integer tokens shared by a reset flag, high pairs and a last pending edit."""

from ..fiftyseven import pending
from ..fiftyseven._runio import price
from ..fortyseven.common import past


def reset_prefix(chart, left, right, reset):
    # Return shortest literal bitstrings reaching each graph state, locking
    # crossings at the flag. The bit itself is physically emitted.
    def emit(best, data):
        states = [best] + [{} for _ in data]
        for i in range(len(data)):
            for a, x in states[i].items():
                for w in chart.widths:
                    if i + w > len(data):
                        continue
                    for j, t in enumerate(chart.A[a]):
                        y = x + pending.liv.word(
                            chart.S[a][1], chart.mixed, data[i : i + w], j
                        )
                        old = states[i + w].get(t)
                        if old is None or (len(y), y) < (len(old), old):
                            states[i + w][t] = y
        return states[-1]

    best = emit({0: ""}, left)
    if reset:
        best = {0: min(best.values(), key=len) + "1"}
    else:
        best = {a: x + "0" for a, x in best.items()}
    return min(emit(best, right).values(), key=len)


def choices(
    prefix, phases, high, tokens, fee, pair_fee=0, edit_fee=0, date=0, reroute=True
):
    """Prices in half-bits. Date -1, 0, 1 means before, at, beyond k."""
    plans = []
    for reset in range(1 + int(reroute)):
        for pairs in range(min(tokens - reset, high // 2) + 1):
            raw = len(prefix[reset]) + 10 * high - pairs
            r = raw % 8
            used = pairs + reset
            base = 2 * raw + reset * fee + pairs * pair_fee
            extra = int(date <= 0) * 2
            plans.append([base + extra, used, reset, pairs, 0, r])
            if not date and r in phases and used < tokens:
                plans.append([base + edit_fee, used + 1, reset, pairs, 1, r])
    opt = min(p[0] for p in plans)
    return [p for p in plans if p[0] == opt]


def price_panel(graph, mixed, pilot, prior):
    chart = pending.Chart(graph, mixed)
    left, right, prices, g = pending.reset(chart)[-1]
    prefix = [reset_prefix(chart, left, right, z) for z in [0, 1]]
    assert list(map(len, prefix)) == [prices[0] + 1, sum(prices[1:]) + 1]
    assert g == 6
    disclosure = pending.extension(chart, pilot)
    assert disclosure["heads"] == prior["heads"]
    good = disclosure["gain_phases"]
    assert good == prior["gain_phases"]
    examples = {}
    for n in [4, 9] if mixed else [0]:
        series = []
        for f in [0, 10, 12]:
            grid = []
            for b in range(2 + n // 2 + 1):
                grid.append(
                    [choices(prefix, good, n, b, f, date=t) for t in (1, 0, -1)]
                )
            series.append([f, grid])
        examples[n] = series
    return {"reset": [left, right, prefix], "last": disclosure, "grids": examples}


def interactions():
    # Nominal double benefit per reset 12, per paid pair 1, per edit 2.
    # Check every physical initial phase induced by the high strip until
    # the first strict optimum deferring a permitted positive pair.
    reports = []
    for chart in [pending.L, pending.G]:
        C = pending.Chart(chart, True)
        a, b, _, _ = pending.reset(C)[-1]
        prefix = [reset_prefix(C, a, b, z) for z in (0, 1)]
        good = pending.extension(C)["gain_phases"]
        for n in range(2, 34):
            often = []
            for q in range(1, 3 + n // 2):
                front = choices(prefix, good, n, q, 0, 1)
                if all(t[4] == 1 and t[3] < min(n // 2, q - t[2]) for t in front):
                    often.append([q, front, choices(prefix, good, n, q, 0, 1, date=1)])
            if often:
                reports.append([chart, n, good, often])
                break
    return reports


def run(times, inputs):
    # A tag beginning on a large byte cannot beat the literal at any
    # starting prediction. All longer words are monotone above this cut.
    assert all(
        min(price(q, 87 << (8 * (w - 1)), w, j) for j in range(10)) == z
        for q in range(1, 10)
        for w, z in ((1, 10), (2, 19), (4, 35))
    )
    previous = past(57, "pending")
    rows = {}
    for mode, name in [(pending.L, "line"), (pending.G, "square")]:
        for m in (False, True):
            key = name + ("_mixed" if m else "")
            rows[key] = price_panel(mode, m, False, previous[key]["delayed"])
    rows["pilot"] = price_panel(pending.G, False, True, previous["pilot"])
    return {"prices": rows, "paid_pairs": interactions()}
