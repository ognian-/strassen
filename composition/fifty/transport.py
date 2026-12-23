"""Shared omission dates and how early a stock obstruction is visible."""

from itertools import combinations

from ..fortyeight.transport import run as match


def run(times, inputs):
    result = match(times, inputs, True)
    cases = []
    for a, b, _, pairs, s, t in result["rows"]:
        good = []
        for P in combinations(range(b), 2):
            left = s[:]
            for i, y in enumerate(t):
                if i in P:
                    continue
                x = next((x for x in left if x ^ y in [0, 11]), None)
                if x is None:
                    break
                left.remove(x)
            else:
                good.append(P)
        cases.append(good)
    return [
        cases,
        sorted(set.intersection(*map(set, cases))),
        [[k, [[0, i] for i in range(1, k + 1)]] for k in range(2, 9)],
    ]
