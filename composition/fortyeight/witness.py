"""One flagged branch with two distinct clean, independently usable replacements."""

from functools import cache
from itertools import combinations

from ..fortyfive.witness import m, old
from .common import past


def domain(m):
    return sum(1 << j for j in range((m.bit_length() + 1) // 2) if m >> (2 * j) & 3)


def run(times, inputs, inspect=None, *, width=3):
    marked = {i for i, *_ in past(43, "witness")["edges"]}
    _, trials = m.prepare()
    rows = []
    cover = []
    index = 0
    for game, report in zip(trials, old("signed")["reports"], strict=True):
        states, bit, goals = game[3]

        @cache
        def need(v, *, goals=goals):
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
                    winner = None
                    for u, v in combinations(good, 2):
                        if not domain(u[1]) & domain(v[1]) and u[2] != v[2]:
                            key = sorted([u[1].bit_count(), v[1].bit_count()])
                            cand = [key[-1], sum(key), u, v]
                            if winner is None or cand < winner:
                                winner = cand
                    rows.append([j, p, s, cap, need(q), len(good), winner])
                    if winner:
                        cover.append((j, [t[1] for t in good if t[1].bit_count() <= width]))
                        break
    if inspect:
        return inspect(cover)
    sols = []
    for mask in sorted(range(1 << 10), key=int.bit_count):
        cases = []
        for j, opts in cover:
            good = [h for h in opts if not h & ~mask]
            live = [
                next((x for x in good if not domain(x) >> k & 1), None)
                for k in range(5)
            ]
            if None in live:
                break
            cases.append([j, live])
        else:
            if sols and mask.bit_count() > sols[0][0]:
                break
            sols.append([mask.bit_count(), mask, cases])
    return {"count": len(cover), "sols": sols}
