"""LXV. Exact pole reduction on unrestricted quintic examples."""

from collections import defaultdict
from itertools import combinations_with_replacement
from math import prod

from ._write import emit

LETTERS = "xyzwvabc"
BASE = [("wwwwv", 1)]
PAIR = [("xxxyz", 1), ("xyyyz", 1j)]
EXAMPLES = [
    [("xxyyz", 1)],
    [("xxxyz", 1)],
    [*PAIR, ("xxxxw", 1)],
    [*PAIR, ("xxxxz", 1), ("zzzww", 1)],
]


def indices(text):
    return tuple(text.count(c) for c in LETTERS)


def add(v, w):
    return tuple(x + y for x, y in zip(v, w, strict=True))


def reduction(b):
    e = tuple(i % 4 for i in b)
    if sum(e) != 8 or 3 in e:
        return e, 0
    return e, prod(v - 3 for h in b for v in range(h, 3, -4))


def readings(poly, q):
    # Gaussian units in the polynomial, and only integral real or imaginary
    # arithmetic on coefficients of small height.
    f = {indices(name): (int(x.real), int(x.imag)) for name, x in poly}
    terms = {indices(""): (1, 0)}
    for _ in range(q):
        n = {}
        for v, (a, b) in f.items():
            for w, (x, y) in terms.items():
                u = add(v, w)
                r, s = n.get(u, (0, 0))
                n[u] = (r + a * x - b * y, s + a * y + b * x)
        terms = n
    degree = 4 - (len(poly[0][0]) - 4) * q
    for variables in combinations_with_replacement(LETTERS, degree):
        g = indices(variables)
        real = defaultdict(int)
        imag = defaultdict(int)
        for b, (x, y) in terms.items():
            e, a = reduction(add(b, g))
            real[e] += a * x
            imag[e] += a * y
        yield g, {e: (real[e], imag[e]) for e in real if real[e] or imag[e]}


def run():
    rows = []
    for q, (poly, G, c) in enumerate(
        zip(EXAMPLES, ["zww", "ww", "w", ""], [1, 3, 36, 432], strict=True), 1
    ):
        f = BASE + poly
        for r in range(1, q):
            assert not any(v for _, v in readings(f, r))
        got = dict(readings(f, q))[indices(G)][indices("xxyyzzww")]
        assert got == (c, 0)
        rows.append([q, G, c])
    sextic = [("xxxyzw", 1)]
    assert not any(v for _, v in readings(sextic, 1))
    assert dict(readings(sextic, 2))[indices("")][indices("xxyyzzww")] == (3, 0)
    return {"quintics": rows, "sextic": 3}


if __name__ == "__main__":
    emit(run)
