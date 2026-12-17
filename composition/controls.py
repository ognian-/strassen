"""Finite arithmetic controls, including the three signed exceptions."""
from fractions import Fraction
from itertools import product

from brent import strassen_decomposition

from . import witt
from .geometry import multiply, operation, unfold
from .lift import lift, support
from .obstruction import compare, digit, replay, representatives, witt_error
from .panels import bits
from .search import minimum_recipes

THREE = (3, 3, 3)


def _reduce3(x, pivots):
    for i, row in pivots.items():
        if x[i]:
            x = tuple((a-x[i]*b) % 3 for a, b in zip(x, row))
    return x


def _normalize3(x):
    first = next((v for v in x if v), 1)
    return tuple(first*v % 3 for v in x)  # 2 is its own inverse


def _span3(rows):
    pivots = {}
    for row in rows:
        v = _normalize3(_reduce3(row, pivots))
        if any(v):
            pivots[v.index(1)] = v
    return pivots


def ternary_cut(t, shape=THREE, mode=0):
    """Projective rank-one points inside W and on each quotient line over F_3."""
    rows = unfold(shape, t)[mode]
    a, b = shape[(mode+1) % 3], shape[(mode+2) % 3]
    space = _span3(bits((1, a, b), row) for row in rows)

    def vectors(d):
        return [v for v in product(range(3), repeat=d) if any(v) and v == _normalize3(v)]

    groups = {}
    for u, v in product(vectors(a), vectors(b)):
        point = tuple(i*j % 3 for i in u for j in v)
        key = _normalize3(_reduce3(point, space))
        groups.setdefault(key, []).append(point)
    inside = groups.pop((0,)*(a*b), [])
    return dict(cut=len(space), inside=len(_span3(inside)), lines=len(groups),
                best_line=max((len(_span3(inside + g)) for g in groups.values()), default=0))


def cyclic_four():
    """Products at 1 and in Z[X]/(X²+X+1), followed by projection."""
    one = (1, 1, 1)
    a, b, ab = (1, 0, -1), (0, 1, -1), (1, 1, -2)
    q = Fraction(1, 3)
    return ((one, one, (q, q, q)), (a, a, (1, -1, 0)),
            (b, b, (0, -1, 1)), (ab, ab, (-q, 2*q, -q)))


def middle_four():
    """A four-product identity containing an even, nonzero output entry."""
    return tuple((v, v, w) for v, w in (
        ((0, 1, 0), (-1, 2, -1)), ((1, 1, 0), (0, -1, 1)),
        ((0, 1, 1), (1, -1, 0)), ((1, 1, 1), (0, 1, 0))))


def cyclic_tower():
    t = operation(THREE, lambda i, j: (i+j) % 3)
    target = bits(THREE, t)
    formula = cyclic_four()
    if replay(THREE, formula) != target:
        raise ArithmeticError("incorrect cyclic formula")
    previous = None
    for s in range(1, 9):
        modulus = 2**s

        def reduce_entry(x):
            return x.numerator * pow(x.denominator, -1, modulus) % modulus

        reduced = tuple(tuple(tuple(map(reduce_entry, v)) for v in g) for g in formula)
        if any((x-y) % modulus for x, y in zip(replay(THREE, reduced), target)):
            raise ArithmeticError("incorrect cyclic reduction")
        if previous is not None:
            base = digit(THREE, previous, target, precision=s-1)
            h = {}
            for index, (i, m, j) in enumerate(base.slots):
                diff = reduced[i][m][j]-previous[i][m][j]
                if diff:
                    if diff != base.step:
                        raise ArithmeticError("incompatible precision")
                    h[index] = 1
            if base.image(h) != base.rhs:
                raise ArithmeticError("tower failed the linearized equation")
        previous = reduced
    minima = list(minimum_recipes(THREE, t, 4))
    if len(minima) != 3:
        raise ArithmeticError("incorrect number of cyclic bases")
    binary = tuple(tuple(tuple(x % 2 for x in v) for v in g) for g in previous)
    shifts = set()
    for _ in range(3):
        shifts.add(tuple(sorted(map(support, binary))))
        binary = tuple((a[1:]+a[:1], b, c[1:]+c[:1]) for a, b, c in binary)
    if shifts != set(minima):
        raise ArithmeticError("cyclic shifts missed a basis")
    return [presentation(THREE, t, recipe) for recipe in minima]


def presentation(shape, t, recipe):
    target = bits(shape, t)
    terms = representatives(shape, recipe)
    report = dict(recipe=recipe, signed=lift(shape, recipe, target) is not None)
    for fixed, result in enumerate(compare(shape, recipe, target)):
        # Change only allowable representatives, including a non-unit displacement.
        h = {0: 1, len(result.slots)-1: -3}
        changed = result.change(terms, h)
        shifted = digit(shape, changed, target, fixed=bool(fixed))
        expected = result.rhs.keys() ^ result.image(h).keys()
        if (shifted.rhs.keys() != expected or result.residual != shifted.residual
                or tuple(shifted.rhs.get(i, 0) for i in range(len(target)))
                != witt_error(shape, changed, target, 2)):
            raise ArithmeticError("obstruction changed with representatives")
        report["fixed" if fixed else "free"] = dict(
            ranks=result.ranks, kernel=len(result.kernel),
            class_support=sorted(result.residual), dual=sorted(result.dual or {}))
    return report


def arithmetic():
    marked = {}
    for p in (2, 3, 5, 7):
        marked[p] = dict(**witt.check_marked(p), copies=witt.circuits(p),
                         paired=[witt.paired_rings(p, c) for c in (0, 1)])
    classical = tuple(support(term.factors) for term in strassen_decomposition().terms)
    cuts = {t: ternary_cut(t) for t in (19440265, 19441828, 22102794)}
    if replay(THREE, middle_four()) != bits(THREE, 19441828):
        raise ArithmeticError("incorrect integral formula")
    return dict(marked=marked, ghost_sizes={p: witt.check_ghosts(p, 4) for p in (2, 3)},
                strassen=presentation((4,)*3, multiply(2), classical),
                cyclic=cyclic_tower(), ternary=cuts, middle=middle_four())
