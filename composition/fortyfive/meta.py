"""Use collisions seen during validation to decide whether to build the index."""

from collections import Counter, defaultdict
from time import perf_counter

from ..fortytwo._guard import try_bank
from ..thirtyfive.common import get
from ..thirtyfour.meta import m


def run(times, inputs, threshold=None, sequential=False):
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

    # Freeze a rate on other families. Count sunk work once.
    def price(b):
        return sum(b[k] for k in ("validation_coordinates", "index_reads", "decisions"))

    rows = []
    for arm, group in banks.items():
        modes = sorted(set(mode for mode, *_ in group))
        for mode0 in modes:
            held = [t for t in group if t[0] == mode0]
            train = [t for key, g in banks.items() for t in g if t[0] != mode0]
            if not train:
                continue

            def walk(g, policy, rate=0):
                bill = Counter()
                negative = {}
                answers = []
                cut = max(1, len(g) // 4) if threshold is None else threshold
                switch = False
                for j, (mode, box, data, mask) in enumerate(g):
                    if (
                        j == cut or j == 2 * cut and not switch and sequential
                    ) and policy == "adaptive":
                        bill["decisions"] += 1
                        # compare remaining estimated validation against the frozen index rate
                        volume = len(g) - cut if threshold is None else cut
                        switch = (
                            volume * bill["validation_coordinates"]
                            > j * volume * rate + j
                        )
                    rule = "prefix" if switch or policy == "prefix" else "shared"
                    i = try_bank(data, "chart", False, bill, True, negative, mode, rule)
                    assert bool(mask) == bool(i) and (not i or m.win(mask, i))
                    answers.append(i)
                return price(bill), switch, bill, answers

            from fractions import Fraction

            rate = Fraction(walk(train, "prefix")[0], len(train))
            trials = [walk(held, t, rate) for t in ("shared", "prefix", "adaptive")]
            assert trials[0][-1] == trials[1][-1] == trials[2][-1]
            rows.append(
                [arm, mode0, len(held), len(train), str(rate), [z[:3] for z in trials]]
            )
    return rows
