"""Exact binary residual search with constructive closure through two extra dimensions."""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations, product
from typing import Iterable, Iterator

from .geometry import (Atom, Recipe, Shape, atom_mask, basis, evaluate, outer,
                       profile, span, split_matrix, unfold)
from .planes import PlaneStats, column_space, minimum_bases


@dataclass
class Stats:
    nodes: int = 0
    bounds: int = 0
    span_tests: int = 0
    candidates: int = 0
    planes: PlaneStats = field(default_factory=PlaneStats)


def _rank_one_basis(space: list[int], width: int, *, all_bases: bool):
    points = {w: pair for w in space if (pair := split_matrix(w, width))}
    dimension = len(space).bit_length() - 1
    if len(basis(points)) != dimension:
        return
    if all_bases:
        for chosen in combinations(points, dimension):
            if len(basis(chosen)) == dimension:
                yield chosen, points
    else:
        chosen = []
        for point in points:
            if len(basis(chosen + [point])) > len(chosen):
                chosen.append(point)
        yield chosen, points


def _recover(rows, mode, chosen, points) -> Recipe:
    coordinates = {value: mask for mask, value in enumerate(span(chosen))}
    labels = [coordinates[x] for x in rows]
    terms = []
    for j, matrix in enumerate(chosen):
        a = sum(((label >> j) & 1) << i for i, label in enumerate(labels))
        if a:
            rotated = (a, *points[matrix])
            terms.append(rotated[-mode:] + rotated[:-mode])
    return tuple(sorted(terms))


def tight_recipes(shape: Shape, tensor: int, k: int) -> Iterator[Recipe]:
    """All unordered completions when some unfolding already has rank k."""
    cuts = unfold(shape, tensor)
    pivots = [basis(rows) for rows in cuts]
    mode = max(range(3), key=lambda m: len(pivots[m]))
    if len(pivots[mode]) != k:
        raise ValueError("a tight maximum unfolding rank is required")
    space = span(pivots[mode])
    for chosen, points in _rank_one_basis(space, shape[(mode+2) % 3], all_bases=True):
        yield _recover(cuts[mode], mode, chosen, points)


def _one_extra(shape: Shape, tensor: int, mode: int, *, all_bases: bool) -> Iterator[Recipe]:
    """Project to active factor spaces before extending the row space."""
    cuts = unfold(shape, tensor)
    rows = cuts[mode]
    w = span(basis(rows))
    j, l = (mode+1) % 3, (mode+2) % 3
    width = shape[l]
    for chosen, points in _rank_one_basis(w, width, all_bases=all_bases):
        yield _recover(rows, mode, chosen, points)

    # Each nontrivial coset that can work must contain enough rank-one
    # points to complete a basis. Group them before testing the extensions.
    inside = len(basis(x for x in w if split_matrix(x, width)))
    needed = len(w).bit_length() - inside
    counts = {}
    for u, v in product(column_space(cuts[j]), column_space(cuts[l])):
        y = outer(u, v, width)
        key = min(y ^ x for x in w)
        if key:
            counts[key] = counts.get(key, 0) + 1
    for key, count in counts.items():
        if count >= needed:
            extension = w + [key ^ x for x in w]
            for chosen, points in _rank_one_basis(extension, width, all_bases=all_bases):
                yield _recover(rows, mode, chosen, points)


def minimum_recipes(shape: Shape, tensor: int, budget: int,
                    stats: PlaneStats | None = None) -> Iterator[Recipe]:
    """All unordered binary minima when budget is at most max cut rank + 2.

    No solutions means none within budget. A minimum presentation has
    independent companion matrices on every cut. This enumeration is
    unrestricted and does not by itself settle larger restricted budgets.
    """
    stats = PlaneStats() if stats is None else stats
    for rows, mode, chosen, points in minimum_bases(shape, tensor, budget, stats):
        result = _recover(rows, mode, chosen, points)
        if len(result) != len(chosen) or evaluate(shape, result) != tensor:
            raise ArithmeticError("invalid minimum basis reconstruction")
        yield result


def lower_bound_recipes(shape: Shape, tensor: int) -> Iterator[Recipe]:
    """All recipes attaining the profile bound through two extra dimensions.

    Minimality makes the companion matrices independent on every cut,
    hence the factors of every minimum decomposition lie in the active
    spaces. Enumeration at a loose budget would not have this guarantee.
    """
    p = profile(shape, tensor)
    rank = max(p.ranks)
    if p.lower == rank:
        yield from tight_recipes(shape, tensor, rank)
    elif p.lower == rank+1:
        yield from _one_extra(shape, tensor, p.ranks.index(rank), all_bases=True)
    else:
        yield from minimum_recipes(shape, tensor, p.lower)


