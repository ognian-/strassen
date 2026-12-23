"""All ordered layouts for a representative signing per defect."""

from collections import Counter
from itertools import permutations, product

from ..fortyfive.prices import run as census
from .common import get


def run(times, inputs):
    families = get("signed", inputs)["by_support"]

    def compare(pairs, triples, factors):
        out = Counter()
        examples = {}
        for p, q in product(permutations(range(4)), repeat=2):

            def travel(g):
                ts, E = g
                H = [
                    (
                        [p.index(i) for i, x in enumerate(factors[t][0]) if x]
                        + [q.index(j) for j, y in enumerate(factors[t][1]) if y]
                    )
                    for t in ts
                ]
                return min(
                    sum(abs(i - h) for R in H for i in R) for h in range(4)
                ) + sum(abs(d) * (1 + abs(p.index(i) - q.index(j))) for i, j, d in E)

            win = min(map(travel, triples)) < min(map(travel, pairs))

            def width(b):
                # Permute the two inputs and leave the output in original order.
                return sum(
                    min(
                        sum(abs(t - order.index(i)) for i in range(4) if m >> i & 1)
                        for t in range(4)
                    )
                    for g in b
                    for m, order in zip(g, (p, q, (0, 1, 2, 3)))
                )

            bills = [width(b) for _, (_, _, (_, _, b, _, _)) in families]
            key = win, min(bills), sum(t == 2 for t in bills)
            out[key] += 1
            examples.setdefault(key, [p, q])
        return [[k, out[k], examples[k]] for k in sorted(out)]

    return census(times, inputs, compare)
