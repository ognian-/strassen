"""The obstruction modulo eight as a quadratic on first corrections."""
from dataclasses import dataclass
from itertools import combinations

from .geometry import basis, indices
from .obstruction import digit, replay, representatives


def _mask(sparse):
    return sum(1 << i for i in sparse)


def _normalize(system, recipe):
    """Set one odd entry of each input factor to 1 using the two unit scalings."""
    slots = {s: j for j, s in enumerate(system.slots)}
    origin = _mask(system.correction)
    directions = list(map(_mask, system.kernel))
    for i, g in enumerate(recipe):
        for m in (0, 1):
            bit = 1 << slots[i, m, next(indices(g[m]))]
            pivot = next(v for v in directions if bit & v)
            directions.remove(pivot)
            if origin & bit:
                origin ^= pivot
            directions = [v ^ pivot if bit & v else v for v in directions]
    return origin, directions


@dataclass
class Quadratic:
    """Vector-valued Boolean polynomial, with values packed by coefficient index."""
    constant: int
    linear: tuple[int, ...]
    cross: dict[tuple[int, int], int]

    def value(self, mask):
        if mask < 0 or mask >> len(self.linear):
            raise ValueError("outside parameter space")
        x = self.constant
        for i in indices(mask):
            x ^= self.linear[i]
        for i, j in combinations(indices(mask), 2):
            x ^= self.cross.get((i, j), 0)
        return x

    def zeros(self):
        """Return the count and one root. Split on the last bit recursively."""
        def solve(c, linear):
            if not linear:
                return (0, None) if c else (1, 0)
            n = len(linear)-1
            rest = linear[:-1]
            n0, x0 = solve(c, rest)
            changed = tuple(v ^ self.cross.get((j, n), 0) for j, v in enumerate(rest))
            n1, x1 = solve(c ^ linear[n], changed)
            if x0 is None and x1 is not None:
                x0 = x1 | (1 << n)
            return n0+n1, x0

        return solve(self.constant, self.linear)


def second_error(shape, recipe, target, *, fixed=False, signs=False):
    """Compute [ (T-F(z+2h))/4 ] mod im J for h in a normalized affine basis.

    Return the polynomial together with the actual factor representatives
    at a parameter word. None denotes a failed *first* obstruction.
    With signs=True use the unique sign representatives and leave the
    error unprojected. No further changes of coefficients are then legal.
    """
    base = representatives(shape, recipe)
    first = digit(shape, base, target, fixed=fixed or signs)
    if first.dual is not None:
        return None
    h0, kernel = _normalize(first, recipe)
    pivots = [] if signs else sorted(basis(map(_mask, first.columns)), reverse=True)

    def at(mask):
        h = h0
        for i in indices(mask):
            h ^= kernel[i]
        return first.change(base, dict.fromkeys(indices(h), -1 if signs else 1))

    def error(mask):
        differences = [t-v for t, v in zip(target, replay(shape, at(mask)))]
        if any(x % 4 for x in differences):
            raise ArithmeticError("invalid first correction")
        residual = sum(1 << i for i, x in enumerate(differences) if x % 8)
        for pivot in pivots:
            residual = min(residual, residual ^ pivot)
        return residual

    c = error(0)
    linear = tuple(error(1 << i) ^ c for i in range(len(kernel)))
    cross = {}
    for i, j in combinations(range(len(kernel)), 2):
        v = error((1 << i) | (1 << j)) ^ c ^ linear[i] ^ linear[j]
        if v:
            cross[i, j] = v
    return Quadratic(c, linear, cross), at


def sign_test(shape, recipe, target):
    """Solve exact signing by a Boolean quadratic when k + max |T| < 8."""
    if len(recipe) + max(map(abs, target), default=0) >= 8:
        raise ValueError("the coefficient error must be strictly smaller than eight")
    problem = second_error(shape, recipe, target, signs=True)
    if problem is None:
        return None
    q, at = problem
    _, root = q.zeros()
    if root is None:
        return None
    witness = at(root)
    if replay(shape, witness) != target:
        raise ArithmeticError("incorrect signed root")
    return witness


def fixed_exception(shape, recipe, target):
    """Classify a fixed mod-four success after exact signing has failed."""
    q, at = second_error(shape, recipe, target, fixed=True)
    count, _ = q.zeros()
    if sign_test(shape, recipe, target) is not None:
        raise ArithmeticError("sign solvers disagree")
    # In this small exceptional set there are at most two normalized
    # corrections. Independently test them all by the actual digit solver.
    witness = None
    for i in range(1 << len(q.linear)):
        terms = at(i)
        signed = tuple(tuple(tuple(-1 if x == 3 else x for x in v) for v in term)
                       for term in terms)
        if replay(shape, signed) == target:
            raise ArithmeticError("missed normalized sign assignment")
        next_step = digit(shape, terms, target, precision=2, fixed=True)
        if bool(next_step.dual) != bool(q.value(i)):
            raise ArithmeticError("quadratic disagrees with nonlinear replay")
        if next_step.dual is None:
            h, _ = _normalize(next_step, recipe)
            lifted = next_step.change(terms, dict.fromkeys(indices(h), 1))
            candidate = tuple(tuple(tuple((x+4) % 8-4 for x in v) for v in term)
                              for term in lifted)
            if replay(shape, candidate) == target:
                witness = candidate
    if count and witness is None:
        raise ArithmeticError("survives eight but exact fixed lift unresolved")
    return dict(first=1 << len(q.linear), extendible=count, fixed_witness=witness)
