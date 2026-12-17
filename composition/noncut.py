"""Rank exclusion away from cut bounds and a sign counterexample on a full product."""

from itertools import combinations, product
from math import gcd, prod
from random import Random

from .geometry import basis, evaluate, multiply, span, split_matrix, unfold
from .higher import audit
from .lift import coefficients, lift, support
from .marks import certificate
from .obstruction import digit, representatives
from .panels import bits
from .pascal import _readings
from .search import minimum_recipes, tight_recipes
from .second import second_error

SHAPE = (4,) * 3
TENSOR = 655565706209847159


def discover():
    rng = Random(55)
    for trial in range(224):
        recipe = tuple(tuple(rng.randrange(1, 16) for _ in SHAPE) for _ in range(5))
        t = evaluate(SHAPE, recipe)
        if min(len(basis(r)) for r in unfold(SHAPE, t)) < 4:
            continue
        target = bits(SHAPE, t)
        first = digit(SHAPE, representatives(SHAPE, recipe), target)
        if first.dual is not None or len(first.kernel) - 10 > 10:
            continue
        q, _ = second_error(SHAPE, recipe, target)
        if q.cross and not q.zeros()[0]:
            return trial, recipe, t
    raise ArithmeticError("lost example")


def catalogue():
    """Independent enumeration by all 4095 nonzero cosets on a fixed cut."""
    rows = unfold(SHAPE, TENSOR)[0]
    space = set(span(basis(rows)))
    seen = set(space)
    recipes = set()
    for x in range(1 << 16):
        if x in seen:
            continue
        extra = {x ^ y for y in space}
        seen.update(extra)
        points = {p: pair for p in space | extra if (pair := split_matrix(p, 4))}
        for chosen in combinations(sorted(points), 5):
            if len(basis(chosen)) < 5:
                continue
            coords = {v: i for i, v in enumerate(span(chosen))}
            atoms = tuple(
                sorted(
                    (sum((coords[row] >> j & 1) << i for i, row in enumerate(rows)), *points[p])
                    for j, p in enumerate(chosen)
                )
            )
            if evaluate(SHAPE, atoms) != TENSOR:
                raise ArithmeticError("invalid basis")
            recipes.add(atoms)
    return recipes


def probe(minima, target, forms=((0, 1, 1, 1), (1, 2, 0, 0), (1, 0, 1, 1))):
    """Use affine generators without gauge fixing or evaluating a second quadratic."""
    value = sum(prod(x) * t for x, t in zip(product(*forms), target, strict=True))
    if value % 8 != 4:
        raise ArithmeticError("wrong target reading")
    bounds = {}
    for recipe in minima:
        base = representatives(SHAPE, recipe)
        first = digit(SHAPE, base, target)
        if first.dual is not None or not first.verify(SHAPE, base, target):
            raise ArithmeticError("expected an affine fibre")
        origin = first.change(base, first.correction)
        columns = [origin] + [first.change(origin, h) for h in first.kernel]
        for i, atom in enumerate(recipe):
            divisors = tuple(
                gcd(4, *(sum(a * b for a, b in zip(form, row[i][axis])) for row in columns))
                for axis, form in enumerate(forms)
            )
            if prod(divisors) % 8:
                raise ArithmeticError("insufficient divisibility")
            if atom in bounds and bounds[atom] != divisors:
                raise ArithmeticError("inconsistent table")
            bounds[atom] = divisors
    return dict(forms=forms, target=value, divisors=sorted(bounds.items()))


def exclusion():
    trial, seed, t = discover()
    if t != TENSOR or list(tight_recipes(SHAPE, t, 4)):
        raise ArithmeticError("lost minimum")
    target = bits(SHAPE, t)
    minima = sorted(minimum_recipes(SHAPE, t, 5))
    if set(minima) != catalogue():
        raise ArithmeticError("independent coset enumeration differs")
    rows = []
    for recipe in minima:
        data = audit(SHAPE, recipe, target, "free")
        if not data["first"] or data["roots"]:
            raise ArithmeticError("expected first success then exclusion")
        # Independent sparse elimination on every actual mod-four lift.
        q, at = second_error(SHAPE, recipe, target)
        for word in range(1 << len(q.linear)):
            if digit(SHAPE, at(word), target, precision=2).dual is None:
                raise ArithmeticError("unexpected extension")
        rows.append(dict(recipe=recipe, **data))
    extra = (1, 8, 9)
    for tail in minimum_recipes(SHAPE, t ^ evaluate(SHAPE, [extra]), 5):
        witness = lift(SHAPE, tail + (extra,), target)
        if witness and coefficients(SHAPE, witness) == target:
            return dict(
                trial=trial,
                seed=seed,
                tensor=t,
                cuts=[len(basis(r)) for r in unfold(SHAPE, t)],
                minima=rows,
                probe=probe(minima, target),
                signed=witness,
            )
    raise ArithmeticError("lost upper witness")


def sign_triangle():
    """Split three schoolbook terms. Flip just the second summand of each split."""

    def unit(i):
        return tuple(int(k == i) for k in range(9))

    terms, changed = [], []
    for i in range(9):
        for j in range(3):
            b, c = unit(3 * (i % 3) + j), unit(3 * (i // 3) + j)
            if i < 3 and j == 0:
                d = tuple(x - y for x, y in zip(unit((i + 1) % 3), unit((i + 2) % 3)))
                terms.append((unit(i), tuple(x - y for x, y in zip(b, d)), c))
                b = d
                changed.append(len(terms))
            terms.append((unit(i), b, c))
    shape = (9,) * 3
    target = bits(shape, multiply(3))
    recipe = tuple(map(support, terms))
    if coefficients(shape, terms) != target or len(set(recipe)) != len(terms):
        raise ArithmeticError("invalid split")
    alternate = [
        (a, b, tuple(-v for v in c) if i in changed else c) for i, (a, b, c) in enumerate(terms)
    ]
    actual = coefficients(shape, alternate)
    error = {k: v - w for k, (v, w) in enumerate(zip(actual, target)) if v != w}
    if not error or any(any(x.values()) for x in _readings(error, 9)):
        raise ArithmeticError("expected a nontrivial circulation")
    return dict(
        terms=len(terms), flipped=changed, errors=error, certificate=certificate(recipe, target, 9)
    )
