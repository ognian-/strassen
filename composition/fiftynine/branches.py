"""A change of denominator under exact polarization, with all original terms retained."""

from fractions import Fraction as F
from math import lcm

from ..fiftyeight.exterior import multiply, sub
from ..lix_pilot.tetrahedral import denominator, readouts
from ._installed import Modular, N, O, base, combine, large, price, target, twice


def replay(leaves, refs, d):
    terms = [multiply(*p) for p, b in leaves]
    for v, t in zip(twice(), target, strict=True):
        w = {i: d * x for i, x in t.items()}
        for i, k in enumerate(v):
            if k and i != 49:
                sub(w, base[i], k * (d // 2))
        if v[49]:
            for row, (_, b) in zip(terms, leaves, strict=True):
                x = d // 2 * b
                assert int(x) == x
                sub(w, row, v[49] * int(x))
            for j, b in refs.items():
                x = d // 2 * b
                assert int(x) == x
                sub(w, base[j], v[49] * int(x))
        assert not w
    return terms


def magnify(p, g):
    return ({i: g * v for i, v in p[0].items()}, p[1])


def mixed(p):
    for z in p:
        A = Modular()
        for i in range(4):
            A.add({j: z.get(4 * i + j, 0) for j in range(4)})
        if len(A.rows) < 2:
            return False
    return True


def tree(orders, scale):
    # At each node select a reference with a new independent exterior reading.
    H = Modular()
    H.include(large)
    refs = {}
    leaves = [(N[0], F(1))]
    chosen = []
    for j, m, n, s in orders:
        p, b = leaves[j]
        for k, r in enumerate(O):
            x = combine(p, r, m, s * m)
            y = combine(p, r, -n, -s * n)
            if mixed(x) and mixed(y) and H.add(multiply(*x)):
                break
        else:
            raise ValueError(orders)
        chosen.append(k)
        refs[k] = refs.get(k, 0) - s * b * m * n
        leaves[j : j + 1] = [(x, b * F(n, m + n)), (y, b * F(m, m + n))]
    scaled = [(magnify(x, c), b / c) for c, (x, b) in zip(scale, leaves, strict=True)]
    d = 2 * lcm(*(b.denominator for x, b in scaled))
    vals = replay(scaled, refs, d)
    terms = base[:49] + base[50:] + vals
    assert len(terms) == 77 + len(orders)
    assert denominator(readouts(terms, True)) == d
    return {
        "splits": orders,
        "reference": chosen,
        "scale": scale,
        "coefficients": [str(b) for x, b in scaled],
        "d": d,
        "prices": price(d),
    }


def run(times, inputs):
    result = []
    for k in (0, 1, 2, 3, 6, 10):
        result.append(tree([(0, 1, 1, 1)] * k, [1] * (k + 1)))
    for s in (1, -1):
        for j in (0, 1):
            t = [(0, 1, 2, s), (j, 1, 1, s)]
            for scale in ([1, 1, 1], [2, 1, 1], [1, 1, 2]):
                result.append(tree(t, scale))
    return result
