"""Blind deletion tests on checked 3x3 matrix products. No network access."""
from __future__ import annotations

from collections import Counter
from itertools import chain, combinations

from brent import check_brent, matrix_multiplication_target
from exact_linalg import Z
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm

from .geometry import basis, multiply, unfold
from .lift import Signed, Vector, binary, coefficients, lift, support
from .search import complete, tight_recipes

SHAPE = (9, 9, 9)
_MASK = multiply(3)
TARGET = tuple((_MASK >> i) & 1 for i in range(729))


def recover(residual: Vector, budget: int) -> tuple[tuple[Signed, ...] | None, str]:
    """Accept only the residual and slot count. Exhaust all tight bases for a lift."""
    tensor = binary(residual)
    rank = max(len(basis(rows)) for rows in unfold(SHAPE, tensor))
    if rank == budget:
        for i, recipe in enumerate(tight_recipes(SHAPE, tensor, budget)):
            result = lift(SHAPE, recipe, residual)
            if result is not None:
                return result, "alternate_basis" if i else "first_basis"
        return None, "no_tight_lift"
    # Outside tightness we test one binary solution. A failed signing does
    # not exclude signed realizations on different or repeated supports.
    recipe = complete(SHAPE, tensor, budget)
    if recipe is None:
        return None, "binary_impossible"
    result = lift(SHAPE, recipe, residual)
    return result, "slack_lift" if result is not None else "slack_unresolved"


def deletion_sets(n: int, k: int):
    if k <= 3:
        yield from combinations(range(n), k)
    else:
        for i in range(n):
            yield tuple((i+j) % n for j in range(k))


def deletion_panel(scheme: Decomposition, sizes=(1, 2, 3, 5)) -> dict:
    target = matrix_multiplication_target(MatrixFormat(3, 3, 3), Z)
    if not check_brent(scheme, target).valid:
        raise ValueError("invalid input presentation")
    source = tuple(term.factors for term in scheme.terms)
    # Use the known terms only on the experimenter's side of the blind test.
    by_slot = [coefficients(SHAPE, [term]) for term in source]
    sparse = [tuple((i, x) for i, x in enumerate(v) if x) for v in by_slot]
    result = {}
    for k in sizes:
        if not 1 <= k <= len(source):
            raise ValueError("invalid deletion size")
        counts = Counter()
        for omitted in deletion_sets(len(source), k):
            counts["trials"] += 1
            keep = tuple(i for i in range(len(source)) if i not in omitted)
            remaining = list(TARGET)
            for i in keep:
                for pos, x in sparse[i]:
                    remaining[pos] -= x
            residual = tuple(remaining)
            recovered, status = recover(residual, k)
            counts[status] += 1
            if recovered is None:
                continue
            if len(recovered) > k or coefficients(SHAPE, recovered) != residual:
                raise ArithmeticError("repaired product fails exact integer replay")
            counts["signed"] += 1
            if Counter(map(support, recovered)) == Counter(support(source[i]) for i in omitted):
                counts["same_supports"] += 1
            if all(x.bit_count() <= 2 for t in recovered for x in support(t)):
                counts["cap_two_repair"] += 1
            if counts["signed"] == 1:
                repaired = Decomposition(scheme.space, tuple(chain(
                    (scheme.terms[i] for i in keep),
                    (RankOneTerm(scheme.space, term) for term in recovered),
                )))
                if not check_brent(repaired, target).valid:
                    raise ArithmeticError("independent Brent check failed")
        result[str(k)] = dict(counts)
    return result


def sources(cache=None):
    from plan6_fixtures import block26_u3_fixture
    yield "block26", block26_u3_fixture().decomposition
    if cache is not None:
        from n3_corpus import CANONICAL_ENTRY_ORDER, import_cached_scheme
        for name in CANONICAL_ENTRY_ORDER:
            yield name, import_cached_scheme(name, cache).decomposition


