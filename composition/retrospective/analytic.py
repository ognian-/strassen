"""Finite Fox H sums with a common clock, polynomial inverses and EML operations."""

from fractions import Fraction as Q
from math import exp, log, prod
from ..eml import Graph
from .moments import simplex, add, multiply
from .dimension import rising


def mellin(poly, shape):
    """Polynomial AFTER division by the common beta factors, variables s."""
    r = len(shape)
    result = {}
    if any(a <= 0 for a in shape):
        raise ValueError("need a common convergence strip")
    for alpha, c in poly.items():
        term = {(0,) * r: c}
        for i, k in enumerate(alpha):
            unit = tuple(int(i == j) for j in range(r))
            for j in range(k):
                term = multiply(term, {(0,) * r: 1, unit: -Q(1) / (shape[i] + j)})
        result = add(result, term)
    return result


def invert(m, shape):
    """Triangular inversion in descending total degree."""
    pending = dict(m)
    result = {}
    while pending:
        a = max(pending, key=sum)
        lead = Q((-1) ** sum(a), 1) / prod(rising(x, k) for k, x in zip(a, shape))
        result[a] = pending[a] / lead
        pending = add(pending, mellin({a: -result[a]}, shape))
    return result


def evaluate(p, x):
    return sum(c * prod(t**k for t, k in zip(x, a)) for a, c in p.items())


def beta(k, n):
    # For integers k,n use the factorial form independently of the rising basis.
    from math import factorial

    return Q(factorial(k - 1) * factorial(n - 1), factorial(k + n - 1))


def eml():
    g = Graph()
    x, y, z = map(g.load, "xyz")
    roots = [(x * (y + z)).index, (x * y + x * z).index]
    low, ids = g.lower()
    errors = []
    for j in range(-4, 5):
        env = {"x": j / 16, "y": 1 / 8, "z": -1 / 16}
        values = low.run(env)
        for i in roots:
            errors.append(abs(values[ids[i]] - g.run(env)[i]))
    assert max(errors) < 1e-10

    def E(a, b):
        return exp(a) - log(b)

    # E(0,1)=1 and E(1,1)=e. Both parenthesizations have positive log inputs.
    return dict(
        graphs=[g.compare([i]) for i in roots],
        grid=9,
        guarded=max(errors) < 1e-10,
        rotation=[round(E(E(0, 1), 1), 7), round(E(0, E(1, 1)), 7)],
    )


def run():
    trials = 0
    for degree in range(7):
        p = {a: (i % 7) - 3 for i, a in enumerate(simplex(2, degree))}
        p = add(p)
        for shape in [(4, 5), (Q(1, 2), Q(5, 3))]:
            assert invert(mellin(p, shape), shape) == p
        for i in range(1, 4):
            for j in range(1, 5):
                actual = sum(
                    c * beta(i, 4 + u - i) * beta(j, 5 + v - j)
                    for (u, v), c in p.items()
                )
                recovered = (
                    beta(i, 4 - i)
                    * beta(j, 5 - j)
                    * evaluate(mellin(p, (4, 5)), (i, j))
                )
                assert actual == recovered
                trials += 1
    # Mellin multiplication of normalized symbols need not represent pointwise multiplication.
    a = evaluate(mellin({(1,): 1}, (2,)), (1,))
    b = evaluate(mellin({(2,): 1}, (2,)), (1,))
    return dict(
        beta_checks=trials, inversions=14, product=[str(a * a), str(b)], eml=eml()
    )
