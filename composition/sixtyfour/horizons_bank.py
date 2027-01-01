"""Nonbinary cap order and the residual jitter after two calibrations."""

from itertools import combinations, product
from math import exp, pi, sin, sqrt

from ..sixtythree.horizons_bank import contact, pick
from ._write import emit

CAP = (
    (0, 0, 0),
    (0, 0, 1),
    (1, 0, 0),
    (0, 1, 0),
    (0, 1, 1),
    (1, 1, 0),
    (1, 2, 1),
    (1, 2, 2),
    (2, 2, 1),
)


def code(t):
    Y = sorted(
        sum(w, ()) + z
        for w in product(CAP, repeat=t // 3)
        for z in product(range(2), repeat=t % 3)
    )
    checks = [(0,) * t] + [tuple(int(i == j) for i in range(t)) for j in range(t)]
    guard = [
        tuple(int(i in (j, (j + 1) % t)) for i in range(t)) for j in range(-1, t - 1)
    ]
    guard[0] = tuple(int(i in (0, t - 1)) for i in range(t))
    assert set(guard + checks) <= set(Y)
    rest = [y for y in Y if y not in checks + guard]
    k = len(rest) + t
    use = rest[len(rest) % 2 :] + guard
    assert len(use) == k - k % 2
    old = [set() for _ in range(t + 1)]
    for j, y in enumerate(use):
        js = (
            [next(i for i, v in enumerate(y) if v)]
            if j != len(use) - 1
            else [t - 2, t - 1, t]
        )
        for i in js:
            old[i] = {
                a for a, x in enumerate(use[: j + 1]) if (x + ((1 - sum(x)) % 3,))[i]
            }
        assert j in set.union(*old)
    assert old == [
        {a for a, x in enumerate(use) if (x + ((1 - sum(x)) % 3,))[i]}
        for i in range(t + 1)
    ]
    return use


def small():
    t = 4
    Y = code(t)
    k = len(Y)
    n = k + t + 1
    from random import Random

    gen = Random(7)
    first = [(0, 1, 0, 1), *Y[:-4]]
    for _ in range(500):
        gen.shuffle(first)
        Q = first[1:] + Y[-4:]
        assert len(set(Q)) == 12
        P = [y + ((1 - sum(y)) % 3,) for y in Q]
        choose = gen.sample(range(n), 8)
        side = [int(i not in choose) for i in range(n)]
        rows = []
        for E, s in product(combinations(range(n), 2), range(2)):
            found = pick(E, s, P, side)
            if found is None:
                break
            keep, c0 = found
            rows.append(
                [
                    E,
                    s,
                    [j for j in range(k) if j not in keep],
                    [j - k for j in keep if j >= k],
                    c0,
                ]
            )
        else:
            return {"side": side, "Y": Q, "rows": rows}
    raise AssertionError("no split")


def roots(d, l):
    from scipy.special import gamma, gammaincc

    c = 8 * sin(pi * l / 5) ** 2
    p = 1 / (2 * d)
    _, _, k, (x, h), (y, u), _ = contact(d, l)

    def f(i, t):
        return p * gamma(p) * (c * t) ** (-p) * gammaincc(p, c * t * i)

    def g(i, t):
        return -p * (f(i, t) + i * exp(-c * t)) / t

    def a(i, t, j):
        return p * ((p + 1) * f(i, t) + i * (p + 1 + c * t) * exp(-c * t)) / (c * t)

    def b(i, t, j):
        return k * (1 / sqrt(t) - 1 / sqrt(j))

    D = [(1, 4 + y, 4, 1), (1, 5 - y, 5, -1), (0, 1 - y, 1, -1), (0, 5 + y, 5, 1)]

    def known(L):
        return (L(1, 1 - x, 1) - L(0, 4 + x, 4)) / (g(1, 1 - x) + g(0, 4 + x))

    def unknown(L):
        return -sum(s * L(i, t, j) / f(i, t) for i, t, j, s in D) / sum(
            g(i, t) / f(i, t) for i, t, j, s in D
        )

    return [d, l, [x, h, known(a), known(b)], [y, u, unknown(a), unknown(b)]]


def run():
    return {
        "small": small(),
        "caps": [[t, len(code(t)), 2**t - t - 2] for t in (4, 6, 8)],
        "heat": [roots(d, l) for d, l in product((2, 3), (1, 2))],
    }


if __name__ == "__main__":
    emit(run)
