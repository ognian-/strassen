"""Exact break-even fee for arbitrary next preview positions and fixed prefixes."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache

from ..fiftysix.anglepick import compare, expose
from .choicesbase import archive, normalized, past
from .choicespilots import bill, instrument, pilot


def family(pop, decide, rent, any_order):
    words = list(map(pilot, pop))
    losses = [[bill(decide(chart, i), chart, rent) for i in range(12)] for chart in pop]

    @cache
    def cell(rows):
        best = min((sum(losses[n][i] for n in rows), i) for i in range(12))
        branches = []
        for j in range(10):
            by = defaultdict(list)
            for n in rows:
                by[words[n][j]].append(n)
            if len(by) > 1 or not any_order:
                branches.append((j, tuple((k, tuple(v)) for k, v in by.items())))
        return best, branches

    def run(fee):
        @cache
        def tree(rows, k=0):
            (cost, i), splits = cell(rows)
            key = cost * fee.denominator, 0
            winner = cost, 0, [i]
            for j, parts in splits if any_order else splits[k : k + 1]:
                d = 0
                t = len(rows)
                branches = {}
                for x, group in parts:
                    a, b, sub = tree(group, 0 if any_order else k + 1)
                    d += a
                    t += b
                    branches[x] = sub
                proposal = (d * fee.denominator + fee.numerator * t, t)
                if proposal < key:
                    key = proposal
                    winner = d, t, [i, j, branches]
            return winner

        value = tree(tuple(range(len(pop))))
        tree.cache_clear()
        return value

    return run


def analysis(ordered, revenu, rent=7, fee=1):
    if revenu:
        ordered = [(i, [z[::2] + z[1::2] for z in chart]) for i, chart in ordered]
    train = [expose(ordered[:64], r) for r in range(2)]
    held = [expose(ordered[64:], r) for r in range(2)]
    training = train[0] + train[1]
    fresh = held[0] + held[1]
    decide = instrument(train, fee, rent)
    out = []
    for general in (False, True):
        optimize = family(training, decide, rent, general)
        baseline = min(
            sum(bill(decide(chart, i), chart, rent) for chart in training)
            for i in range(12)
        )
        ratio = Fraction(0)
        trace = []
        while True:
            gross, n, z = optimize(ratio)
            trace.append((str(ratio), gross, n))
            if n == 0:
                assert gross == baseline
                break
            ratio = Fraction(baseline - gross, n)
        prices = []
        for x in (Fraction(0), Fraction(1, 10), Fraction(1, 2), Fraction(1), ratio / 2):
            gross, n, z = optimize(x)
            counter = Counter()
            regrets = []
            loss = reads = 0
            for chart in fresh:
                word = pilot(chart)
                r = z
                k = 0
                while len(r) > 1:
                    k += 1
                    if word[r[1]] not in r[2]:
                        break
                    r = r[2][word[r[1]]]
                counter[k, r[0]] += 1
                ans = decide(chart, r[0])
                reads += k
                loss += bill(ans, chart, rent)
                # Compare within the nearest-distance rule on the original integer grid.
                if x.denominator == 1:
                    regrets.append(
                        compare(
                            (ans[0] + k * int(x), ans[1]), decide(chart, 0), chart, rent
                        )
                    )
            reg = list(map(sum, zip(*regrets, strict=True)))
            prices.append(
                {
                    "fee": str(x),
                    "training": [gross, n],
                    "fresh": [loss, reads],
                    "rule": z,
                    "regret": reg,
                    "choice": sorted(counter.items()),
                }
            )
        out.append(
            {"trace": trace, "threshold": str(ratio), "any": general, "pay": prices}
        )
    return out


def _report():
    data = past(56, "angleseries")
    return [analysis(data["ordered"], r) for r in (False, True)]


def run(times=None, inputs=None):
    return normalized(_report())


if __name__ == "__main__":
    archive("adaptive", run)