def complete(shape: Shape, tensor: int, budget: int, *, cap: int | None = None,
             dictionary: Iterable[Atom] | None = None, stats: Stats | None = None,
             steering: str = "mass", max_slack: int = 2) -> Recipe | None:
    """Decide membership in sums of at most budget atoms. None means exclusion.

    A dictionary restricts whole triples. A cap bounds each individual support.
    At positive slack a rejected unrestricted recipe never excludes other lifts.
    Search is exponential. Use small formats or short residuals.
    """
    if type(budget) is not int or budget < 0:
        raise ValueError("invalid budget")
    if cap is not None and (type(cap) is not int or cap < 1):
        raise ValueError("invalid support bound")
    if type(max_slack) is not int or max_slack not in (1, 2):
        raise ValueError("max_slack must be 1 or 2")
    if steering not in ("mass", "moments", "weight"):
        raise ValueError("unknown steering rule")
    stats = Stats() if stats is None else stats
    allowed = None if dictionary is None else frozenset(dictionary)
    if allowed is not None:
        for atom in allowed:
            atom_mask(shape, atom)

    def legal(g):
        return ((cap is None or all(v.bit_count() <= cap for v in g))
                and (allowed is None or g in allowed))

    def candidates(t):
        if allowed is not None:
            stream = sorted(allowed)
        elif cap is None:
            stream = product(*map(column_space, unfold(shape, t)))
        else:
            stream = product(*(tuple(x for x in range(1, 1 << d)
                                     if x.bit_count() <= cap) for d in shape))
        for g in stream:
            if legal(g):
                yield g

    def visit(t, k, p):
        stats.nodes += 1
        if not t:
            return ()
        if p.lower > k:
            stats.bounds += 1
            return None
        r = max(p.ranks)
        if r == k:
            stats.span_tests += 1
            return next((s for s in tight_recipes(shape, t, k) if all(map(legal, s))), None)
        if k == r+1:
            stats.span_tests += 1
            solution = next(_one_extra(shape, t, p.ranks.index(r), all_bases=False), None)
            if solution is None or all(map(legal, solution)):
                return solution
            # A dependent set of k allowed rows may sum to a tight r-space.
            # Even enumerating its bases would not cover these witnesses.

        if k == r+2 and max_slack == 2:
            stats.span_tests += 1
            recipes = minimum_recipes(shape, t, k, stats.planes)
            first = next(recipes, None)
            if first is None or all(map(legal, first)):
                return first
            if len(first) == k:
                # The budget is minimal, hence the basis list is complete.
                return next((s for s in recipes if all(map(legal, s))), None)
            # A restricted answer can require more than the unrestricted
            # minimum. Keep the ordinary fallback for this case.

        choices = []
        pivot = t & -t
        for atom in candidates(t):
            mask = atom_mask(shape, atom)
            # In a restricted search some summand must hit this cell.
            if (allowed is not None or cap is not None) and not (pivot & mask):
                continue
            stats.candidates += 1
            child = t ^ mask
            q = profile(shape, child)
            if q.lower > k-1:
                stats.bounds += 1
                continue
            if steering == "weight":
                score = (child.bit_count(),)
            else:
                score = (sum(q.moment()),)
                if steering == "moments":
                    score += (sum(q.moment(2)),)
            choices.append((score, atom, child, q))
        for _, atom, child, q in sorted(choices):
            rest = visit(child, k-1, q)
            if rest is not None:
                return (atom,) + rest
        return None

    result = visit(tensor, budget, profile(shape, tensor))
    if result is not None and (len(result) > budget or not all(map(legal, result))
                               or evaluate(shape, result) != tensor):
        raise ArithmeticError("invalid reconstructed completion")
    return result


def minimum(shape: Shape, tensor: int, *, steering: str = "mass",
            max_slack: int = 2) -> tuple[Recipe, dict[int, Stats]]:
    """Iterative deepening, using singleton terms for the upper bound."""
    trace = {}
    for k in range(profile(shape, tensor).lower, tensor.bit_count()+1):
        trace[k] = Stats()
        result = complete(shape, tensor, k, stats=trace[k], steering=steering, max_slack=max_slack)
        if result is not None:
            return result, trace
    raise ArithmeticError("singleton upper bound failed")
