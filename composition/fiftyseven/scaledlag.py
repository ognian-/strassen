"""Three disjoint triangular returns, and the Niven boundary for scalar phase control."""

from collections import Counter
from itertools import permutations, product

from ..fiftyfive._motionmenus import faces
from ..fiftyfour._walkmenus import ids
from ..fortyseven.common import get
from ..liv_pilot.flows import cyclic, lags, point
from ..liv_pilot.punctures import (
    cells,
    conjugacy,
    necklace,
    ray_reader,
    reduce_word,
    spatial,
)

REQUIRES = ("allfaces",)


def circuits(sides):
    turns = (1, 3, 6)
    return [
        tuple(i for i in turns[j:] + turns[:j] for _ in range(h))
        for j, h in enumerate(sides)
    ]


def phase(c, d):
    """First negative sine at k*arccos(sqrt(c/d)), with the rational factors removed."""
    assert 0 < c < d
    u, v = 0, 1
    k = 1
    while v >= 0:
        u, v = v, 2 * (c if k % 2 == 0 else 1) * v - d * u
        k += 1
    return k, not u


def prices(n):
    assert n >= 6
    a = 4 * n - 18
    c, d = a * a + 9, (a + 6) ** 2 + 36
    B = (2 * a + 6) ** 2
    imaginary = phase(B, B + 9)
    tuned = phase(c, d)
    assert not imaginary[1] and tuned[1] == (n == 6)
    assert tuned[0] < imaginary[0]
    return [n, c, d, imaginary, tuned]


def disclose(sides):
    n = sum(sides)
    words = circuits(sides)
    assert len({a for w in words for a, b in spatial(w)}) == 3 * n - 2
    walks = [sum((words[i] for i in order), ()) for order in permutations(range(3))]
    oriented = [spatial(w) for w in walks]
    assert len({tuple(sorted(x)) for x in oriented}) == 1
    target = [necklace(x) for x in oriented]
    assert sorted(Counter(target).values()) == [3, 3]
    F = faces(n, oriented[0])
    assert sorted(f.bit_count() for f in F) == sorted(h * h for h in sides)
    sites = [next(ids(f)) for f in F]
    read = ray_reader(n, [p for p, *_ in cells(n)])
    raw = [read(x) for x in oriented]
    P = [cyclic(lags(tuple(point(i + 1) for i in w)))[1] for w in walks]
    a = 4 * n - 18
    assert P == [(a, 3), (a + 6, 6), (a + 6, 6), (a, 3), (a, 3), (a + 6, 6)]
    assert len(set(zip(P, target, strict=True))) == 2
    assert len({(w[0], x) for w, x in zip(walks, P, strict=True)}) == 6
    sales = []
    for switches in product((False, True), repeat=3):
        which = {u for u, b in zip(sites, switches, strict=True) if b}
        A = [reduce_word(x for x in z if abs(x) in which) for z in raw]
        B = [conjugacy(w) for w in A]
        assert len(set(A)) == [1, 1, 2, 6][len(which)]
        assert len(set(B)) == [1, 1, 1, 2][len(which)]
        sales.append([len(which), len(set(A)), len(set(B))])
    return {
        "sides": sides,
        "faces": sorted(f.bit_count() for f in F),
        "sites": sites,
        "cyclic": P,
        "receipts": sales,
    }


def run(times, inputs):
    controls = get("allfaces", inputs)
    free = [t["free"]["summary"][5] for t in controls]
    assert free == [0, 0, 0, 19710]
    sample = [(1, 1, 1), (2, 2, 2), (2, 3, 4), (3, 3, 3), (3, 5, 6), (4, 7, 5)]
    return {
        "no_singleton": free,
        "lifts": [disclose(sides) for sides in sample],
        "clock": [prices(n) for n in range(6, 129)],
    }
