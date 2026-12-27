"""Count connected, grouped, and completely separated lists on labelled blocks."""

from collections import Counter
from fractions import Fraction
from itertools import product
from math import factorial, prod

from ..fiftythree._pairing import gl, pack
from ..fortyseven.common import get
from ._editframes import ANCHORS, count, profiles, seven, sizes, unordered


def labels():
    full = [{pack(x) for x, w, n in seven(a)} for a in ANCHORS]
    edited = [t - {1 << i} for i, t in enumerate(full[:4])]
    return edited + full


def total(z):
    d, s = z[:4], z[4:]
    h = tuple(x + y for x, y in zip((*d, 0, 0), s, strict=True))
    orbits, g, p, l = count(d, h)
    n = 2 * sum(z) - sum(d)
    GL = gl(n) * prod(gl(x) for x in d)
    f, r = divmod(GL, prod(factorial(x) for x in z))
    assert not r
    return orbits, g, p, l, GL, f


def recurrence(bound):
    # Differentiate the exponential series by total number of pairs.
    rows = {(0,) * 10: (0, 0, 0, 1, 1, 1, 0)}
    sample = []
    for n in range(1, bound + 1):
        for z in profiles(n, 10):
            u, g, p, l, G, f = total(z)
            d = n * l
            for b in product(*(range(i + 1) for i in z)):
                if not any(b) or b == z:
                    continue
                a = tuple(i - j for i, j in zip(z, b, strict=True))
                A, B = rows[a], rows[b]
                cost, r = divmod(G, A[4] * B[4])
                assert not r
                d -= sum(a) * A[6] * B[3] * cost
            c, r = divmod(d, n)
            assert not r and (c == f == l if n == 1 else 0 < c <= l - f)
            rows[z] = u, g, p, l, G, f, c
            if (n <= 2 and z[0] == 1 and sum(z[4:])) or (
                n > 2
                and (
                    z[0] == n - 1
                    and z[4] == 1
                    or z[0] == 1
                    and z[1] == n - 2
                    and z[4] == 1
                )
            ):
                sample.append([list(z), u, g, p, l, f, c])
    del rows[(0,) * 10]
    return rows, sample


def weights(d):
    # Extra anchor contributions per fixed intact basis at slack one.
    d = tuple(d)
    L = labels()
    e = Counter()
    for i, m in enumerate(d):
        for s in L[i]:
            e[s] += m
    out = []
    for i, S in enumerate(L[4:]):
        z = prod((2 ** e[t] * (2 ** (e[t] + 1) - 1)) for t in S)
        w = Fraction(z, prod(e[t] + 1 for t in S))
        c = (2 ** d[i ^ 1] + 2 ** d[i ^ 2] - 1) if i < 4 else 1
        out.append((w, c))
        p = sum(e[t] for t in S)
        if i < 4:
            assert p == 3 * sum(d) + 3 * d[i]
        elif i == 4:
            assert p == 2 * sum(d) + 2 * (d[0] + d[3])
        else:
            assert p == 2 * sum(d) + 2 * (d[1] + d[2])
    return out


def check(d):
    g = gl(sum(d) + 2)
    a = prod(unordered(j) for j in sizes(d, (*d, 0, 0)).values())
    for i, (w, c) in enumerate(weights(d)):
        h = list(d) + [0, 0]
        h[i] += 1
        assert count(d, h) == (c, g * c, g, g * c * a * w)


def sample(d):
    s = weights(d)
    # Probability of a split grouping before and after weighting by lists.
    q = 10**12
    return [
        d,
        q * 6 // sum(c for w, c in s),
        q * sum(w for w, c in s) // sum(w * c for w, c in s),
    ]


def run(times, inputs):
    S = labels()
    pair = [[len(x & y) for y in S] for x in S]
    for i, r in enumerate(pair):
        for j, t in enumerate(r):
            assert t - 2 * (i == j) >= 2
    P, examples = recurrence(5)
    exact = get("intact", inputs)
    a = [t for z, t in P.items() if z[0] == 1 and sum(z) == 2 and sum(z[4:]) == 1]
    result = [sum(row[i] for row in a) for i in (0, 1, 2, 3, 5, 6)]
    assert result[:4] == exact["counts"] and result[5] == exact["connected"]
    for n in range(11):
        for d in profiles(n, 4):
            check(d)
    rows = []
    for i in (1, 2, 4, 8, 16, 32, 64):
        for d in (
            [2 * i, 0, 0, 0],
            [i, 0, 0, i],
            [i, i, 0, 0],
            [2 * i - 1, 1, 0, 0],
            [i] * 4,
        ):
            rows.append(sample(d))
    return {
        "intersections": pair,
        "profiles": len(P),
        "one_deletion": result,
        "examples": examples,
        "weights_through": 10,
        "split_trillionths": rows,
    }
