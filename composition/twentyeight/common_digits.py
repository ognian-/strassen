"""Static binary tests on observable costs and set-valued actions."""

from collections import defaultdict
from functools import cache, reduce
from itertools import combinations
from operator import and_, or_

from ..twentyseven.digits import bits


def minimal(edges):
    family = sorted(set(edges), key=lambda q: (q.bit_count(), q))
    seen = []
    for x in family:
        if not any(y & x == y for y in seen):
            seen.append(x)
    return tuple(seen)


@cache
def hit(edges):
    """Minimum size, multiplicity, intersection, union, least minimizer."""
    if not edges:
        return (0, 1, 0, 0, 0)
    if not edges[0]:
        return None
    forced = 0
    for x in edges:
        if x & (x - 1):
            break
        forced |= x
    if forced:
        d, n, a, b, c = hit(tuple(x for x in edges if not x & forced))
        return d + forced.bit_count(), n, a | forced, b | forced, c | forced
    active = edges[0]
    while True:
        updated = reduce(or_, (e for e in edges if e & active))
        if updated == active:
            break
        active = updated
    other = tuple(e for e in edges if not e & active)
    if other:
        d, n, a, b, c = hit(other)
        f, m, x, y, z = hit(tuple(e for e in edges if e & active))
        return d + f, n * m, a | x, b | y, c | z
    best = 10**9
    count = must = can = show = forbidden = 0
    for u in bits(edges[0]):
        choice = hit(minimal(x & ~forbidden for x in edges if not x & u))
        forbidden |= u
        if choice is None:
            continue
        d, n, a, c, t = choice
        if d + 1 < best:
            best, count, must, can, show = d + 1, n, a | u, c | u, t | u
        elif d + 1 == best:
            count += n
            must &= a | u
            can |= c | u
            show = min(show, t | u)
    return best, count, must, can, show


def certificate(edges):
    basis = minimal(edges)
    value = hit(basis)
    if value is not None:
        assert all(x & value[-1] for x in basis)
    return [basis, value]


def clauses(items):
    """Two constraint families for pairs (readings, bit set of optimal actions)."""
    seq = sorted(set(items))
    exact = set()
    action = set()
    for (a, x), (b, y) in combinations(seq, 2):
        if x != y:
            exact.add(a ^ b)
        if not x & y:
            action.add(a ^ b)

    def visit(i, base, meet, chosen, delta):
        for j in range(i, len(seq)):
            c, z = seq[j]
            if z & meet == meet or any(not z & u for u in chosen):
                continue
            edge = delta | (c ^ base)
            if not z & meet:
                action.add(edge)
            else:
                visit(j + 1, base, z & meet, chosen + [z], edge)

    if len(seq) >= 3 and not 0 in action:
        for i, (a, x) in enumerate(seq):
            if x & (x - 1):
                visit(i + 1, a, x, [x], 0)
    return exact, action


def failures(items):
    data = defaultdict(set)
    for code, menu in items:
        data[code].add(menu)
    return [
        any(len(g) > 1 for g in data.values()),
        any(not reduce(and_, g) for g in data.values()),
    ]
