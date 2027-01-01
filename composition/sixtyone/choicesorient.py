"""Separate the two withheld orientations in the shortened replay."""

from collections import Counter
from functools import cache

from ..fortyseven.common import past
from ..sixty.choicesangles import bill, data, expose, menu, pilot
from ..sixty.choicesbase import emit
from .choicesreturn import observe


def exact_tree(index, allow_errors):
    examples = past(61, "choicesreturn")["observations"]
    bills = Counter()
    answer = {}
    for r in examples:
        m = r[6]
        t = tuple(int(a != b) for a, b in zip(r[7], r[8], strict=True))
        y = t[index] if index < 2 else 2 * t[0] + t[1]
        assert answer.setdefault(m, y) == y
        bills[m] += 1

    @cache
    def opt(cell):
        counts = Counter()
        for m in cell:
            counts[answer[m]] += bills[m]
        n = sum(counts.values())
        z, y = min((-q, y) for y, q in counts.items())
        if n == -z:
            return [0, 0, y]
        best = [(n + z) * 10 if allow_errors else 1000000000, 0, y]
        for h in range(1, 16):
            high = tuple(m for m in cell if m >> h & 1)
            low = tuple(m for m in cell if not m >> h & 1)
            if high and low:
                a, b = opt(high), opt(low)
                best = min(best, [n + a[0] + b[0], h, a, b])
        return best

    result = opt(tuple(sorted(bills)))
    return [result, opt.cache_info().currsize]


def run():
    measurements = past(61, "choicesangles")
    old, _ = data()
    training = past(60, "choicesangles")["reports"]
    charts = [{}, {}]
    for j, u, h, g, t, left, right, v in measurements["paired"]:
        charts[h].setdefault(j, [[] for _ in range(5)])[g].append((v > 0) - (v < 0))
    panels = []
    for j, (lo, hi) in enumerate([(0, 16), (16, 20)]):
        for even in (0, 1):

            def ordered(L, even=even):
                if not even:
                    return L
                return [(i, [z[::2] + z[1::2] for z in c]) for i, c in L]

            decide = menu([expose(ordered(old[0][:64]), r) for r in range(2)])
            catalog = []
            for (winner, trials), (baseline, past_trials) in zip(
                measurements["reports"][j][even], training[even], strict=True
            ):
                t, w, cost, _, _, use, fallback = winner
                assert trials == past_trials and (t, w, cost[:2], use, fallback) == (
                    baseline[0],
                    baseline[1],
                    baseline[2][:2],
                    baseline[5],
                    baseline[6],
                )
                totals = []
                for r in range(2):
                    tapes = [expose(ordered(list(h.items())[lo:hi]), r) for h in charts]
                    fees = []
                    for x, y in zip(*tapes, strict=True):
                        profile = pilot(x) + pilot(y)
                        key = "".join(profile[i] for i in w)
                        pick = use.get(key, fallback)
                        fees.append(
                            [key, pick, bill(decide(x, pick)[0], x, 7) + len(w)]
                        )
                    totals.append([sum(z[-1] for z in fees), fees])
                assert sum(s for s, _ in totals) == sum(cost[2:])
                catalog.append([t, w, totals])
            panels.append([j, even, catalog])
    return {
        "reports": panels,
        "readers": [[exact_tree(i, t) for t in (False, True)] for i in range(3)],
        "conditions": [
            observe(measurements["targeted"][h]) for h in ["historic", "prospective"]
        ],
    }


if __name__ == "__main__":
    emit(run)
