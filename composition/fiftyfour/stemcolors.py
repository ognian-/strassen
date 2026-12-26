"""Separate a stem class, an individual stem, and the common bracket component."""

from functools import cache
from itertools import combinations, combinations_with_replacement, product
from math import gcd, lcm

from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form

from ..fiftythree._rings import collect, derivative, forget, total, trace
from .steminvariants import HUB, STEMS, K, cubic, signal

# -1 marks the distinguished component. Remaining letters receive numbers
# in order of first appearance. Minimize over starting points as usual.
STEM = {
    (-1, 0, 0, 1, 1, 2, 3): 8,
    (-1, 0, 1, 1, 2, 1, 2): -3,
    (-1, 0, 1, 1, 2, 3, 0): -1,
    (-1, 0, 1, 2, 3, 2, 0): 3,
}
CENTER = {
    (-1, -1, 0, 0, 1, 2, 3): -1,
    (-1, -1, 0, 1, 0, 2, 3): 1,
    (-1, -1, 0, 1, 2, -1, 2): 1,
}
OTHER = {K: -1}


@cache
def colored(w, tag):
    def pattern(q):
        names = {}
        return tuple(-1 if j == tag else names.setdefault(j, len(names)) for j in q)

    return min(pattern(w[i:] + w[:i]) for i in range(len(w)))


def projected(d, tag):
    return collect(d.items(), lambda w: colored(w, tag))


def read(d, weights):
    return sum(a * d.get(k, 0) for k, a in weights.items())


def shared(d, stems):
    return -forget({q: v for q, v in d.items() if sum(i in stems for i in q) == 1}).get(
        K, 0
    )


def independent_signatures(stems, tag):
    names = list(product(stems, (3, 4)))
    cases = [(u,) for u in names] + list(combinations_with_replacement(names, 2))
    changes = {False: {}, True: {}}
    for terms in cases:
        d, _ = cubic(terms)
        U = trace(d, d)
        for i, j in combinations(range(8), 2):
            h = derivative(U, i, j)
            k = derivative(U, j, i)
            assert shared(h, set(stems)) == shared(k, set(stems)) == 0
            x, y = projected(h, tag), projected(k, tag)
            for sym, val in [(False, x), (False, y), (True, total((1, x), (1, y)))]:
                if val:
                    changes[sym][tuple(sorted(val.items()))] = val
    return {k: list(v.values()) for k, v in changes.items()}


def primitive(v):
    scale = gcd(*v)
    if not scale:
        return ()
    if next(x for x in v if x) < 0:
        scale *= -1
    return tuple(x // scale for x in v)


def sparse(N):
    # The last column is the desired signal, other columns are to be
    # annihilated. Parallel rows are interchangeable over the rationals.
    q = sorted({primitive(list(map(int, r))) for r in N.tolist()} - {()})
    if any(not any(r[:-1]) and r[-1] for r in q):
        return 1
    if len({primitive(r[:-1]) for r in q}) < len(q):
        return 2
    # A three-reading solution requires a plane through two nuisance
    # vectors and a third on the same plane but off the lifted plane.
    for i, x in enumerate(q):
        if not x[-1]:
            continue
        j = next(h for h, t in enumerate(x[:-1]) if t)
        slopes = {}
        for h, y in enumerate(q):
            if h == i:
                continue
            u = tuple(a * x[j] - b * y[j] for a, b in zip(y, x, strict=True))
            v = primitive(u)
            if slopes.setdefault(primitive(u[:-1]), v) != v:
                return 3
    return 4  # lower bound. Four explicit entries attain it in this case.


def price(changes, target, weights=None, exclude=()):
    keys = sorted({k for v in [*changes, *exclude, target] for k in v})
    N = Matrix([[q.get(k, 0) for q in [*changes, *exclude, target]] for k in keys])
    piv = N[:, :-1].rref()[1]
    sub = N[:, [*piv, -1]]
    H = hermite_normal_form(sub.T)
    if H.rows != H.cols:
        assert weights is None
        return [len(piv), 0, None]
    m = lcm(*(x.q for x in H.inv()[:, -1]))
    assert read(target, weights) == m
    assert all(not read(d, weights) for d in [*changes, *exclude])
    width = sparse(sub)
    assert width == len(weights)
    return [len(piv), m, width]


def run(times, inputs):
    result = {}
    for n, tag in [(2, 0), (3, 0), (3, HUB)]:
        stems = STEMS[:n]
        R = independent_signatures(stems, tag)
        A = [projected(signal(i), tag) for i in stems]
        assert all(shared(signal(i), set(stems)) == 1 for i in stems)
        if tag == HUB:
            assert len({tuple(sorted(x.items())) for x in A}) == 1
            cases = [("hub", A[0], CENTER)]
        else:
            assert all(a == A[1] for a in A[1:])
            cases = [
                (f"named{n}", A[0], STEM),
                (f"other{n}", A[1], OTHER if n == 2 else None),
            ]
        for label, target, weights in cases:
            result[label] = {}
            for pure in (True, False):
                use = weights if pure or weights == OTHER else None
                v = price(R[pure], target, use)
                if v[1] and tag != HUB:
                    assert all(not read(s, use) for s in A if s != target)
                result[label]["turns" if pure else "all"] = v
    colored.cache_clear()
    return {**result, "named": sorted(STEM.items()), "center": sorted(CENTER.items())}
