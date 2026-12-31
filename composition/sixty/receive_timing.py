"""Upper and lower questions about report schedules with one hidden gain change."""

import argparse
import json
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path


def game(dates, errors=0, size=2, switches=1, cap=25000, width=2):
    """Finite adverse game. Exponents encode multiplicative gains and reports."""
    # A common global factor on a profile has no cost or value.
    profiles = list(product(range(size), repeat=3))
    profiles = [p for p in profiles if min(p) == 0]
    gains = range(width)
    broad = (1 << width) - 1
    starts = sum(1 << (j * width) for j in range(len(profiles)))
    full = starts * broad

    def expand(mask):
        # Gain can change to any value, without changing either profile or errors.
        bits = 0
        for g in gains:
            bits |= (mask >> g) & starts
        return bits * broad

    table = [
        [
            sum(
                1 << (j * width + g)
                for j, p in enumerate(profiles)
                for g in gains
                if p[i] + g == r
            )
            for r in range(width + size - 1)
        ]
        for i in range(3)
    ]

    def step(state, honest):
        # A mask per (spent switches, spent errors).
        new = [0] * len(state)
        for k, m in enumerate(state):
            new[k] |= m & honest
            if (k % (errors + 1)) < errors:
                new[k + 1] |= m
        for k in range(switches * (errors + 1) - 1, -1, -1):
            new[k + errors + 1] |= expand(new[k])
        return tuple(new)

    def won(state):
        union = 0
        for m in state:
            union |= m
        return (expand(union) & starts).bit_count() <= 1

    @lru_cache(None)
    def can(n, state):
        if can.cache_info().misses > cap:
            raise TimeoutError
        if won(state):
            return True
        if n == 0:
            return False
        for row in table:
            if all(
                can(n - 1, step(state, row[r]))
                for r in sorted(
                    range(len(row)), key=lambda u: abs(2 * u - size - width + 2)
                )
            ):
                return True
        return False

    initial = (full,) + (0,) * ((errors + 1) * (switches + 1) - 1)
    result = can(dates, initial)
    return {
        "dates": dates,
        "errors": errors,
        "size": size,
        "width": width,
        "switches": switches,
        "can": result,
        "states": can.cache_info().misses,
    }


def possible(word):
    # For arbitrary profiles and one gain change on each of two paths.
    out = []
    for count in range(3):
        for removed in combinations(range(len(word)), count):
            w = [(j + 1, i) for j, i in enumerate(word) if j not in removed]
            assert len({i for _, i in w}) == 3

            def jumps(letters):
                return sum(a != b for a, b in zip(letters[1:], letters))

            assert jumps([i for _, i in w]) > 2
            for special in "012":
                steps = jumps([i == special for _, i in w])
                if steps <= 2:
                    left = [j for j, i in w if i == special]
                    assert (
                        len(left) == 1
                        and len(removed) == 2
                        and all(word[j] == special for j in removed)
                    )
                    out.append([int(special), left[0], steps])
    return sorted(out)


def run():
    return {
        "bound": [game(5), game(9, 1), game(10, 1)],
        "exceptions": {
            word: possible(word) for word in ("012012012", "0120120102", "0120120212")
        },
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    arg = cli.parse_args()
    arg.out.write_text(json.dumps(run(), indent=2, sort_keys=True) + "\n")
