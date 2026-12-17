"""Ordered composition, Pascal coefficients and relative dimension bookkeeping."""
from collections import Counter
from dataclasses import dataclass
from itertools import product

from .geometry import multiply
from .panels import bits
from .pascal import _signings
from .search import minimum_recipes


def _clean(values):
    return {k: v for k, v in values.items() if v}


def endpoint(k, word, weights):
    """Substitute x_i raised to the weight of the slot containing letter i."""
    exponents = [0]*k
    for i, w in zip(word, weights, strict=True):
        if not 0 <= i < k or type(w) is not int or w < 1:
            raise ValueError("invalid Pascal incidence")
        exponents[i] += w
    return tuple(exponents)


def decode(alpha, d):
    """Inverse for the slot weights 1,2,...,2^(d-1)."""
    if any(type(x) is not int or x < 0 for x in alpha) or sum(alpha) != 2**d-1:
        raise ValueError("incorrect height")
    word = []
    for j in range(d):
        letters = [i for i, x in enumerate(alpha) if (x >> j) & 1]
        if len(letters) != 1:
            raise ValueError("overlapping or missing digit")
        word.append(letters[0])
    return tuple(word)


@dataclass
class Operation:
    """One k-letter object on all ports. Keys are (input word, output label)."""
    k: int
    arity: int
    entries: dict
    eliminated: int = 0

    def __post_init__(self):
        if self.k < 1 or self.arity < 1 or self.eliminated < 0:
            raise ValueError("invalid dimensions")
        for w, o in self.entries:
            if len(w) != self.arity or any(i not in range(self.k) for i in (*w, o)):
                raise ValueError("incompatible labels")

    def graft(self, slot, inner):
        if not 0 <= slot < self.arity or self.k != inner.k:
            raise ValueError("unmatched seam")
        by_output = [[] for _ in range(self.k)]
        for (u, o), value in inner.entries.items():
            by_output[o].append((u, value))
        result = Counter()
        for (w, o), v in self.entries.items():
            for u, t in by_output[w[slot]]:
                result[w[:slot]+u+w[slot+1:], o] += v*t
        return Operation(self.k, self.arity+inner.arity-1, _clean(result),
                         self.eliminated+inner.eliminated+self.k)

    def fold(self, weights=None):
        weights = (1,)*self.arity if weights is None else weights
        result = Counter()
        for (w, o), v in self.entries.items():
            result[endpoint(self.k, w, weights), o] += v
        return _clean(result)

    def boundary(self):
        """Oriented top boundary of the input join, separately at each output."""
        result = Counter()
        for (w, o), v in self.entries.items():
            for i in range(len(w)):
                result[i, w[:i]+w[i+1:], o] += (-1)**i*v
        return _clean(result)

    def address(self, coherence=0, weights=None):
        return dict(support=len(self.entries), arity=self.arity, exposed=(self.arity+1)*self.k,
                    eliminated=self.eliminated, chain=self.arity-1, coherence=coherence,
                    carrier="ordered input join", height=self.arity if weights is None
                    else sum(weights), layer_dimension=self.k-1)


def matmul():
    t = bits((4,)*3, multiply(2))
    return Operation(4, 2, {(divmod(k//4, 4), k % 4): v for k, v in enumerate(t) if v})


def derivative(folded, vector):
    """Polynomial directional derivative with a vector of polynomial coefficients."""
    result = Counter()
    for (alpha, o), a in folded.items():
        for (beta, i), b in vector.items():
            if alpha[i]:
                power = tuple(x+y-(j == i) for j, (x, y) in enumerate(zip(alpha, beta)))
                result[power, o] += a*b*alpha[i]
    return _clean(result)


def pentagon():
    m = matmul()
    left, right = m.graft(0, m), m.graft(1, m)
    four = [left.graft(0, m), left.graft(1, m), right.graft(1, m),
            right.graft(2, m), left.graft(2, m)]
    if left != right or any(t != four[0] for t in four):
        raise ArithmeticError("associativity failed in labelled coordinates")
    return [m.address(), left.address(1), four[0].address(2),
            four[0].address(2, (1, 2, 4, 8))]


def cycle_graft():
    """A graft that preserves the top-cycle condition and exposes a hidden skew term."""
    first = (1, 0, -1)
    second = (0, 1, -1)
    skew, squares = {}, {}
    for i, j in product(range(3), repeat=2):
        skew[(i, j), 0] = first[i]*second[j]-second[i]*first[j]
        for o, v in enumerate((first, second)):
            squares[(i, j), o] = v[i]*v[j]
    outer = Operation(3, 2, _clean(skew))
    inner = Operation(3, 2, _clean(squares))
    joined = outer.graft(0, inner)
    if any(t.boundary() for t in (outer, inner, joined)) or outer.fold() or not joined.fold():
        raise ArithmeticError("incorrect cycle graft")
    return dict(outer=outer.address(), inner=inner.address(), joined=joined.address(),
                coefficients=sorted(joined.fold().items()))


def graft_panel():
    """Compare four diagonals on all signings compatible with the square mod four."""
    m = matmul()
    n = m.k
    diagonal = Operation(n, 2, {((i, i), i): 1 for i in range(n)})
    radial = Operation(n, 2, {((i, j), i): 1 for i, j in product(range(n), repeat=2)})
    counts = Counter()
    for recipe in minimum_recipes((n,)*3, multiply(2), 7):
        for _, error in _signings(2, recipe):
            counts["tested"] += 1
            e = Operation(n, 2, {(divmod(k//n, n), k % n): v for k, v in error.items()})
            if e.fold():
                continue
            counts["square"] += 1
            counts["ordered"] += not error
            counts["top_cycles"] += not e.boundary()
            counts["radial"] += not e.graft(0, radial).fold()
            left, right = e.graft(0, m).fold(), e.graft(1, m).fold()
            counts["matrix"] += not left
            folded_sum = Counter(left)
            folded_sum.update(right)
            if _clean(folded_sum) != derivative(e.fold(), m.fold()):
                raise ArithmeticError("summed grafts disagree with derivative")
            tagged = e.fold((2, 1))
            if tagged != e.graft(0, diagonal).fold() or bool(tagged) != bool(error):
                raise ArithmeticError("lost ordered coefficients under power substitution")
            counts["tagged"] += not tagged
    return dict(counts=counts, pentagon=pentagon(), cycle=cycle_graft())