def install(host: tuple[Signed, ...], consumed: tuple[tuple[int, Signed], ...],
            replacements: tuple[Signed, ...], protected: frozenset[int]) -> tuple[Signed, ...]:
    """One simultaneous, slot-preserving substitution in an ordinary product.

    Each slot has a single owner and all retained slots stay in place. There
    is no borrowing of signed occurrences across slots or regeneration of
    protected inputs. Plan 29 networks require the additional checks in hosts.
    """
    slots = [slot for slot, term in consumed]
    if len(set(slots)) != len(slots) or len(slots) != len(replacements):
        raise ValueError("repeated owner or slot count changed")
    result = list(host)
    for (slot, expected), new in zip(consumed, replacements):
        if type(slot) is not int or not 0 <= slot < len(host) or slot in protected:
            raise ValueError("unavailable or protected slot")
        if host[slot] != expected:
            raise ValueError("wrong signed occurrence")
        result[slot] = new
    if coefficients(SHAPE, (term for _, term in consumed)) != coefficients(SHAPE, replacements):
        raise ValueError("substitution changes coefficients")
    if len(set(map(support, result))) != len(result):
        raise ValueError("support collision")
    return tuple(result)


def linear_weight(recipe):
    return sum(mask.bit_count() for atom in recipe for mask in atom)


def substitutions(scheme: Decomposition) -> tuple[dict, Decomposition]:
    """Search every tight 2/3-slot basis for a cheaper local presentation."""
    source = tuple(term.factors for term in scheme.terms)
    if coefficients(SHAPE, source) != TARGET:
        raise ValueError("input fails Brent")
    counts = Counter()
    best = None
    next_scheme = scheme
    for k in (2, 3):
        for slots in deletion_sets(len(source), k):
            counts["windows"] += 1
            old = tuple(source[i] for i in slots)
            residual = coefficients(SHAPE, old)
            tensor = binary(residual)
            if max(len(basis(rows)) for rows in unfold(SHAPE, tensor)) != k:
                counts["not_tight"] += 1
                continue
            original = tuple(sorted(map(support, old)))
            alternative = improvement = False
            for recipe in tight_recipes(SHAPE, tensor, k):
                if recipe == original:
                    continue
                counts["other_bases"] += 1
                proposal = lift(SHAPE, recipe, residual)
                if proposal is None:
                    counts["unsigned_only"] += 1
                    continue
                if set(recipe) & {support(t) for i, t in enumerate(source) if i not in slots}:
                    counts["collisions"] += 1
                    continue
                repaired = install(source, tuple(zip(slots, old)), proposal,
                                   frozenset(range(len(source))).difference(slots))
                if coefficients(SHAPE, repaired) != TARGET:
                    raise ArithmeticError("substituted host fails Brent")
                counts["accepted"] += 1
                alternative = True
                saved = linear_weight(original) - linear_weight(recipe)
                if saved > 0:
                    improvement = True
                    if best is None or saved > best["saved"]:
                        best = dict(slots=slots, saved=saved)
                        next_scheme = Decomposition(scheme.space, tuple(
                            RankOneTerm(scheme.space, t) for t in repaired
                        ))
            counts["changeable_windows"] += int(alternative)
            counts["improvable_windows"] += int(improvement)
    target = matrix_multiplication_target(MatrixFormat(3, 3, 3), Z)
    if not check_brent(next_scheme, target).valid:
        raise ArithmeticError("selected substitution fails independent Brent replay")
    return dict(counts, best=best), next_scheme


def linear_cost(scheme: Decomposition) -> int:
    """No sharing. A length-n form costs n-1 additions, unary signs are free."""
    return linear_weight(support(t.factors) for t in scheme.terms) - 2*len(scheme.terms) - 9


def descend(scheme: Decomposition) -> list[dict]:
    steps = []
    while True:
        evidence, next_scheme = substitutions(scheme)
        before, after = linear_cost(scheme), linear_cost(next_scheme)
        if before - after != (evidence["best"] or {}).get("saved", 0):
            raise ArithmeticError("local cost change disagrees with global cost")
        steps.append(dict(before=before, after=after, **evidence))
        if before == after:
            return steps
        scheme = next_scheme
