"""Integral leading cyclic readings and two distinct notions of forgetting."""

from collections import Counter
from functools import cache

from ..route_words import commutator, inverse, magnus, reduce_word


def material(p, marks, common):
    def group(j):
        a, b = (1, j + 2) if common else (1 + 2 * j, 2 + 2 * j)
        return commutator((a,), (b,))

    def carry(s, j):
        return s + group(j) + inverse(s)

    A = [carry(t, i) for i, t in enumerate(marks)]
    B = [carry(marks[i], j) for i, j in enumerate(p)]
    X = inverse(sum(A, ())) + sum(B, ())
    Y = sum((inverse(x) + y for x, y in zip(A, B, strict=True)), ())
    return tuple(map(reduce_word, (X, Y)))


@cache
def parts(w):
    A = magnus(w, 4)
    assert all(not k or len(k) >= 3 for k in A)
    return tuple({w: c for w, c in A.items() if len(w) == n} for n in (3, 4))


def cyclic(t):
    return min(t[i:] + t[:i] for i in range(len(t)))


@cache
def anonymous(t):
    def tag(a):
        names = {}
        return tuple(names.setdefault(x, len(names)) for x in a)

    return min(tag(t[i:] + t[:i]) for i in range(len(t)))


def collect(entries, f=lambda x: x):
    out = Counter()
    for x, t in entries:
        out[f(x)] += t
    return {k: v for k, v in out.items() if v}


def forget(d):
    return collect(d.items(), anonymous)


def total(*data):
    return collect((k, w * v) for w, A in data for k, v in A.items())


def bracket(A, B):
    return collect(
        (u, z)
        for x, a in A.items()
        for y, b in B.items()
        for u, z in ((x + y, a * b), (y + x, -a * b))
    )


def letter(i):
    return {(i,): 1}


def private(i, shared=True):
    return bracket(
        letter(1 if shared else 1 + 2 * i), letter(2 + i if shared else 2 + 2 * i)
    )


def trace(A, B):
    return collect(((x + y, a * b) for x, a in A.items() for y, b in B.items()), cyclic)


def reading(w, degree):
    a, b = parts(w)
    if degree == 7:
        return total((2, trace(a, b)))
    assert not a and degree == 8
    return trace(b, b)


def template(shared):
    a, b, c = (private(i, shared) for i in range(3))
    D = bracket(letter(0), a)
    t, u = bracket(a, b), bracket(a, c)
    return [forget(trace(x, t)) for x in (D, t, u)]


def square(p):
    """Skew matrices keyed on increasing pairs. Coefficients of X, Y, Z."""
    r = [p.index(i) for i in range(len(p))]
    out = []
    for i in range(len(r)):
        for j in range(i + 1, len(r)):
            x = -int(r[i] > r[j])
            z = -int(r[i] >= j) - int(r[j] < i)
            y = x - z
            assert -1 <= y <= 1
            out.append((i, j, x, y, z))
    return out


def derivative(D, x, y):
    # Derivation on the cyclic quotient. Insert [y,x] at x.
    return collect(
        (
            (t, v)
            for w, c in D.items()
            for j, a in enumerate(w)
            if a == x
            for t, v in (
                (w[:j] + (y,) + w[j:], c),
                (w[: j + 1] + (y,) + w[j + 1 :], -c),
            )
        ),
        cyclic,
    )


def diff(X, Y, degree):
    return total((1, reading(X, degree)), (-1, reading(Y, degree)))
