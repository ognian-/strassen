"""Normal tube rows above the hypersurface degree and their actual calibrations."""

import json
from itertools import combinations_with_replacement
from math import prod

from ..sixtyone.orbit import V
from ..sixtyone.scroll_surface import HERE
from ._write import emit


def read(part):
    return json.loads((HERE / f"scroll_{part}.json").read_text())


def feasible(e, n):
    for t, v in V.items():
        low = [max(0, (a + b) // 33) for a, b in zip(e, v, strict=True)]
        need = n - 1 - sum(low)
        if need < 0:
            continue
        for plus in combinations_with_replacement(range(6), need):
            J = [a + plus.count(i) for i, a in enumerate(low)]
            h = tuple(32 - x - b + 33 * j for x, b, j in zip(e, v, J, strict=True))
            assert min(h) >= 0
            yield (
                t,
                J,
                h,
                prod(
                    33 * l - x
                    for x, j in zip(v, J, strict=True)
                    for l in range(1, j + 1)
                ),
            )


def late(k):
    for n in range(60 // (k - 33), 1, -1):
        gap = (11 + n) // n
        if gap * (n - 1) >= 12:
            continue
        for t, v in V.items():
            if v[5] != 11:
                continue
            u = []
            need = k - 33 + gap
            for z in v[:5]:
                a = min(need, (32 - z) // n)
                u.append(a)
                need -= a
            if need:
                continue
            x = (*u, 33 - gap)
            assert all(not list(feasible([l * b for b in x], l)) for l in range(1, n))
            J, h = next(
                (J, h) for s, J, h, _ in feasible([n * b for b in x], n) if s == t
            )
            return [k, n, x, t, J, h]
    raise AssertionError


def surface():
    a = [
        tuple(v + 8 * (j != 5) for j, v in enumerate(row))
        for row in read("chart")["power"]
    ]
    result = []
    terms = {tuple([0] * 6)}
    for n in (1, 2, 3):
        terms = {
            tuple(s + t for s, t in zip(x, e, strict=True)) for x in terms for e in a
        }
        assert not any(list(feasible(x, n)) for x in terms)
        result.append(len(terms))
    return result


def run():
    return {"late": [late(k) for k in range(34, 52)], "actual_powers": surface()}


if __name__ == "__main__":
    emit(run)
