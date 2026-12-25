"""Common rational weights on three row groups with unequal marked readings."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import combinations as cmb

import sympy as sp

from ..twentysix.square import columns, viable


def H(x, y):
    return (-1) ** ((x & y).bit_count())


def right(skew):
    v = list(columns((0, 1), (0, skew)))
    E = [(i, j) for i, j in cmb(range(14), 2) if viable(v[i], v[j])]

    def g(a, q):
        if not a:
            yield q
            return
        i = min(a)
        for j in sorted(a - {i}):
            if (i, j) in E:
                yield from g(a - {i, j}, (*q, (i, j)))

    return v, list(g(set(range(14)), ()))


def pol(a):
    return tuple(int(a.coeff(t, i)) for i in range(3))


def ev(a, z):
    return a[0] + a[1] * z + a[2] * z * z


@cache
def roots(A):
    if not any(A):
        return None
    D = next(abs(a) for a in reversed(A) if a)
    N = next(abs(a) for a in A if a)
    return [
        z
        for z in sorted(
            {
                Q(i * h, j)
                for i in range(1, N + 1)
                if not N % i
                for j in range(1, D + 1)
                if not D % j
                for h in (-1, 1)
                if i != j
            }
        )
        if not sum(a * z**k for k, a in enumerate(A))
    ]


@cache
def pairs(m, n):
    a, b = m
    c, d = n
    return roots(
        tuple(
            sum(a[i] * d[k - i] - b[i] * c[k - i] for i in range(3) if 0 <= k - i < 3)
            for k in range(5)
        )
    )


@cache
def evaluate(t0, m):
    return tuple(ev(h, t0) for h in m)


@cache
def fast(E, sgn):
    # E list of polynomial equations a(t)+b(t)w=0, w=2*weight in triple
    possible = None
    for m in E:
        if not any(m[1]):
            possible = roots(m[0])
            if possible is not None:
                break
    if possible is None:
        for m in E:
            if any(m[1]):
                for n in E:
                    possible = pairs(m, n)
                    if possible is not None:
                        break
                break
    if possible is None:
        if not any(any(a) or any(b) for a, b in E):
            return True
        if all(not any(a) for a, b in E) or all(
            (a[0] + b[0], a[1] + b[1] + sgn * b[0], a[2] + b[2] + sgn * b[1], b[2])
            == (0, 0, 0, 0)
            for a, b in E
        ):
            possible = roots(next(b for a, b in E if any(b)))
        else:
            return True
    for t0 in possible:
        y = None
        for m in E:
            a, b = evaluate(t0, m)
            if b:
                w = -a / b
                if (y is not None and y != w) or w in (0, 1 + sgn * t0):
                    break
                y = w
            elif a:
                break
        else:
            return True
    return False


t = sp.Symbol("t")


def run(times, inputs):
    assert not right(1)[1]
    v, M = right(2)
    Y = list(range(1, 8)) + list(range(9, 16))
    Y = sorted(Y, key=lambda k: (k % 8, k // 8))
    E = sorted({e for m in M for e in m})

    def f(x):
        return sp.Integer(x) if abs(x) == 1 else t * (x // 2)

    R = {}
    for e in E:
        i, j = e
        if e == (6, 7):
            continue
        a, b = map(f, v[i])
        c, d = map(f, v[j])
        if not (a * d - b * c):
            continue
        R[e] = (d - c, a - b, a * d - b * c)
    X = set(range(16)) - {0, 1, 8, 10}
    trips = [
        (a, b, c)
        for q in range(2)
        for a, b in cmb(sorted(x for x in X if x // 8 == q), 2)
        for c in sorted(x for x in X if x // 8 != q)
    ]
    trips.extend((a, a, b) for a in sorted(X) if a < 8 for b in sorted(X) if b >= 8)
    data = []
    W = {}

    @cache
    def index(u, v):
        if (u, v) not in W:
            W[u, v] = len(W)
        return W[u, v]

    for a, b, c in trips:
        s = (-1) ** (a >> 3)
        D = {}
        for e, (p, q, r) in R.items():
            i, j = (Y[k] for k in e)
            A, B, C = [p * H(x, i) + q * H(x, j) for x in (a, b, c)]
            x = sp.expand(B * (1 + t * s) + C * (1 - t * s) - 2 * r)
            y = A - B
            D[e] = index(pol(x), pol(y))
        data.append(D)
    L = list(W)
    cnt = Counter()

    @cache
    def mag(k, sgn):
        return fast(tuple(L[j] for j in k), sgn)

    for m in M:
        if any(e not in R and e != (6, 7) for e in m):
            continue
        assert (6, 7) in m
        cnt["pairs"] += 1
        for (a, b, c), D in zip(trips, data):
            sig = tuple(sorted({D[e] for e in m if e in D}))
            if mag(sig, (-1) ** (a >> 3)):
                cnt[f"extra{len({a, b, c})}"] += 1
    assert cnt == {"pairs": 3744}
    return {
        "viable": len(M),
        "extensions": cnt,
        "triples": len(trips) - 36,
        "additional_pairs": 36,
        "equation_types": len(W),
        "systems": mag.cache_info().currsize,
    }
