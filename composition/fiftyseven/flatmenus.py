"""Reconstruct the omitted-direction geometry using informed prices alone."""

from itertools import combinations

from ._notices import RADII
from .contextdate import LINES, SETS, U, bits, costs, labels


def det(u, v, w):
    a, b, c = u
    d, e, f = v
    g, h, i = w
    return a * (e * i - f * h) + b * (f * g - d * i) + c * (d * h - e * g)


def bank(points):
    independent = {
        sum(triple)
        for triple in combinations(bits(U), 3)
        if det(*(points[i.bit_length() - 1] for i in triple))
    }
    assert independent
    # In these two geometries the columns are nonzero and pairwise
    # nonproportional. Test the latter by extension to an independent triple.
    assert all(any(p & t == p for t in independent) for p in SETS if p.bit_count() == 2)
    rank = {
        p: (
            p.bit_count()
            if p.bit_count() < 3
            else 2 + int(any(p & t == t for t in independent))
        )
        for p in SETS
    }
    flats = [f for f in SETS if all(rank[f | i] > rank[f] for i in bits(U ^ f))]
    return rank, flats


def recover(savings):
    return [c for c in SETS if all(savings[c] > savings[c ^ i] for i in bits(c))]


def experiment(points, rotation):
    rank, flats = bank(points)
    plain = {}
    for c in SETS:
        # Direct permissible omitted sets, with deletion test.
        ok = [
            t
            for t in SETS
            if t & ~c == 0
            and t.bit_count() == rank[t]
            and all(rank[t | j] > rank[t] for j in bits(U ^ c))
        ]
        inside = [f for f in flats if f & ~c == 0]
        if rotation:
            direct = costs(U ^ c)
        plain[c] = max(rank[t] for t in ok)
        for p in SETS:
            allowed = max((rank[t] for t in ok if not t & p), default=-1)
            assert allowed == max(rank[f] for f in inside if rank[f & ~p] == rank[f])
            if rotation:
                assert allowed == 9 - direct[p]
    assert recover(plain) == flats
    assert all(plain[f] == rank[f] for f in flats)
    assert all(rank[s] == min(plain[f] for f in flats if f & s == s) for s in SETS)
    return [[labels(f) for f in flats if rank[f] == j] for j in range(4)]


def uniform():
    # Use the three rows as colour classes. Take complements of
    # triples covering the pairs of unprotected sites.
    groups = [[1 << (3 * i + j) for j in range(3)] for i in range(3)]
    cut = []
    for i, a in enumerate(groups):
        b = groups[(i + 1) % 3]
        cut.extend(
            [
                a[0] | b[1] | b[2],
                a[1] | b[1] | b[2],
                a[2] | b[0] | b[2],
                a[0] | a[1] | b[0],
                a[0] | a[2] | b[1],
            ]
        )
    affine = (
        [sum(r) for r in groups]
        + list(RADII)
        + [
            sum(groups[j][(s * j + t) % 3] for j in range(3))
            for s in (1, 2)
            for t in range(3)
        ]
    )
    for pool in (cut, affine):
        assert len(pool) == len(set(pool))
        assert all(any(p & t == p for t in pool) for p in SETS if p.bit_count() == 2)
    assert all(any(not sum(g) & t for g in groups) for t in cut)
    return [list(map(labels, pool)) for pool in (affine, cut)]


def run(times, inputs):
    # The dual coordinates in the null law n_k+t_j*m. Nonzero
    # column factors can be discarded. Keep the zero sum and avoid repeated or zero values.
    rotation = [(a, b, t) for a, b in [(1, 0), (0, 1), (-1, -1)] for t in [3, -2, -1]]
    moment = [(1, t, t * t) for t in range(9)]
    one = experiment(rotation, True)
    two = experiment(moment, False)
    assert [len(r) for r in one] == [1, 9, 18, 1]
    assert [x for x in one[2] if len(x) == 3] == sorted(LINES)
    assert [len(r) for r in two] == [1, 9, 36, 1]
    return {"Pappus": one, "parabola": two, "sixth_reserves": uniform()}
