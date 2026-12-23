"""One flagged branch with two distinct clean, independently usable replacements."""

from functools import cache
from itertools import combinations

from ..fortyfive.witness import m, old
from .common import past


def run(times, inputs):
    marked = {i for i, *_ in past(43, "witness")["edges"]}
    _, trials = m.prepare()
    rows = []
    index = 0
    for game, report in zip(trials, old("signed")["reports"], strict=True):
        states, bit, goals = game[3]

        @cache
        def need(v):
            if not v:
                return 0
            return 1 + min(need(v & ~g) for g in goals if g & (v & -v))

        for p, _, rs in report["faults"]:
            for s, h, *_ in rs:
                j = index
                index += 1
                if j not in marked:
                    continue
                q = sum(
                    1 << i for i, t in enumerate(states) if (t & p).bit_count() == s
                )
                assert q == h
                tests = []
                for b in range(1, 2 * bit):
                    bins = [0] * (b.bit_count() + 1)
                    for i, t in enumerate(states):
                        if q >> i & 1:
                            bins[(t & b).bit_count()] |= 1 << i
                    tests.append([max(map(need, bins)), b, sorted(set(bins) - {0})])
                for cap in range(1, need(q) + 1):
                    good = [t for t in tests if t[0] <= cap]
                    if not good:
                        continue
                    winner = next(
                        (
                            [u, v]
                            for u, v in combinations(
                                sorted(good, key=lambda r: r[1].bit_count()), 2
                            )
                            if not u[1] & v[1] and u[2] != v[2]
                        ),
                        None,
                    )
                    rows.append([j, p, s, cap, need(q), len(good), winner])
                    if winner:
                        break
    return rows
