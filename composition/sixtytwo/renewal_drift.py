"""Dyadic control of an old arm, a renewed arm, or both, with an observed first bit."""

from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import ceil, floor

from ..sixty import drift as D
from ..sixtyone import renewal as L
from ._write import emit


def rounded(x, k):
    if k is None:
        return (x,)
    d = 2**k
    return tuple(sorted({Q(floor(x * d), d), Q(ceil(x * d), d)}))


def pair_score(x):
    return [str(v) for v in x]


@cache
def front(k):
    # Normalize both old and new samples to unit mass.
    grid = tuple(sorted({y for x in D.KNOTS for y in rounded(x, k)}))
    d = 60 * (2**k if k is not None else 1)
    acts = tuple((int(x * d), int(x * d)) for x in grid)
    return acts, d


@cache
def winner(ppm, k0, k1, n):
    # q at root. Prefix 0 uses p,p,q. Prefix 1 uses q,p.
    # Optimize rounding separately on the two prefixes.
    delta = Q(ppm, 10**6)
    d = 60 * 2 ** max(k0 or 0, k1 or 0)
    q = d // 2
    P = [tuple(int(t * d) for t in rounded(D.P, k)) for k in (k0, k1)]

    def score(s, config):
        p, r, u, v = config
        t = D.PLUS if s == 1 else D.MINUS

        def call(w, val):
            return D.reply(w, t, val, d)

        miss, hit = call(D.U, q)
        a, b = call(miss, p)
        c, e = call(hit, q)
        # 00 minus, 01 OR, 10 hit, 11 edited below.
        norm = (20 * d) ** 2
        fail = sum(call(call(b, r)[0], q)[0])
        base = (sum(a) * norm if s == -1 else 0) + (
            sum(b) * norm - fail if s == 1 else fail
        )
        base += sum(call(c, u)[int(s == 1)]) * 20 * d
        xor = sum(sum(call(w, q)[i ^ int(s == 1)]) for i, w in enumerate(call(e, v)))
        return Q(base, 5 * norm**2), Q(xor, 5 * norm**2), Q(sum(e), 5 * norm)

    @cache
    def renew(x, y):
        out = []
        for s in (1, -1):
            t = D.PLUS if s == 1 else D.MINUS
            a = D.reply(D.U, t, x * (1 - s * delta))[0]
            p = sum(D.reply(a, t, y * (1 - s * delta))[0]) / (5 * 20**2)
            out.append(1 - p if s == 1 else p)
        return out

    a, b = [rounded(t / (1 - delta), n) for t in (D.P, D.H)]
    offers = {}
    for config in product(P[0], P[0], P[1], P[1]):
        A, B = [score(s, config) for s in (1, -1)]
        x, y, u, v = [str(Q(t, d)) for t in config]
        offers[A[0] + A[1], B[0] + B[1]] = [x, y, u, "xor", v]
        for j, k in product(a, b):
            r, l = renew(j, k)
            offers[A[0] + r * A[2], B[0] + l * B[2]] = [
                x,
                y,
                u,
                "renew",
                str(j),
                str(k),
            ]
    hull = list(D.upper(offers))
    i = next(i for i, t in enumerate(hull) if t[0] < t[1])
    v, w = hull[i - 1 : i + 1]
    prior = D.prior(v, w)
    return (
        D.ev(prior, v) - L.V1,
        prior,
        D.mix(v, w),
        [(pair_score(t), offers[t]) for t in (v, w)],
    )


@cache
def suffix(ppm, n):
    _, d, acts = L.controls(Q(ppm, 10**6), n)
    return D.two(D.U, D.U, d, acts), 5 * (20 * d) ** 2


@cache
def ordinary(x, y, k):
    acts, d = front(k)
    return D.two(x, y, d, acts), (20 * d) ** 2


def obstruction(ppm, k0, k1, n, p):
    # One admissible actuator strategy for every deterministic response tree.
    acts, d = front(max(k0 or 0, k1 or 0))
    a = p.numerator
    b = p.denominator - a

    def after(x, y, k, both):
        f, den = suffix(ppm, n) if both else suffix(0, None)
        moves, scale = ordinary(x, y, k)
        old = max(a * u + b * v for u, v in moves)
        new = max(a * sum(x) * u + b * sum(y) * v for u, v in f)
        return max(Q(old, scale), Q(new, den))

    def second(x, y, k):
        gs, e = front(k)
        return max(
            sum(
                after(i, j, k, hit)
                for hit, (i, j) in enumerate(
                    zip(
                        D.reply(x, D.PLUS, t, e), D.reply(y, D.MINUS, t, e), strict=True
                    )
                )
            )
            for t, _ in gs
        ) / (20 * e)

    return (
        max(
            sum(
                second(i, j, k)
                for i, j, k in zip(
                    D.reply(D.U, D.PLUS, t, d),
                    D.reply(D.U, D.MINUS, t, d),
                    (k0, k1),
                    strict=True,
                )
            )
            for t, _ in acts
        )
        / (p.denominator * 5 * 20 * d)
        - L.V1
    )


def price(ppm, win, lose):
    margin, prior, weight, plans = winner(ppm, *win)
    assert margin > 0
    q = winner(ppm, *lose)[1]
    v = obstruction(ppm, *lose, q)
    assert v <= 0, (win, lose, v)
    return {
        "ppm": ppm,
        "precision": win,
        "low": lose,
        "win": str(margin),
        "prior": str(prior),
        "weight": str(weight),
        "plans": plans,
        "losing_price": str(q),
        "upper": str(v),
    }


def run():
    data = []
    for ppm, old, new, miss, hit in [(10, 16, 12, 16, 15), (31, 23, 19, 20, 20)]:
        data.extend(
            [
                price(ppm, (old, old, new), (old - 1, old - 1, None)),
                price(ppm, (None, miss, miss), (None, miss - 1, miss - 1)),
                price(ppm, (hit, None, hit), (hit - 1, None, hit - 1)),
            ]
        )
    return data


if __name__ == "__main__":
    emit(run)
