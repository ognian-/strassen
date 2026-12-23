"""The fixed symmetric stock-four face, retaining the required two sites."""

from itertools import combinations

from .common import old


def run(times, inputs):
    n = 2 + old("lifts")["sites"]
    result = []
    pairs = [set(p) for p in ((0, 1), (2, 3), (4, 5))]
    for tariff in ([1] * n, list(range(n))):
        sets = list(combinations(range(n), 4))
        for charge in ("activation", "free"):

            def fee(s, p):
                return max(tariff[i] for i in s if charge == "activation" or i not in p)

            best = [min(fee(s, p) for s in sets if p <= set(s)) for p in pairs]
            good = [
                {s for s in sets if p <= set(s) and fee(s, p) == b}
                for p, b in zip(pairs, best)
            ]
            result.append(
                [
                    tariff,
                    charge,
                    best,
                    list(map(len, good)),
                    [len(x & y) for x, y in combinations(good, 2)],
                    len(set.intersection(*good)),
                ]
            )
    return result
