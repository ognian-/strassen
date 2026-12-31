"""The active turn, on all 256 monomials of the original recursive 49."""

from functools import cache
from itertools import product
from math import gcd, lcm

from ..fiftyeight.exterior import multiply, outer, requested, rotate, sub, vectors
from ..lix_pilot.tetrahedral import readouts, response


def tensor(p, q):
    return tuple(outer(a, b) for a, b in zip(p, q, strict=True))


S = vectors()
O = [tensor(x, y) for x, y in product(S, repeat=2)]
N = [tensor(p, rotate(*S[k])) for p in S for k in (0, 1, 2, 5)]
base = [multiply(*p) for p in O + N]
target = [outer(x, y, 16) for x, y in product(requested(False), requested(True))]
large = [
    {16 * i + j: v for j, v in x.items()}
    for i in range(16)
    for x in [outer(*p) for p in S] + requested(True)
]


def combine(p, q, a, b=None):
    if b is None:
        b = a
    u, v = map(dict, p)
    sub(u, q[0], -a)
    sub(v, q[1], -b)
    return u, v


def price(d):
    ret = []
    for h in (1, 3, 7):
        a, b = response(h)
        m = lcm(a.denominator, b.denominator)
        ret.append(d // gcd(d, int(m * b)))
    return ret


@cache
def twice():
    wr = readouts(base, True)
    result = []
    for w in wr:
        assert all((2 * u).denominator == 1 for u in w.values())
        result.append([int(2 * w.get(i, 0)) for i in range(77)])
    assert all({abs(row[i]) for row in result} == {0, 1} for i in range(49, 77))
    return result


class Modular:
    """Full rank here suffices to certify independence over the rationals."""

    P = 1009

    def __init__(self, copy=None):
        self.rows = {} if copy is None else dict(copy.rows)

    def add(self, r):
        p = self.P
        x = {k: v % p for k, v in r.items() if v % p}
        while x:
            j = min(x)
            h = x[j]
            if j not in self.rows:
                m = pow(int(h), -1, p)
                self.rows[j] = {i: v * m % p for i, v in x.items()}
                return True
            for i, v in self.rows[j].items():
                a = (x.get(i, 0) - h * v) % p
                if a:
                    x[i] = a
                else:
                    x.pop(i, None)
        return False

    def include(self, items):
        for r in items:
            self.add(r)
        return len(self.rows)
