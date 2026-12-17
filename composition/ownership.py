"""Finite membership masks. Exact subset optimization with optional shared DAG costs."""

from collections import Counter, defaultdict
from itertools import permutations, product
from math import comb, prod

from .geometry import indices


def union_all(masks):
    result = 0
    for mask in masks:
        result |= mask
    return result


def unions(masks):
    result = [0]
    for mask in masks:
        result += [x | mask for x in result]
    return result


def inventory(rows):
    """Sparse finite-inventory Pascal coefficients, including the empty face."""
    if not rows or any(
        len(row) != len(rows[0]) or any(type(r) is not int or r < 0 for r in row) for row in rows
    ):
        raise ValueError("nonnegative rectangular incidence inventory required")
    result = Counter()
    for row in rows:
        for index in product(*(range(r + 1) for r in row)):
            result[index] += prod(comb(r, k) for r, k in zip(row, index))
    return result


def measures(n, masks):
    """Keep labelled intersections and independently invert the multiplicity profile."""
    if n < 0 or any(a < 0 or a >> n for a in masks):
        raise ValueError("outside universe")
    full = (1 << n) - 1
    intersections = [full]
    for a in masks:
        intersections += [x & a for x in intersections]
    m = len(masks)
    layers = [0] * (m + 1)
    for k, x in enumerate(intersections):
        layers[k.bit_count()] += x.bit_count()
    h = [
        sum((-1) ** (j - r) * comb(j, r) * layers[j] for j in range(r, m + 1)) for r in range(m + 1)
    ]
    direct = Counter(sum(a >> i & 1 for a in masks) for i in range(n))
    if any(h[r] != direct[r] for r in range(m + 1)):
        raise ArithmeticError("Pascal inversion")
    return dict(layers=layers, h=h, intersections=list(map(int.bit_count, intersections)))


def owners(masks, order):
    if sorted(order) != list(range(len(masks))):
        raise ValueError("expected a permutation")
    seen = 0
    assigned = [0] * len(masks)
    for j in order:
        assigned[j] = masks[j] & ~seen
        seen |= masks[j]
    return tuple(assigned)


def schedule(n, masks, work=None):
    """work[i] is a bitset of paid nodes needed by test i. A node is paid once
    per surviving tuple. Branches or loads can have their own distinct bits.
    """
    m = len(masks)
    if n < 0 or any(a < 0 or a >> n for a in masks):
        raise ValueError("outside universe")
    if work is None:
        work = tuple(1 << i for i in range(m))
    if len(work) != m or any(a < 0 for a in work):
        raise ValueError("invalid work sets")
    reject, paid = unions(masks), unions(work)
    states = [(0, ())]
    for s in range(1, 1 << m):

        def step(i):
            prev = s ^ (1 << i)
            cost, order = states[prev]
            return (
                cost + (n - reject[prev].bit_count()) * (work[i] & ~paid[prev]).bit_count(),
                order + (i,),
            )

        states.append(min(map(step, indices(s))))
    cost, order = states[-1]
    assigned = owners(masks, order)
    if sum(assigned) != reject[-1]:
        raise ArithmeticError("ownership failure")
    return dict(
        cost=cost,
        order=order,
        newly_rejected=[assigned[i].bit_count() for i in order],
        remaining=n - reject[-1].bit_count(),
        transitions=m * (1 << m) // 2,
    )


def parity(m):
    if m < 2:
        raise ValueError("at least two tests")
    n = 1 << (m - 1)
    results = []
    for p in (0, 1):
        inputs = [x for x in range(2 * n) if (x % n).bit_count() % 2 == p]
        masks = tuple(sum((x >> j & 1) << i for i, x in enumerate(inputs)) for j in range(m))
        a = measures(n, masks)
        for k, count in enumerate(a["intersections"]):
            if k.bit_count() <= m - 2 and count != n >> k.bit_count():
                raise ArithmeticError("low marginals differ")
        best = schedule(n, masks)
        if best["cost"] != 2 * n - 1 - p or (best["order"][-1] == m - 1) != bool(p):
            raise ArithmeticError("bad parity optimum")
        results.append(best["cost"])
    return results


def quad_masks(c):
    return tuple(
        sum((not (x * x + x + c) % p) << (x - 40) for x in range(40, 104)) for p in (3, 5, 7, 11)
    )


def pilot():
    groups = defaultdict(list)
    examples = {}
    for c in range(1, 2310, 2):
        masks = quad_masks(c)
        if not all(masks):
            continue
        gram = tuple(tuple((a & b).bit_count() for b in masks) for a in masks)
        costs = []
        for order in permutations(range(4)):
            live, cost = (1 << 64) - 1, 0
            for i in order:
                cost += live.bit_count()
                live &= ~masks[i]
            costs.append(cost)
        best = schedule(64, masks)
        if min(costs) != best["cost"]:
            raise ArithmeticError("DP vs enumeration")
        groups[gram].append(costs)
        if c in (603, 813):
            repeated = [
                tuple((a >> i & 1) + (b >> i & 1) for a, b in (masks[:2], masks[2:]))
                for i in range(64)
            ]
            coefficients = inventory(repeated)
            examples[c] = dict(
                inventory=sorted(coefficients.items()),
                gram=gram,
                masks=masks,
                optimal=best,
                ties=costs.count(min(costs)),
                **measures(64, masks),
            )
    oracle = common = conflicts = 0
    for group in groups.values():
        a = sum(map(min, group))
        b = min(map(sum, zip(*group)))
        oracle += a
        common += b
        conflicts += int(a < b)
    return dict(
        active=sum(map(len, groups.values())),
        classes=len(groups),
        conflicts=conflicts,
        oracle=oracle,
        gram_only=common,
        examples=examples,
        parity=[parity(m) for m in range(2, 11)],
    )
