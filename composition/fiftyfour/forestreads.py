"""Read the actual principal minors on shortest fixed binary panels."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import isqrt, prod

from ..fortyseven.common import get
from ..liv_pilot.forestprobe import determinant
from ._section import E, P, board


def vertices(v):
    return [i for i in range(6) if v >> i & 1]


def diagonal(v, d):
    return prod(d[i] for i in vertices(v))


def root(x):
    y = F(isqrt(x.numerator), isqrt(x.denominator))
    assert y * y == x
    return y


def table(panel, distance):
    pats, y = board(False)
    out = {}
    for i, p in enumerate(pats):
        b = sum((y[x] >> i & 1) << j for j, x in enumerate(panel))
        for t in range(-1, len(panel) if distance == 3 else 0):
            k = b if t < 0 else b ^ (1 << t)
            assert k not in out
            out[k] = p
    return out


def restore(index, panel, d, answer, errors):
    # Positive diagonal d of I+C. Ratios divide by the diagonal control.
    bits = sum((v < 1) << i for i, v in enumerate(answer))
    p = index[bits]
    active = sum(p)
    z = {}
    for e in E:
        if not any(k & e == e for k in p):
            continue
        obs = [
            t
            for k, t in zip(panel, answer)
            if k & active & e == e
            and not any((k & g).bit_count() >= 2 and g & e != e for g in p)
            and not any((k & g).bit_count() == 3 for g in p)
        ]
        if len(obs) < 2 * errors + 1:
            continue
        t = max(Counter(obs).items(), key=lambda x: x[1])[0]
        z[e] = root((1 - t) * diagonal(e, d))
    if p and p[0].bit_count() == 3 and len(z) == 2:
        assert not errors
        k = p[0]
        t = answer[panel.index(k)] * diagonal(k, d)
        e = next(x for x in E if k & x == x and x not in z)
        q = (k ^ e).bit_length() - 1
        b, c = z.values()
        a = diagonal(k, d) - t - sum(diagonal(k ^ j, d) * x * x for j, x in z.items())
        z[e] = (b * c + root((b * c) ** 2 + d[q] * a)) / d[q]
    # The pair joining the endpoints has smaller correlation than either edge.
    edges = set(z)
    if len(z) == 3:
        corr = {e: v * v / diagonal(e, [x - 1 for x in d]) for e, v in z.items()}
        forced = min(corr, key=corr.get)
        edges.remove(forced)
        assert prod(corr[x] for x in edges) == corr[forced]
    return z, edges


def example(edges, i):
    a = [1 if i == 0 else 1 + (j + i) % 4 for j in range(6)]
    z = {e: F(1, 2) if i == 0 else F(j + i, 4 + i) for j, e in enumerate(edges)}
    if len(edges) == 2 and edges[0] & edges[1]:
        z[edges[0] ^ edges[1]] = prod(z.values())
    return [1 + F(x * x) for x in a], {
        e: v * prod(a[j] for j in vertices(e)) for e, v in z.items()
    }


def reads(panel, d, z):
    out = []
    for k in panel:
        pts = vertices(k)
        M = [
            [d[i] if i == j else z.get((1 << i) | (1 << j), F(0)) for i in pts]
            for j in pts
        ]
        out.append(determinant(M) / diagonal(k, d))
    return out


def trials(P0, dist):
    words = table(P0, dist)
    check = Counter()
    for edges in ((), *((e,) for e in E), *combinations(E, 2)):
        for i in range(3):
            d, z = example(edges, i)
            true = reads(P0, d, z)
            for k in range(-1, len(P0) if dist == 3 else 0):
                for value in [F(1)] if k < 0 else [F(1), F(1, 4)]:
                    v = true.copy()
                    if k >= 0:
                        v[k] = value
                    actual, choice = restore(words, P0, d, v, dist // 2)
                    assert actual == z and choice == set(edges)
                    check[
                        len(z),
                        int(k >= 0),
                        int(k >= 0 and (true[k] < 1) != (value < 1)),
                    ] += 1
    return {
        "panel": P0,
        "distance": dist,
        "tests": sorted(check.items()),
        "total": sum(check.values()),
    }


def run(times, inputs):
    data = get("forestcover", inputs)["trials"]
    return {
        "partitions": len(P),
        "tests": [
            trials(r["orbits"][0]["panel"], r["distance"])
            for r in data
            if not r["exactly_two"]
        ],
    }
