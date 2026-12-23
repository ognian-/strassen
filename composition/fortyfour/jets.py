"""Activate two duplicate test columns and compare both deletion orders."""

from collections import Counter
from functools import cache

from .common import past


def run(times, inputs):
    E = past(34, "optics")["jets"]
    X = sorted(set(sum(E, [])))
    out = []
    for code, *_ in past(38, "jets"):
        label = lambda x: sum(x & t == t for t in code) % 2
        for bit in (1, 2, 4, 8, 16, 32, 64):
            base = next(
                (x for x in X if (x ^ bit) not in X and label(x) != label(x ^ bit)),
                None,
            )
            if base is None:
                continue
            add = (base ^ bit) | 384
            weights = Counter(sum(E, []))
            weights[add] += 64
            weights[base] += 1

            @cache
            def price(g, mask):
                if len({label(x) for x in g}) == 1:
                    return 0
                return sum(weights[x] for x in g) + min(
                    (
                        price(f, mask) + price(g - f, mask)
                        for i in range(9)
                        if mask >> i & 1
                        for f in [frozenset(x for x in g if x >> i & 1)]
                        if f and f != g
                    ),
                    default=100000,
                )

            values = [price(frozenset(weights), 127 | m) for m in (0, 128, 256, 384)]
            assert values[1] == values[2] == values[3]

            def erase(g, i):
                return sorted((x & ~(1 << i), y, w) for x, y, w in g)

            states = [(x, label(x), w) for x, w in weights.items()]
            assert erase(erase(states, 7), 8) == erase(erase(states, 8), 7)
            assert all(y == label(x) for x, y, w in erase(erase(states, 7), 8))
            out.append(
                [
                    code,
                    base,
                    add,
                    values,
                    values[0] - values[1] - values[2] + values[3],
                    price.cache_info().currsize,
                ]
            )
    assert out
    return out
