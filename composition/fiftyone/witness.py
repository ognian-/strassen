from itertools import combinations

from ..fortyeight.witness import domain
from ..fortyeight.witness import run as replay


def run(times, inputs):
    def inspect(cover):
        stock = sorted(range(1024), key=int.bit_count)
        full = set(stock)
        broken = []
        for (i, u), (j, v) in combinations(cover, 2):
            common = sorted(set(u) & set(v))

            def valid(x, *, common=common):
                return all(
                    any(not domain(q) >> k & 1 and not q & ~x for q in common)
                    for k in range(5)
                )

            if not valid(1023):
                broken.append([i, j])
                continue
            full = {x for x in full if valid(x)}
        n = min(map(int.bit_count, full))
        return [broken, n, sorted(x for x in full if x.bit_count() == n)]

    return [replay(times, inputs, inspect, width=k) for k in (4, 5, 6, 7, 8, 9, 10)]
