"""Rank-one generators in binary quotients through dimension three."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product

from .geometry import Shape, basis, outer, span, unfold


@dataclass
class PlaneStats:
    points: int = 0
    nonempty_cosets: int = 0
    pairs_available: int = 0
    pairs_visited: int = 0
    plane_rank_tests: int = 0
    spanning_planes: int = 0
    triples_visited: int = 0
    three_space_rank_tests: int = 0
    spanning_three_spaces: int = 0
    bases: int = 0


def column_space(rows: tuple[int, ...]) -> list[int]:
    """Nonzero vectors in the active factor space of a cut."""
    columns = (sum(((row >> bit) & 1) << i for i, row in enumerate(rows))
               for bit in range(max(rows).bit_length()))
    return span(basis(columns))[1:]


def _coset(x: int, descending: list[int]) -> int:
    # Clear each pivot once in descending order. This section of the quotient
    # is linear, so the third key in a plane is exactly the XOR of the first two.
    for pivot in descending:
        x = min(x, x ^ pivot)
    return x


def plane_keys(buckets: dict[int, list[int]], need: int, stats: PlaneStats):
    """Emit every plane meeting the count bound once, including sparse planes.

    'need' is the dimension deficit after counting the rank inside W.
    Order the occupied nonzero cosets by decreasing size, breaking ties by
    their key. A spanning plane has at least two occupied nonzero cosets.
    Only its first two can generate it here. Its third may be empty.
    """
    keys = sorted((x for x in buckets if x and buckets[x]),
                  key=lambda x: (-len(buckets[x]), x))
    order = {x: i for i, x in enumerate(keys)}
    n = len(keys)
    stats.pairs_available += n * (n-1) // 2
    for i, a in enumerate(keys):
        first = len(buckets[a])
        if first * 3 < need:
            break
        for j in range(i+1, n):
            b = keys[j]
            second = len(buckets[b])
            if first + 2 * second < need:
                break
            stats.pairs_visited += 1
            c = a ^ b
            if order.get(c, n) <= j:
                continue
            if first + second + len(buckets.get(c, ())) >= need:
                yield a, b, c


def _bases(points, dimension, stats):
    def extend(start, chosen):
        if len(chosen) == dimension:
            stats.bases += 1
            yield chosen
            return
        stop = len(points) - (dimension - len(chosen)) + 1
        for i in range(start, stop):
            trial = chosen + (points[i],)
            if len(basis(trial)) == len(trial):
                yield from extend(i+1, trial)
    yield from extend(0, ())


def three_keys(buckets, need, stats):
    """Extend the plane of the first two occupied keys by the first outside it."""
    sizes = {x: len(ys) for x, ys in buckets.items() if x and ys}
    keys = sorted(sizes, key=lambda x: (-sizes[x], x))
    order = {x: i for i, x in enumerate(keys)}
    n = len(keys)
    for i, a in enumerate(keys):
        if 7*sizes[a] < need:
            break
        for j in range(i+1, n):
            b = keys[j]
            if sizes[a] + 6*sizes[b] < need:
                break
            ab = a ^ b
            if order.get(ab, n) < j:
                continue
            count = sizes[a]+sizes[b]+sizes.get(ab, 0)
            for k in range(j+1, n):
                c = keys[k]
                if count + 4*sizes[c] < need:
                    break
                if c == ab:
                    continue
                stats.triples_visited += 1
                ac, bc, abc = a ^ c, b ^ c, ab ^ c
                if min(order.get(ac, n), order.get(bc, n), order.get(abc, n)) < k:
                    continue
                outside = sizes[c]+sizes.get(ac, 0)+sizes.get(bc, 0)+sizes.get(abc, 0)
                if outside+count >= need:
                    yield a, b, ab, c, ac, bc, abc


def minimum_spaces(shape: Shape, tensor: int, budget: int, stats: PlaneStats):
    """Yield the ground sets of all first-successful companion spaces.

    The largest cut has rank r. Exhaust W and its lines before its planes.
    If no basis exists at any tested level the iterator is empty. Existence
    at a smaller level precludes interpreting larger bases as minimal.
    """
    cuts = unfold(shape, tensor)
    pivots = [basis(rows) for rows in cuts]
    mode = max(range(3), key=lambda m: len(pivots[m]))
    descending = sorted(pivots[mode], reverse=True)
    r = len(descending)
    if type(budget) is not int or budget < 0 or budget > r + 3:
        raise ValueError("budget must be nonnegative and at most three above the largest cut")
    if budget < r:
        return
    j, k = (mode+1) % 3, (mode+2) % 3
    points = {}
    buckets = {0: []}
    for v, w in product(column_space(cuts[j]), column_space(cuts[k])):
        y = outer(v, w, shape[k])
        points[y] = (v, w)
        buckets.setdefault(_coset(y, descending), []).append(y)
    stats.points += len(points)
    stats.nonempty_cosets += len(buckets)-1
    inside = buckets[0]
    d = len(basis(inside))
    if d == r:
        yield cuts[mode], mode, r, inside, points
        return
    if budget == r:
        return
    found = False
    for key, block in buckets.items():
        if key and d + len(block) >= r + 1 and len(basis(inside + block)) == r + 1:
            found = True
            yield cuts[mode], mode, r+1, inside + block, points
    if found or budget == r + 1:
        return
    for a, b, c in plane_keys(buckets, r+2-d, stats):
        # No line spanned. The first line has rank at most r, so
        # one extra point outside it can never suffice.
        if len(buckets[b]) == 1 and c not in buckets:
            continue
        candidates = inside + buckets[a] + buckets[b] + buckets.get(c, [])
        stats.plane_rank_tests += 1
        if len(basis(candidates)) != r+2:
            continue
        stats.spanning_planes += 1
        found = True
        yield cuts[mode], mode, r+2, candidates, points
    if found or budget == r+2:
        return
    for keys in three_keys(buckets, r+3-d, stats):
        candidates = inside + [y for key in keys for y in buckets.get(key, ())]
        stats.three_space_rank_tests += 1
        if len(basis(candidates)) == r+3:
            stats.spanning_three_spaces += 1
            yield cuts[mode], mode, r+3, candidates, points


def minimum_bases(shape: Shape, tensor: int, budget: int, stats: PlaneStats):
    """Enumerate independent bases of every minimum companion space."""
    for rows, mode, size, candidates, points in minimum_spaces(shape, tensor, budget, stats):
        for chosen in _bases(candidates, size, stats):
            yield rows, mode, chosen, points
