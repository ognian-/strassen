"""Marked cycle products with unequal shapes and partially shared Gamma samples."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import prod

from .pascal_routes import contract, flow, rising, skew, work2_loops


def _add(row, key, value):
    if value:
        row[key] += value


class GammaLaw:
    """X_i=A_i+V_i, U_i=B_i+V_i. All underlying components independent, rate one."""

    def __init__(self, alpha, beta, common=None):
        self.alpha, self.beta = tuple(map(Fraction, alpha)), tuple(map(Fraction, beta))
        self.n = len(self.alpha)
        if common is None:
            common = (0,)*self.n
        self.common = tuple(map(Fraction, common))
        if self.n < 2 or len(self.beta) != self.n or len(self.common) != self.n:
            raise ValueError("dimension mismatch")
        if any(min(a, b) <= 0 or not 0 <= c <= min(a, b)
               for a, b, c in zip(self.alpha, self.beta, self.common)):
            raise ValueError("invalid common component")
        self.rho = tuple(c/a for c, a in zip(self.common, self.alpha))
        self.noise = tuple(b-c for b, c in zip(self.beta, self.common))
        self.variance = tuple(r*(1-r)/(1+a) for r, a in zip(self.rho, self.alpha))
        self.total = sum(self.alpha)

    def _conditional(self, cycle):
        """Conditional mean of the marked form and coefficients of each U_j."""
        mean, cols = Counter(), {}
        for (i, j), value in cycle.items():
            if not 0 <= i < j < self.n:
                raise ValueError("wrong edge orientation or dimension")
        for (i, j), value in skew(cycle).items():
            cols.setdefault(j, {})[i] = value
            _add(mean, (i,), value*self.noise[j])
            _add(mean, tuple(sorted((i, j))), value*self.rho[j])
        if any(sum(col.values()) for col in cols.values()):
            raise ValueError("a circulation is required")
        return {k: v for k, v in mean.items() if v}, cols

    def degree_terms(self, z, w):
        """Return the coefficients of the three rising factorials at arbitrary height."""
        mean, left = self._conditional(z)
        other, right = self._conditional(w)
        terms = Counter()
        for u, x in mean.items():
            for v, y in other.items():
                _add(terms, tuple(sorted(u+v)), x*y)
        for j in left.keys() & right.keys():
            for i, x in left[j].items():
                for l, y in right[j].items():
                    _add(terms, tuple(sorted((i, l))), x*y*self.noise[j])
                    _add(terms, tuple(sorted((i, l, j, j))), x*y*self.variance[j])
        degrees = [Fraction(0)]*3
        for word, c in terms.items():
            degrees[len(word)-2] += c*prod(rising(self.alpha[i], m)
                                          for i, m in Counter(word).items())
        return tuple(degrees)

    def pair(self, z, w, height=2, normalized=False):
        if type(height) is not int or height < 2:
            raise ValueError("integer height >= 2 required")
        coeffs = self.degree_terms(z, w)
        if normalized:
            if any(self.common):
                raise ValueError("normalization here requires independent legs")
            return coeffs[0]/(rising(self.total, 2)*rising(sum(self.beta), 2))
        return sum(c*rising(self.total+d, 2*height-4) for d, c in enumerate(coeffs, 2))

    def push(self, labels):
        """Aggregate independent coordinate triples along a surjection."""
        if len(labels) != self.n:
            raise ValueError("wrong map size")
        order = sorted(set(labels))
        return GammaLaw(*(tuple(sum(x for i, x in zip(labels, values) if i == j)
                                for j in order)
                          for values in (self.alpha, self.beta, self.common)))


def permuted_pair(z, w, shapes, order, probability):
    """Dirichlet inputs. With given probability Q_j=P_order[j], else independent."""
    p = Fraction(probability)
    if not 0 <= p <= 1 or sorted(order) != list(range(len(shapes))):
        raise ValueError("invalid mixture")
    model = GammaLaw(shapes, [shapes[i] for i in order])
    independent = model.pair(z, w, normalized=True)
    joint = Fraction()
    for (i, j), a in skew(z).items():
        for (u, v), b in skew(w).items():
            powers = Counter((i, order[j], u, order[v]))
            joint += a*b*prod(rising(model.alpha[t], m) for t, m in powers.items())
    return (1-p)*independent + p*joint/rising(model.total, 4)


def _observe(law, cycles, height):
    labels = sorted(cycles)
    lengths = {i: law.pair(cycles[i], cycles[i], height) for i in labels}
    cosines = {}
    for i, j in combinations(labels, 2):
        value = law.pair(cycles[i], cycles[j], height)
        # Keep the sign as well as the magnitude of the cosine.
        cosines[i, j] = value*abs(value)/(lengths[i]*lengths[j])
    return dict(nonorthogonal=sum(bool(x) for x in cosines.values()),
                signed_cos2_49_519=cosines[49, 519], norm2_49=lengths[49],
                gram_cosines=list(cosines.values()))


def comparison():
    from .pascal_routes import CENTRE, CONTRACT
    loops = work2_loops()
    original = {t: flow(loop) for t, loop in loops.items()}
    labels = tuple(CENTRE if i in CONTRACT else i for i in range(41))
    order = sorted(set(labels))
    collapsed = {t: flow(tuple(order.index(i) for i in contract(loop)))
                 for t, loop in loops.items()}
    a = tuple(1+i % 3 for i in range(41))
    b = tuple(1+(2*i+1) % 5 for i in range(41))
    common = tuple(Fraction(i % 4, 4) for i in range(41))
    results = {}
    for name, law in (("iid", GammaLaw([1]*41, [1]*41)),
                      ("unequal", GammaLaw(a, b)), ("shared", GammaLaw(a, b, common))):
        row = {}
        for key, model, cycles in (("before", law, original),
                                   ("after", law.push(labels), collapsed)):
            row[key] = {h: _observe(model, cycles, h) for h in (2, 3, 4, 8)}
            first = row[key][2]["gram_cosines"]
            row[key]["changed"] = sum(x != y for x, y in zip(first, row[key][8]["gram_cosines"]))
            row[key]["coefficients"] = model.degree_terms(cycles[49], cycles[519])
        results[name] = row
    z = flow((0, 1, 2))
    results["normalized_mixture"] = [
        permuted_pair(z, z, (1, 1, 1), (1, 2, 0), p) for p in (0, Fraction(1, 2), 1)]
    return results
