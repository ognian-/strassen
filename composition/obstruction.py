"""One digit of lifting for a specified integral three-leg presentation."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import prod
from random import Random

from . import witt
from .geometry import check_shape, evaluate


def representatives(shape, recipe):
    evaluate(shape, recipe)
    return tuple(tuple(tuple((mask >> i) & 1 for i in range(d))
                       for d, mask in zip(shape, g)) for g in recipe)


def _cells(shape, term):
    a, b, c = term
    active = [[i for i, x in enumerate(v) if x] for v in term]
    for i, j, k in product(*active):
        yield (i*shape[1]+j)*shape[2]+k, a[i], b[j], c[k]


def replay(shape, terms):
    """Integer or rational replay without a unit coefficient restriction."""
    check_shape(shape)
    result = [0]*prod(shape)
    for term in terms:
        if tuple(map(len, term)) != shape:
            raise ValueError("term has wrong dimensions")
        for i, a, b, c in _cells(shape, term):
            result[i] += a*b*c
    return tuple(result)


def witt_error(shape, terms, target, p):
    """Evaluate every occurrence through the reduced two-slot arithmetic."""
    check_shape(shape)
    witt.check_prime(p)
    result = [(0, 0)]*prod(shape)
    for term in terms:
        if tuple(map(len, term)) != shape:
            raise ValueError("term has wrong dimensions")
        # Lift the vector entries once, sharing each across its occurrences.
        lifted = tuple(tuple(witt.section(p, x) if x else None for x in v) for v in term)
        for i, a, b, c in _cells(shape, lifted):
            if (0, 0) in (a, b, c):
                continue
            value = witt.mul(p, witt.mul(p, a, b), c)
            result[i] = witt.add(p, result[i], value)
    goal = [witt.section(p, x) for x in target]
    if [x for x, u in result] != [x for x, u in goal]:
        raise ValueError("incorrect special fibre")
    return tuple((v-u) % p for (_, u), (_, v) in zip(result, goal))


def _axpy(x, a, y, p):
    """In-place x += a*y for sparse vectors."""
    for k, v in y.items():
        value = (x.get(k, 0) + a*v) % p
        if value:
            x[k] = value
        else:
            x.pop(k, None)


def _dot(left, right, p):
    return sum(v*right.get(i, 0) for i, v in left.items()) % p


def _reduce(v, pivots, p, coordinates):
    for i, (row, label) in pivots.items():
        if i in v:
            c = v[i]
            _axpy(v, -c, row, p)
            _axpy(coordinates, c, label, p)


def _eliminate(columns, rhs, p):
    """Carry the preimage of each pivot, and each relation among columns."""
    pivots, kernel = {}, []
    for j, column in enumerate(columns):
        v, label = column.copy(), {}
        _reduce(v, pivots, p, label)
        label = {k: -x % p for k, x in label.items()}
        label[j] = 1
        if not v:
            kernel.append(label)
            continue
        i = min(v)
        inv = pow(v[i], -1, p)
        pivots[i] = ({k: x*inv % p for k, x in v.items()},
                     {k: x*inv % p for k, x in label.items()})
    residual, preimage = rhs.copy(), {}
    _reduce(residual, pivots, p, preimage)
    if not residual:
        return kernel, residual, preimage, None
    # Assign one free coordinate and solve the triangular dual system.
    i = min(residual)
    dual = {i: pow(residual[i], -1, p)}
    for j, (row, _) in reversed(pivots.items()):
        c = -_dot(row, dual, p) % p
        if c:
            dual[j] = c
    return kernel, residual, None, dual


@dataclass
class Digit:
    prime: int
    step: int
    slots: tuple[tuple[int, int, int], ...]
    columns: tuple[dict, ...]
    rhs: dict
    kernel: list[dict]
    residual: dict
    correction: dict | None
    dual: dict | None

    @property
    def ranks(self):
        r = len(self.columns)-len(self.kernel)
        return r, r+int(self.dual is not None)

    def image(self, h):
        result = {}
        for j, x in h.items():
            _axpy(result, x, self.columns[j], self.prime)
        return result

    def change(self, terms, h):
        updates = {self.slots[j]: self.step*x for j, x in h.items()}
        return tuple(tuple(tuple(x + updates.get((i, m, j), 0)
                                 for j, x in enumerate(v))
                           for m, v in enumerate(term)) for i, term in enumerate(terms))

    def verify(self, shape, terms, target):
        """Check the supplied relations and the positive or negative witness."""
        if any(self.image(h) for h in self.kernel):
            return False
        if self.dual is not None:
            return (self.correction is None and _dot(self.rhs, self.dual, self.prime) == 1
                    and all(not _dot(c, self.dual, self.prime) for c in self.columns))
        if self.correction is None or self.image(self.correction) != self.rhs:
            return False
        result = replay(shape, self.change(terms, self.correction))
        return all((x-y) % (self.step*self.prime) == 0 for x, y in zip(result, target))


def digit(shape, terms, target, p=2, *, precision=1, fixed=False, order=None):
    """Solve F(z+p^s h)=T mod p^(s+1). For fixed supports freeze residue zeros."""
    witt.check_prime(p)
    if type(precision) is not int or precision < 1:
        raise ValueError("positive precision required")
    check_shape(shape)
    if (len(target) != prod(shape) or any(type(x) is not int for x in target)
            or any(type(x) is not int for term in terms for v in term for x in v)):
        raise ValueError("integral presentation and target required")
    step = p**precision
    error = tuple(t-x for t, x in zip(target, replay(shape, terms)))
    if any(v % step for v in error):
        raise ValueError("incorrect base solution")
    rhs = {i: v//step % p for i, v in enumerate(error) if v//step % p}
    slots, columns = [], []
    for i, term in enumerate(terms):
        for m, v in enumerate(term):
            for j, x in enumerate(v):
                if fixed and not x % p:
                    if x:
                        raise ValueError("fixed residue zeros must have zero representatives")
                    continue
                unit = tuple(int(k == j) for k in range(len(v)))
                derivative = term[:m] + (unit,) + term[m+1:]
                columns.append({k: a*b*c % p for k, a, b, c in _cells(shape, derivative)
                                if a*b*c % p})
                slots.append((i, m, j))
    if order is not None:
        if sorted(order) != list(range(len(slots))):
            raise ValueError("invalid column permutation")
        columns = [columns[j] for j in order]
        slots = [slots[j] for j in order]
    result = Digit(p, step, tuple(slots), tuple(columns), rhs,
                   *_eliminate(columns, rhs, p))
    if not result.verify(shape, terms, target):
        raise ArithmeticError("invalid correction or obstruction witness")
    return result


def compare(shape, recipe, target):
    terms = representatives(shape, recipe)
    full = digit(shape, terms, target)
    fixed = digit(shape, terms, target, fixed=True)
    independent = witt_error(shape, terms, target, 2)
    if (fixed.rhs != full.rhs or
            independent != tuple(full.rhs.get(i, 0) for i in range(len(target)))):
        raise ArithmeticError("Witt and integral residuals disagree")
    return full, fixed


def reconstruct(shape, recipe, target, *, denominator=3, attempts=9):
    """Try lifting to 256, centering a numerator and certifying by exact replay.

    Failure of these pivot choices is inconclusive. The default denominator
    and number of trials are empirical choices for the three-symbol census.
    """
    if type(denominator) is not int or denominator <= 0 or denominator % 2 == 0:
        raise ValueError("positive odd denominator required")
    order = list(range(sum(shape)*len(recipe)))
    rng = Random(1)
    for trial in range(attempts):
        terms = representatives(shape, recipe)
        for s in range(1, 8):
            result = digit(shape, terms, target, precision=s, order=order)
            if result.dual is not None:
                break
            terms = result.change(terms, result.correction)
        else:
            def center(x):
                return Fraction((denominator*x+128) % 256-128, denominator)

            witness = tuple(tuple(tuple(map(center, v)) for v in term) for term in terms)
            if replay(shape, witness) == target:
                return witness, trial+1
        rng.shuffle(order)
    return None
