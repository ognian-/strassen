"""Matched binary decisions and blind signed repairs for the plane search."""
from collections import Counter
from dataclasses import asdict
from itertools import product
from math import prod

from brent import check_brent, matrix_multiplication_target, strassen_decomposition
from exact_linalg import Z
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm

from .geometry import atom_mask, basis, multiply, unfold
from .lift import binary, coefficients, lift, support
from .obstruction import compare
from .recovery import SHAPE, TARGET, deletion_sets, install, sources
from .search import PlaneStats, Stats, complete, minimum_recipes


def bits(shape, tensor):
    return tuple((tensor >> i) & 1 for i in range(prod(shape)))


def cut_rank(shape, tensor):
    return max(len(basis(rows)) for rows in unfold(shape, tensor))


def matched():
    """Compare on fixed instances, without supplying any remaining summands."""
    shape = (4,)*3
    target = multiply(2)
    # Freeze the host independently of the order of the new search.
    host = complete(shape, target, 7, max_slack=1)
    signed = lift(shape, host, bits(shape, target))
    if signed is None:
        raise ArithmeticError("unsigned host")
    cases = {"product": target}
    for i, term in enumerate(signed):
        residual = target ^ binary(coefficients(shape, [term]))
        cases[f"hole_{i}"] = residual
        cases[f"toggle_{i}"] = residual ^ (1 << (9*i))
    report = {}
    for name, t in cases.items():
        budget = 6
        if cut_rank(shape, t) != budget-2:
            raise ArithmeticError("wrong matched budget")
        row = {}
        for slack in (1, 2):
            stats = Stats()
            answer = complete(shape, t, budget, stats=stats, max_slack=slack)
            row[slack] = dict(found=answer is not None, **asdict(stats))
        if row[1]["found"] != row[2]["found"]:
            raise ArithmeticError("disagreement on binary decision")
        report[name] = row
    return report


def matrix():
    """Recover every seven-product recipe from its possible first terms."""
    from finite_normal_form import FORMAT_222, GF2, declared_orbit_rows

    shape = (4,)*3
    t = multiply(2)
    if complete(shape, t, 6) is not None:
        raise ArithmeticError("unexpected short product")
    counts, recipes, stats = Counter(), Counter(), PlaneStats()
    for g in product(range(1, 16), repeat=3):
        residual = t ^ atom_mask(shape, g)
        size = 0
        for rest in minimum_recipes(shape, residual, 6, stats):
            recipes[tuple(sorted((g,)+rest))] += 1
            size += 1
        counts[size] += 1
    known = declared_orbit_rows(strassen_decomposition(GF2), FORMAT_222)
    if set(recipes) != set(known) or set(recipes.values()) != {7}:
        raise ArithmeticError("plane search disagrees with the Strassen orbit")
    goal = bits(shape, t)
    ranks = Counter()
    for recipe in recipes:
        full, fixed = compare(shape, recipe, goal)
        if (lift(shape, recipe, goal) is None or full.dual or fixed.dual):
            raise ArithmeticError("matrix lift failed")
        ranks[f"{full.ranks[0]}/{fixed.ranks[0]}"] += 1
    return dict(first_terms_by_completions=counts, signed=len(recipes),
                jacobian_ranks=ranks, search=asdict(stats))


def repair(residual, k, stats):
    """No access to the host, original budget witness, or deletion indices."""
    for recipe in minimum_recipes(SHAPE, binary(residual), k, stats):
        signed = lift(SHAPE, recipe, residual)
        if signed is not None:
            return signed
    return None


def deep(cache=None):
    target = matrix_multiplication_target(MatrixFormat(3, 3, 3), Z)
    report = {}
    for name, scheme in sources(cache):
        if not check_brent(scheme, target).valid:
            raise ValueError("invalid input presentation")
        host = tuple(term.factors for term in scheme.terms)
        counts, stats = Counter(), PlaneStats()
        for k in range(6, 11):
            for slots in deletion_sets(len(host), k):
                counts["windows"] += 1
                keep = frozenset(range(len(host))).difference(slots)
                partial = coefficients(SHAPE, (host[i] for i in keep))
                residual = tuple(x-y for x, y in zip(TARGET, partial))
                if cut_rank(SHAPE, binary(residual)) != k-2:
                    continue
                counts[f"size_{k}"] += 1
                answer = repair(residual, k, stats)
                if answer is None or len(answer) != k:
                    raise ArithmeticError("missing full-size signed repair")
                consumed = tuple((i, host[i]) for i in slots)
                result = install(host, consumed, answer, keep)
                if coefficients(SHAPE, result) != TARGET:
                    raise ArithmeticError("repair changed the product")
                counts["installed"] += 1
                if {support(x) for x in answer} != {support(host[i]) for i in slots}:
                    counts["different"] += 1
                if counts["installed"] == 1:
                    replaced = Decomposition(scheme.space, tuple(
                        RankOneTerm(scheme.space, t) for t in result))
                    if not check_brent(replaced, target).valid:
                        raise ArithmeticError("independent Brent check failed")
        report[name] = dict(counts=counts, search=asdict(stats))
    return report
