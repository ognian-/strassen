"""Rank-changing windows with fixed outside terms. Exact mod-two exclusions."""

from collections import Counter
from itertools import combinations
from math import comb

from ..geometry import basis, evaluate, matrix_rank, outer, span, unfold
from ..lift import coefficients, lift, support
from ..recovery import SHAPE, TARGET, sources
from ..search import minimum_recipes


def companions(columns, m):
    return [outer(a, b, 9) for a, b in zip(columns[(m + 1) % 3], columns[(m + 2) % 3])]


def coordinates(rows):
    """Enumerate all rank-one points in the complete host companion span.

    A row operation carries its coordinates in the original slot set.
    """
    pivots = {}
    for i, x in enumerate(rows):
        bits = 1 << i
        while x:
            j = x.bit_length()
            if j not in pivots:
                pivots[j] = x, bits
                break
            a, b = pivots[j]
            x ^= a
            bits ^= b
        if not x:
            raise ValueError("dependent companions")
    result = []
    # Enumerate 511^2 outer products using the nine row blocks.
    for y in range(1, 512):
        for x in span([y << (9 * i) for i in range(9)])[1:]:
            bits = 0
            while x and (p := pivots.get(x.bit_length())):
                x ^= p[0]
                bits ^= p[1]
            if not x:
                result.append(bits)
    if not {1 << i for i in range(len(rows))} <= set(result):
        raise ArithmeticError("missing generators")
    return sorted(result)


def inside(points, slots, axis):
    """Intersect the global catalogue with the span of a window's cut rows."""
    mask = sum(1 << j for j in slots)
    rows = [sum(1 << j for j in slots if axis[j] >> i & 1) for i in range(9)]
    pivots = sorted(basis(rows), reverse=True)
    found = []
    for p in points:
        if p & ~mask:
            continue
        x = p
        for b in pivots:
            x = min(x, x ^ b)
        if not x:
            found.append(p)
    return len(basis(found))


def windows(terms, limit=8):
    atoms = tuple(map(support, terms))
    if coefficients(SHAPE, terms) != TARGET or len(atoms) != 23:
        raise ValueError("expected exact 23-product host")
    columns = tuple(zip(*atoms))
    points = [coordinates(companions(columns, i)) for i in range(3)]
    result = {}
    for k in range(2, limit + 1):
        counts = Counter()
        examples = []
        for slots in combinations(range(len(atoms)), k):
            sizes = []
            for axis in columns:
                sizes.append(len(basis(axis[i] for i in slots)))
                if sizes[-1] == k:
                    break
            rank = max(sizes)
            if rank == k:
                counts["cut"] += 1
                continue
            m = sizes.index(rank)
            if rank == k - 1 and inside(points[m], slots, columns[m]) < rank:
                counts["tight"] += 1
                continue
            recipe = tuple(atoms[i] for i in slots)
            tensor = evaluate(SHAPE, recipe)
            cuts = unfold(SHAPE, tensor)
            if tuple(len(basis(row)) for row in cuts) != tuple(sizes):
                raise ArithmeticError("bad cut rank")
            # With one dimension of slack a hyperplane of the companion
            # basis has generators of weight at most two in that basis.
            if (
                rank == k - 2
                and len(basis(x for x in span(basis(cuts[m])) if matrix_rank(x, 9) <= 2)) < rank
            ):
                reason = "low_rank"
            else:
                if k - 1 - rank > 3:
                    raise ArithmeticError("need a larger exhaustive solver")
                short = next(minimum_recipes(SHAPE, tensor, k - 1), None)
                if short is not None:
                    goal = coefficients(SHAPE, [terms[i] for i in slots])
                    candidate = lift(SHAPE, short, goal)
                    if candidate and coefficients(SHAPE, candidate) == goal:
                        raise ArithmeticError(("shortening found", slots, candidate))
                    raise ArithmeticError(("binary solution requires investigation", slots, short))
                reason = "extension"
            counts[reason] += 1
            if len(examples) < 6:
                examples.append(dict(slots=slots, ranks=sizes, reason=reason))
        if counts.total() != comb(23, k):
            raise ArithmeticError("lost subset")
        result[k] = dict(counts=counts, examples=examples)
    return dict(companions=points, windows=result)


def hosts(cache):
    if not cache:
        raise ValueError("the verified Campaign I corpus is needed")
    for name, s in sources(cache):
        if len(s.terms) == 23:
            yield name, tuple(g.factors for g in s.terms)


def run(cache):
    return {name: windows(terms) for name, terms in hosts(cache)}
