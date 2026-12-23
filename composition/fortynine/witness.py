from collections import Counter
from itertools import combinations

from ..fortyeight.witness import domain
from ..fortyeight.witness import run as replay


def run(times, inputs):
    def inspect(cover):
        hist = Counter()
        examples = {}
        for (i, u), (j, v) in combinations(cover, 2):
            common = set(u) & set(v)
            masks = [
                sum(1 << x for x in range(10) if not x // 2 == k) for k in range(5)
            ]

            def good(t):
                return all(any(not q & ~(m & t) for q in common) for m in masks)

            win = next(
                (x for x in sorted(range(1024), key=int.bit_count) if good(x)), None
            )
            k = -1 if win is None else win.bit_count()
            hist[k] += 1
            if k not in examples:
                examples[k] = [
                    i,
                    j,
                    win,
                    sorted(common),
                    sorted(
                        set.intersection(
                            *(
                                set(range(5))
                                & {z for z in range(5) if domain(q) >> z & 1}
                                for q in common
                            )
                        )
                    )
                    if common
                    else [],
                ]
        return [sorted(hist.items()), examples]

    return replay(times, inputs, inspect)
