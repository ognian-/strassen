"""Independent finite tests for the five thin Gaussian cases.

For a signed array on the edges, the mass needed in a common baseline
is the negative of the sum of the coefficient minima. Each edge has total
coefficient zero. At an unknown relative translation we need only test
overlaps of the finite supports and one displacement giving disjoint sets.
"""

from collections import Counter
from fractions import Fraction
from itertools import product

O = (0, 0)
X = (1, 0)
Z = (0, 1)
XZ = (1, 1)
R = (-1, 1)


def edges(d, rho):
    return [(i, (i + rho + j) % d) for i in range(d) for j in [-1, 1]]


def put(a, b):
    return a[0] + b[0], a[1] + b[1]


def minus(a, b):
    return a[0] - b[0], a[1] - b[1]


def price(rows):
    assert all(not sum(r.values()) for r in rows)
    return -sum(min(r.get(k, 0) for r in rows) for k in set().union(*rows))


def span_price(a, b):
    # Trials are over arbitrary relative Laurent monomials, including
    # every displacement causing two active coefficients to coincide.
    u = set().union(*a)
    v = set().union(*b)
    offsets = {minus(x, y) for x, y in product(u, v)}
    assert (9, 9) not in offsets
    best = price(a) + price(b)
    for r in offsets:
        q = []
        for x, y in zip(a, b, strict=True):
            z = Counter(x)
            for k, h in y.items():
                z[put(r, k)] += h
            q.append(z)
        best = min(best, price(q))
    return best


def consistent(d, rho, active):
    # Delta, normalized by the proposed nonzero displacement, has
    # zero sum and is supported EXACTLY on active. Row reduce over Q.
    rows = [[1] * len(active) + [0]]
    r = min(rho, d - rho)
    for k in active:
        indices = {(k + j) % d for j in range(1 - r, r, 2)}
        rows.append([int(i in indices) for i in active] + [1])
    rows = [list(map(Fraction, x)) for x in rows]
    at = 0
    for j in range(len(active)):
        k = next((k for k in range(at, len(rows)) if rows[k][j]), None)
        if k is None:
            continue
        rows[k], rows[at] = rows[at], rows[k]
        v = rows[at] = [y / rows[at][j] for y in rows[at]]
        for k, a in enumerate(rows):
            if k != at and a[j]:
                rows[k] = [x - a[j] * y for x, y in zip(a, v, strict=True)]
        at += 1
    # An affine subspace over Q cannot be covered by finitely many
    # coordinate hyperplanes unless one contains it.
    if any(row[-1] for row in rows[at:]):
        return False
    return not any(not row[-1] and sum(map(bool, row[:-1])) == 1 for row in rows[:at])


def untranslated_point(case):
    # f_i=u_i-(Z/X)u_{-i}. The two exclusive lines at each of the
    # transverse sites contribute four singleton masses in total.
    p, q, r = [], [], []
    for i, j, h, k in case:
        t = i + j
        s = h + k
        p.append({-1: t, 0: -s - t, 1: s})
        q.append({-1: -h, 0: j + h, 1: -j})
        r.append({-1: -i, 0: i + k, 1: -k})
    return 4 + sum(map(price, (p, q, r)))


def middle_segment(case):
    # Untranslated segment, top middle. Both signs occur by
    # complementing the word, which shifts the baseline by a constant.
    a, b = [], []
    for i, j, h, k in case:
        a.append({O: i, X: -i, Z: j, XZ: -j})
        b.append({O: h, Z: -h, X: k, XZ: -k})
    return span_price(a, b)


def translated_point(case):
    # A translated point, shared vertex. Reindex its two contributing
    # corners as alpha,beta, with the repeated direction Z/X. The
    # normalization of the two monomials allows either orientation.
    a, b = [], []
    for i, j, h, k in case:
        # (1-X)(i-r h), (Z-1)(j-r k)
        p = Counter({O: i, X: -i})
        p[R] -= h
        p[put(X, R)] += h
        q = Counter({Z: j, O: -j})
        q[put(Z, R)] -= k
        q[R] += k
        a.append(p)
        b.append(q)
    return span_price(a, b)


def test_offset(d, rho):
    eq = edges(d, rho)
    assert {((-j) % d, (-i) % d) for i, j in eq} == set(eq)
    stat = Counter()
    for bits in product(range(2), repeat=d):
        h = [i for i, t in enumerate(bits) if t]
        if not h:
            continue
        assert not consistent(d, rho, h)
        stat["offset_supports"] += 1
        if len(h) == d:
            continue
        case = tuple(sorted({(bits[i], bits[j], bits[-i], bits[-j]) for i, j in eq}))
        stat["words"] += 1
        # Untranslated point, costs (1,3,3).
        c = untranslated_point(case)
        assert c >= 8
        stat[f"point_mass_{c}"] += 1
        # With one overlap, |k|=1 leaves precisely the primitive
        # repeated direction, since any two binomial axes are unimodular.
        m = translated_point(case)
        assert m >= 2
        stat[f"overlap_mass_{m}"] += 1
        # Segment with a horizontal shift in the vertical diagram.
        values = {k - i for i, _, _, k in case}
        assert values == {-1, 0, 1}
        # Segment with no vertical shift, the bottom sites must each
        # have range one. Test both bit orientations before excluding.
        if len({i + j for i, j, _, _ in case}) == 2:
            z = middle_segment(case)
            assert z >= 2
            stat[f"interior_mass_{z}"] += 1
    return {"period": d, "offset": rho, **stat}


def run():
    data = [test_offset(d, r) for d in [3, 5, 7] for r in range(d)]
    return {
        "cases": data,
        "words": sum(z["words"] for z in data),
        "supports": sum(z["offset_supports"] for z in data),
    }
