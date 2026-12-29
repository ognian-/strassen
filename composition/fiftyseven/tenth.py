"""Mean angular pressure versus dimension at the first next even degree."""

from fractions import Fraction as Q
from functools import cache

from ..fiftyfive._moments import cycle
from ..fiftysix import compasspairs as c
from .doublepower import elements, inverse, text


def triple(w):
    return sum(x * w[j - 1] * w[j - 2] for j, x in enumerate(w))


def mixed(n):
    M = elements(n)
    out = []
    for group in M.values():
        u = min(group)
        a = triple(text(u, n)) ** 2
        for v in group:
            if triple(text(v, n)) ** 2 != a:
                out.append((u, v))
    return min(out, default=None)


@cache
def compute(n, a):
    w = text(a, n)
    P = cycle(w, 10)
    terms = [{h: Q(str(x)) for h, (x, y) in k.items() if x} for k in P]
    assert all(not y for k in P for x, y in k.values())
    assert terms[5].get(3, 0) == Q(27, 64) * triple(w)
    return terms


def study(n, a, b):
    w, v = text(a, n), text(b, n)
    assert w[-1] == v[-1] == -1 and not sum(w) and not sum(v)
    assert c.power(w) == c.power(v) and c.power(c.alt(w)) == c.power(c.alt(v))
    A, B = compute(n, a), compute(n, b)
    diff = [
        {
            h: (f.get(h, 0) - g.get(h, 0))
            for h in sorted(set(f) | set(g))
            if f.get(h) != g.get(h)
        }
        for f, g in zip(A, B, strict=True)
    ]
    assert not any(v.get(0) for v in diff[:10])
    assert not any(diff[k] for k in [1, 2, 3, 4, 6])
    G = diff[10].get(0, Q(0))
    H = Q(2187, 2048) * (triple(w) ** 2 - triple(v) ** 2)
    assert G or H
    exact = next(k for k, t in enumerate(diff) if sum(t.values()))
    return {
        "n": n,
        "pair": [a, b],
        "reverse": inverse(a, n) == b,
        "triples": [triple(w), triple(v)],
        "at_zero": exact,
        "at_zero_delta": str(sum(diff[exact].values())),
        "harmonics": [[[h, str(x)] for h, x in t.items()] for t in diff],
        "pressure": str(G),
        "correction": str(H),
    }


def run(times, inputs):
    result = []
    for n, u, v in ((10, 55, 59), (18, 5839, 6767)):
        result.append(study(n, u, v))
    return result
