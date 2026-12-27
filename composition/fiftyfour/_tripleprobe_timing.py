"""Small exact selection problems. A terminal block may still contain several powers."""

from collections import defaultdict
from functools import cache, lru_cache
from itertools import combinations

from ._tripleprobe_geometry import minimum_cover, read, samples


def partition(values):
    out = defaultdict(int)
    for i, x in enumerate(values):
        out[x] |= 1 << i
    return tuple(sorted(out.values()))


def fixed_cost(require, parts):
    # A test hits a pair if it never leaves both endpoints in one child.
    cuts = {
        sum(
            1 << j
            for j, (i, k) in enumerate(require)
            if not any((g >> i) & (g >> k) & 1 for g in p)
        )
        for p in parts
    }
    return minimum_cover(len(require), cuts)


def tree_cost(n, require, parts, address):
    """Minimize six objectives independently, allowing all binary prefix codes.

    Order in the answer is worst/sum for readings, bits and bits plus addresses.
    """
    conflicts = tuple((1 << i) | (1 << j) for i, j in require)

    @cache
    def solve(state):
        if not any(state & p == p for p in conflicts):
            return (0,) * 6
        m = state.bit_count()
        best = [float("inf")] * 6
        for partition in parts:
            blocks = [state & g for g in partition if state & g]
            if len(blocks) < 2:
                continue
            assert len(blocks) <= 3
            sub = [solve(g) for g in blocks]
            sizes = [g.bit_count() for g in blocks]
            # With three outcomes one leaf costs one bit, the other two cost two.
            for j in range(3):
                fixed = (0, 0, address)[j]
                depth = [a[2 * j] for a in sub]
                total = sum(a[2 * j + 1] for a in sub)
                if j == 0 or len(blocks) == 2:
                    worst = 1 + max(depth)
                    bits = m
                else:
                    d, e, _ = sorted(depth, reverse=True)
                    worst = max(1 + d, 2 + e)
                    bits = 2 * m - max(sizes)
                best[2 * j] = min(best[2 * j], fixed + worst)
                best[2 * j + 1] = min(best[2 * j + 1], fixed * m + bits + total)
        assert all(x < float("inf") for x in best)
        return tuple(best)

    return solve((1 << n) - 1)


@lru_cache(maxsize=512)
def all_parts(fields, offset):
    triangles = sorted(set(fields) - {()})
    return frozenset(
        p
        for site in samples(triangles, offset)
        if len(p := partition(read(t, site) for t in fields)) > 1
    )


@lru_cache(maxsize=2048)
def optimum(n, required, actions, k):
    fixed = fixed_cost(required, actions)
    rates = tree_cost(n, required, actions, (k - 1).bit_length())
    return fixed, rates


def price(blocks, offset):
    """Block tuples are (side symbols, target symbols, installed outputs or None).

    None permits arbitrary locations. For that experiment the available menu
    contains one representative per informative partition at the known context.
    """
    peak = [0] * 4
    total = [0] * 4
    active = 0
    largest_menu = 0
    for side, target, installed in blocks:
        n = len(side)
        required = tuple(
            (i, j)
            for i, j in combinations(range(n), 2)
            if side[i] == side[j] and target[i] != target[j]
        )
        if not required:
            continue
        active += 1
        if installed is None:
            actions = all_parts(target, offset)
            k = len(actions)
        else:
            actions = frozenset(partition(col) for col in zip(*installed))
            k = len(installed[0])
        largest_menu = max(largest_menu, k)
        fixed, rates = optimum(n, required, actions, k)
        assert rates[0] <= fixed and rates[1] <= n * fixed
        assert rates[2] <= 2 * rates[0] and rates[3] <= 2 * rates[1]
        for j, value in enumerate((fixed, *rates[0::2])):
            peak[j] = max(peak[j], value)
        for j, value in enumerate((n * fixed, *rates[1::2])):
            total[j] += value
    return [active, largest_menu, peak, total]
