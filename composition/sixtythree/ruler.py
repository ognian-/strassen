"""LXIII. Ordered quartic readings and least early rational tangent."""

from fractions import Fraction as Q
from itertools import combinations, permutations
from math import prod

from ..sixtytwo.displacedphase import PRICE, T, assess, condition, language, old
from ._write import emit

I = tuple(range(4))
CASES = ((-2, -1, 1, 2), (-1, 0, 1, 2), (0, 1, 2, 3))


def reading(R, p=I):
    A = [x * (x - sum(R)) for x in R]
    return tuple(
        sum(
            Q(A[j] * x**k, prod(x - y for y in R if x != y))
            for j, x in zip(p, R, strict=True)
        )
        for k in range(3)
    )


def ray(v):
    a = next(x for x in v if x)
    return tuple(x / a for x in v)


def det(x, y, z):
    return sum(
        x[i] * (y[(i + 1) % 3] * z[(i + 2) % 3] - z[(i + 1) % 3] * y[(i + 2) % 3])
        for i in range(3)
    )


def pair(i, j):
    return tuple({i: j, j: i}.get(l, l) for l in I)


def sample(R):
    W = reading(R)
    vals = {p: reading(R, p) for p in permutations(I)}
    total = tuple(sum(vals[pair(*e)][i] for e in combinations(I, 2)) for i in range(3))
    assert total == tuple(2 * x for x in W)
    rank = []
    for j in (1, 2, 3):
        k, l = sorted(set(I) - {0, j})
        a, b = pair(0, j), pair(k, l)
        c = tuple(a[i] for i in b)
        X, Y, Z = vals[a], vals[b], vals[c]
        assert all(w + z == x + y for w, z, x, y in zip(W, Z, X, Y, strict=True))
        rank.append(str(det(W, X, Y)))
    return [
        R,
        list(map(str, vals[pair(0, 1)])),
        rank,
        len(set(vals.values())),
        len({ray(v) for v in vals.values()}),
    ]


def tangent():
    intervals = [list(map(Q, v["intervals"])) for v in old(62, "displacedphase")]
    U = min(t[3] for t in intervals)
    V0 = max(t[2] for t in intervals)
    assert condition(Q(0), V0) > 160526
    lower = 1 / (U - 1)
    out = []
    for k in range(1, 16):
        n = -(-k // (U - 1))
        w = 1 + Q(k, n)
        out.append([k, n, str(condition(Q(1), w))])
        assert (condition(Q(1), w) <= 140805) == (k == 15)
    data = []
    for d in old(61, "displacedphase"):
        U0 = {j: Q(u) for j, (u, s) in d["designs"]["localone"].items()}
        W = {j: Q(s) for j, (u, s) in d["designs"]["localone"].items()}
        W["b"] = w
        peak = max(
            condition(x, y)
            for j in W
            for x, y in combinations((Q(0), Q(1), U0[j], W[j]), 2)
        )
        assert peak < 140805
        quote = assess(language(d["chart"]), U0, W)[1][0]
        bill = d["reports"]["localone"][1][0][1]
        assert (quote[0] + 10**6) * PRICE < bill * T
        data.append([bill, str(peak), quote])
    return {"lower": str(lower), "fractions": out, "winner": str(w), "replays": data}


def run():
    drift = ((-6, -1, 1, 6), (-3, -2, 2, 3))
    for p in permutations(I):
        assert ray(reading(drift[0], p)) == ray(reading(drift[1], p))
    return {"orders": [sample(R) for R in CASES + drift], "height": tangent()}


if __name__ == "__main__":
    emit(run)
