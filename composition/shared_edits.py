"""Reprice Campaign III windows and search again with sharing."""
from collections import Counter
from itertools import combinations

from .cycles import graphs, transport
from .geometry import indices, span
from .lift import binary, coefficients, support
from .obstruction import _eliminate, digit, representatives
from .optimize import (_install, best_edit, checked_scheme, cyclic_windows,
                       eligible, selected_windows)
from .planes import PlaneStats, minimum_spaces
from .recovery import SHAPE, TARGET, linear_cost, sources
from .shared import compile_host, interval


def signings(shape, recipe, target):
    """All normalized integral signs. Mod four first, then full replay."""
    base = representatives(shape, recipe)
    system = digit(shape, base, target, fixed=True)
    if system.dual is not None:
        return
    free = [j for j, (term, leg, i) in enumerate(system.slots)
            if leg == 2 or i != next(indices(recipe[term][leg]))]
    kernel, _, origin, _ = _eliminate([system.columns[j] for j in free], system.rhs, 2)
    if origin is None:
        raise ArithmeticError("lost a unit gauge")

    def pack(row):
        return sum(1 << free[j] for j in row)

    for word in span(map(pack, kernel)):
        signed = system.change(base, dict.fromkeys(indices(pack(origin) ^ word), -1))
        if coefficients(shape, signed) == target:
            yield signed


def _charge(axis, x):
    # The three axes have disjoint namespaces, including the transposed output.
    return 0 if x.bit_count() < 2 else 1 << (512*axis + x)


def _cost_set(recipe):
    mask = 0
    for term in recipe:
        for i, x in enumerate(term):
            mask |= _charge(i, x)
    return mask


def competitive(rows, mode, size, candidates, points, paid, ceiling):
    """Independent bases requiring fewer than ceiling() distinct nonunit forms.

    The columns are companions. Each equation has a column mask and a
    vector-valued RHS (all slices simultaneously). Branch on the first
    selected nonzero entry of a pivot row, then eliminate that column.
    """
    pairs = [points[x] for x in candidates]
    charges = [_charge((mode+1) % 3, x) | _charge((mode+2) % 3, y) for x, y in pairs]
    pivots = {}
    for j in range(max(candidates).bit_length()):
        mask = sum(((x >> j) & 1) << i for i, x in enumerate(candidates))
        label = sum(((x >> j) & 1) << i for i, x in enumerate(rows))
        while mask:
            i = mask.bit_length()
            if i not in pivots:
                pivots[i] = mask, label
                break
            c, b = pivots[i]
            mask ^= c
            label ^= b
        if not mask and label:
            raise ArithmeticError("inconsistent span")
    if len(pivots) != size:
        raise ArithmeticError("wrong companion dimension")
    history = []

    def visit(equations, cost):
        if not equations:
            labels = {}
            for bit, mask, label in reversed(history):
                for b, value in labels.items():
                    if b & mask:
                        label ^= value
                if not label:
                    raise ArithmeticError("nonminimum basis")
                labels[bit] = label
                cost |= _charge(mode, label)
                if cost.bit_count() >= ceiling():
                    return
            result = []
            for bit, label in labels.items():
                term = (label, *pairs[bit.bit_length()-1])
                result.append(term[-mode:]+term[:-mode])
            yield tuple(sorted(result))
            return
        pivot = min(equations, key=lambda eq: eq[0].bit_count())
        options, rhs = pivot
        excluded = 0
        while options:
            bit = options & -options
            next_cost = cost | charges[bit.bit_length()-1]
            if next_cost.bit_count() < ceiling():
                remaining = []
                for eq in equations:
                    if eq is pivot:
                        continue
                    mask, label = eq
                    mask &= ~excluded
                    if mask & bit:
                        mask ^= options
                        label ^= rhs
                    if not mask:
                        break
                    remaining.append((mask, label))
                else:
                    history.append((bit, options, rhs))
                    yield from visit(remaining, next_cost)
                    history.pop()
            options ^= bit
            excluded |= bit

    yield from visit(list(pivots.values()), paid)


def price(scheme, host):
    """Both costs concern the entire, independently verified host."""
    independent = linear_cost(checked_scheme(scheme, host))
    stages = compile_host(host)
    lo, hi = interval(stages)
    return dict(independent=independent, lower=lo, upper=hi)


def window(scheme, host, slots):
    incumbent = best_edit(host, slots)
    if incumbent is None:
        # The independent solver only sets a finite incumbent after success.
        return None
    old = best = price(scheme, incumbent)
    winner = incumbent
    lower = old["lower"]
    original = tuple(sorted(support(host[i]) for i in slots))
    kept = {support(g) for i, g in enumerate(host) if i not in slots}
    paid = _cost_set(kept)
    target = coefficients(SHAPE, [host[i] for i in slots])
    stats = Counter()
    offset = len(host)-9
    for rows, mode, size, candidates, points in minimum_spaces(
            SHAPE, binary(target), len(slots), PlaneStats()):
        if size != len(slots):
            raise ArithmeticError("minimum budget required")
        for recipe in competitive(rows, mode, size, candidates, points, paid,
                                  lambda: best["upper"]-offset):
            if recipe == original or kept.intersection(recipe):
                continue
            stats["competitive"] += 1
            for signed in signings(SHAPE, recipe, target):
                stats["signed"] += 1
                trial = _install(host, slots, signed)
                proposal = price(scheme, trial)
                lower = min(lower, proposal["lower"])
                if proposal["upper"] < best["upper"]:
                    best = proposal
                    winner = trial
    replacement = tuple(winner[i] for i in slots)
    if any(winner[i] != g for i, g in enumerate(host) if i not in slots):
        raise ArithmeticError("retained signed interface changed")
    local = transport(graphs(SHAPE, original, target),
                      graphs(SHAPE, map(support, replacement), target))
    whole = transport(graphs(SHAPE, map(support, host), TARGET),
                      graphs(SHAPE, map(support, winner), TARGET))
    # Any union contains the original graphs. Equality attains the mark
    # lower bound for every nonnegative surcharge per independent chord.
    marks = sum(len(m["union"]) for m in whole)
    minimum_marks = sum(len(m["before"]["chords"]) for m in whole)
    return dict(slots=slots, prior=old, optimum=best | dict(lower=lower), stats=stats,
                replacement=replacement, local=local, whole=whole,
                marks=(minimum_marks, marks))


def panels(cache=None):
    results = {}
    for name, scheme in sources(cache):
        host = tuple(g.factors for g in scheme.terms)
        n = len(host)
        base = price(scheme, host)
        row = dict(base=base, circuits=compile_host(host))
        for key, windows in (("cyclic", cyclic_windows(n)), ("selected", selected_windows(host)),
                             ("six", combinations(range(n), 6))):
            counts, edits = Counter(), []
            for slots in eligible(host, windows):
                counts["windows"] += 1
                w = window(scheme, host, slots)
                if w is None:
                    counts["unique"] += 1
                    continue
                edits.append(w)
                before, after = w["prior"], w["optimum"]
                if before["lower"] > after["upper"]:
                    counts["reranked"] += 1
                if after["lower"] == after["upper"] == base["lower"] == base["upper"]:
                    counts["tie"] += 1
                elif after["lower"] > base["upper"]:
                    counts["dearer"] += 1
                elif after["upper"] < base["lower"]:
                    counts["cheaper"] += 1
                    changed = _install(host, slots, w["replacement"])
                    w["circuits"] = compile_host(changed)
                else:
                    counts["unresolved"] += 1
            row[key] = dict(counts=counts, edits=edits)
        results[name] = row
    return results
