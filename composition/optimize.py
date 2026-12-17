"""Minimum-cost signed substitutions across all minimum companion spaces."""
from collections import Counter
from dataclasses import dataclass, field
from itertools import combinations
from random import Random

from brent import check_brent, matrix_multiplication_target
from exact_linalg import Z
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm

from .geometry import basis, evaluate, matrix_rank, unfold
from .lift import binary, coefficients, lift, support
from .planes import PlaneStats, minimum_spaces
from .recovery import (SHAPE, TARGET, deletion_sets, install, linear_cost,
                       linear_weight, sources)
from .search import _recover


@dataclass
class CostStats:
    spaces: PlaneStats = field(default_factory=PlaneStats)
    cuts: int = 0
    recovered: int = 0
    sign_tests: int = 0
    accepted: int = 0


def cheaper_bases(rows, candidates, points, dimension, width, ceiling, stats):
    """Enumerate all bases that could strictly improve a changing ceiling."""
    # The number of nonzero labels in a row is at least its matrix rank.
    # A missing rank-one row requires at least two summands.
    available = set(candidates)
    lower = sum(max(matrix_rank(row, width), 2 if row and row not in available else 0)
                for row in rows)
    costs = sorted((sum(x.bit_count() for x in points[y]), y) for y in candidates)
    prefix = [0]
    for cost, _ in costs:
        prefix.append(prefix[-1]+cost)

    def visit(chosen, start, weight):
        need = dimension-len(chosen)
        if not need:
            yield chosen
            return
        for i in range(start, len(costs)-need+1):
            # Even ignoring linear independence, these are the cheapest
            # remaining companions. Later indices can only cost more.
            if weight + prefix[i+need]-prefix[i] + lower >= ceiling():
                stats.cuts += 1
                break
            cost, y = costs[i]
            trial = chosen + (y,)
            if len(basis(trial)) == len(trial):
                yield from visit(trial, i+1, weight+cost)

    yield from visit((), 0, 0)


def optimize(shape, target, original, accept, stats=None):
    """Best changed support set at a binary-minimal budget, or None.

    The host predicate must depend on supports and exact local equality only.
    All sign choices on the same supports have the same independent-form cost.
    """
    stats = CostStats() if stats is None else stats
    original = tuple(sorted(original))
    t = binary(target)
    budget = len(original)
    if evaluate(shape, original) != t:
        raise ValueError("original supports do not match the binary residual")
    bound = sum(shape)*budget+1
    best = None
    appeared = False
    for rows, mode, size, candidates, points in minimum_spaces(shape, t, budget, stats.spaces):
        if size != budget:
            raise ValueError("requires a binary-minimal budget")
        appeared = True
        for chosen in cheaper_bases(rows, candidates, points, size, shape[(mode+2) % 3],
                                    lambda: bound, stats):
            recipe = _recover(rows, mode, chosen, points)
            stats.recovered += 1
            if len(recipe) != size or evaluate(shape, recipe) != t:
                raise ArithmeticError("invalid cost candidate")
            cost = linear_weight(recipe)
            if cost >= bound or recipe == original:
                continue
            stats.sign_tests += 1
            signed = lift(shape, recipe, target)
            if signed is not None and accept(signed):
                stats.accepted += 1
                bound, best = cost, signed
    if not appeared:
        raise ArithmeticError("lost known binary solution")
    return best


def _install(host, slots, signed):
    consumed = tuple((i, host[i]) for i in slots)
    keep = frozenset(range(len(host))).difference(slots)
    result = install(host, consumed, signed, keep)
    if coefficients(SHAPE, result) != TARGET:
        raise ArithmeticError("host replay failed")
    return result


def best_edit(host, slots, stats=None):
    """Install a cheapest changed recipe, even if the original is cheaper."""
    keep = frozenset(range(len(host))).difference(slots)
    kept = {support(host[i]) for i in keep}
    partial = coefficients(SHAPE, (host[i] for i in keep))
    target = tuple(a-b for a, b in zip(TARGET, partial))
    original = tuple(support(host[i]) for i in slots)

    def allowed(signed):
        if any(support(term) in kept for term in signed):
            return False
        _install(host, slots, signed)
        return True

    signed = optimize(SHAPE, target, original, allowed, stats)
    if signed is None:
        return None
    return _install(host, slots, signed)


def checked_scheme(scheme, host):
    target = matrix_multiplication_target(MatrixFormat(3, 3, 3), Z)
    result = Decomposition(scheme.space, tuple(RankOneTerm(scheme.space, g) for g in host))
    if not check_brent(result, target).valid:
        raise ArithmeticError("independent Brent check failed")
    return result


def eligible(host, windows):
    cuts = [unfold(SHAPE, binary(coefficients(SHAPE, [term]))) for term in host]
    for slots in windows:
        # An excessive rank in the first unfolding excludes most six-subsets.
        maximum = 0
        for mode in range(3):
            rows = [0]*SHAPE[mode]
            for i in slots:
                for j, v in enumerate(cuts[i][mode]):
                    rows[j] ^= v
            maximum = max(maximum, len(basis(rows)))
            if maximum > len(slots)-2:
                break
        else:
            if maximum == len(slots)-2:
                yield slots


def cyclic_windows(n):
    for k in range(6, 11):
        yield from deletion_sets(n, k)


def panel(scheme, windows):
    host = tuple(term.factors for term in scheme.terms)
    before = linear_cost(checked_scheme(scheme, host))
    stats, counts = CostStats(), Counter()
    best, edits = None, []
    for slots in eligible(host, windows):
        counts["windows"] += 1
        changed = best_edit(host, slots, stats)
        if changed is None:
            continue
        after = linear_cost(checked_scheme(scheme, changed))
        saved = before-after
        counts["cheaper" if saved > 0 else "tie" if saved == 0 else "dearer"] += 1
        edits.append(dict(slots=slots, saved=saved))
        if best is None or saved > best["saved"]:
            best = dict(slots=slots, saved=saved, after=after,
                        replacement=[changed[i] for i in slots])
    return dict(before=before, counts=counts, best=best, edits=edits, stats=stats)


def selected_windows(host, draws=5000, limit=12):
    """Prioritize large gaps above the three slice-rank lower bounds."""
    rng = Random(3)
    sample = {tuple(sorted(rng.sample(range(len(host)), rng.randrange(6, 10))))
              for _ in range(draws)}
    scores = []
    for slots in eligible(host, sorted(sample)):
        old = [host[i] for i in slots]
        tensor = binary(coefficients(SHAPE, old))
        lower = sum(matrix_rank(x, 9) for cut in unfold(SHAPE, tensor) for x in cut)
        gap = linear_weight(map(support, old))-lower
        scores.append((gap, slots))
    return [slots for _, slots in sorted(scores, reverse=True)[:limit]]


def edits(cache=None):
    results = {}
    for name, scheme in sources(cache):
        host = tuple(g.factors for g in scheme.terms)
        n = len(host)
        results[name] = dict(cyclic=panel(scheme, cyclic_windows(n)),
                             selected=panel(scheme, selected_windows(host)),
                             six=panel(scheme, combinations(range(n), 6)))
    return results
