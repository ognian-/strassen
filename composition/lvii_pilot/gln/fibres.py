"""The 24 parameters on the crossed cover, their 9 systems, and inversion of the base."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product

from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form

from . import descent as d
from .similitudes import AR, on_base
from .triality import RING, c, integral, mul, orbit

COLUMNS = (0, 1, 8)
Q = ((0, 1, 3, 2), (1, 7, 0, 2), 2)
PERM = {0: 0, 1: 1, 8: 9, 9: 8}


def conjugate(x):
    (a, b, e), j = x
    v = (((a + e) % 4, (-b - e) % 4, e), 0)
    for _ in range(j):
        v = on_base(v, ((1, 0, 1), 1))
    return v


def inversion():
    assert len({conjugate(x) for x in AR}) == 128
    A = (d.E, 0)
    for x in AR:
        assert on_base(conjugate(conjugate(x)), A) == on_base(A, x)
        for y in AR:
            assert conjugate(on_base(x, y)) == on_base(conjugate(x), conjugate(y))
    for g in d.G:
        assert d.comp(Q, d.coord(g)) == d.comp(d.coord(conjugate((g, 0))[0]), Q)
    corr = {}
    for i in d.LABELS:
        left = d.comp(d.odd((1, 0, 1), i), Q)
        arr = [x for x in range(16) if d.equal(left, d.comp(Q, d.odd(d.ONE, x)))]
        assert len(arr) == 1 and (arr[0] ^ PERM[i]) in (0, 3, 5, 6)
        corr[i] = arr[0]
    assert list(corr.values()) == [0, 1, 10, 11]
    return corr


def moves():
    cases = set(product(range(3), range(2), d.LABELS))

    def move(n, e, i, a, b, l):
        return ((a + (-1) ** b * n) % 3, e ^ b ^ l, PERM[i] if l else i)

    rows = []
    while cases:
        t = min(cases)
        v = {move(*t, a, b, l) for a, b, l in product(range(3), range(2), range(2))}
        assert v <= cases
        cases -= v
        rows.append(sorted(v))
    assert sorted(map(len, rows)) == [6, 6, 12]
    return rows


@lru_cache(None)
def weyl(v):
    assert len(v) == 4
    return min(
        tuple(sorted((4 * e + a * s) % 8 for a, s in zip(v, f, strict=True)))
        for f in product((-1, 1), repeat=4)
        if prod4(f) == 1
        for e in (0, 1)
    )


def prod4(f):
    return f[0] * f[1] * f[2] * f[3]


def coords(A):
    p, m, h = d.split(A)
    assert p % 2 == m % 2 == 0 and p > 0
    return (0,) * (p // 2) + (4,) * (m // 2) + (2,) * h


@lru_cache(None)
def fundamentals(v):
    def tr(x):
        return tuple(map(sum, zip(*(RING[(a + 2) % 8] for a in x))))

    a, b, w = map(tr, orbit(v))
    h = integral(mul(a, mul(b, w)))
    v2 = tr(tuple(2 * y for y in v))
    adj = (c(v) - integral(v2)) // 2
    return (*map(c, orbit(v)), adj, h)


def systems():
    rows = Counter()
    for g, j in AR:
        v = tuple(orbit(coords(d.image(g, j, i))) for i in d.LABELS)
        M = tuple(weyl(v[l][a]) for a, l in product(range(3), range(4)))
        assert all(M[r] == M[r + 1] for r in (2, 6, 10))
        assert all(
            weyl(orbit(coords(d.image(g, j, i, True)))[a]) == M[4 * a + l]
            for a, l in product(range(3), range(4))
            for i in [d.LABELS[l]]
        )
        z = tuple(M[4 * a + l] for a, l in product(range(3), range(3)))
        rows[z] += 1
    assert len(set(zip(*rows))) == 9
    return rows


def kind(row):
    if len(set(row)) == 1:
        return "constant"
    if all(row[k] == row[k // 3 * 3] for k in range(9)):
        return "diagram"
    assert all(row[k] == row[k % 3] for k in range(9))
    assert len(set(row)) == 2
    return "structure"


def separate(rows):
    assert len(set(zip(*rows))) == 9
    assert all(len(set(zip(*s))) < 9 for s in combinations(rows, 2))
    ans = Counter()
    for row, n in rows.items():
        ans[kind(row)] += n
    reps = [((0, 1, 1), (3, 3)), ((0, 0, 1), (0, 1)), ((1, 1, 1), (5, 7))]
    panel = []
    for g, z in reps:
        assert [d.quartic(z, x) for x in (1, 13)] == list(g[:2])
        t = d.tm((0, 1), d.tm(z, z))
        v = [orbit(coords(d.image(g, 2, i))) for i in COLUMNS]
        panel.append({"place": t, "c": [tuple(c(w) for w in h) for h in v]})
    assert (
        len(
            {
                tuple(r["c"][l][a:] + r["c"][l][:a] for r in panel)
                for a, l in product(range(3), range(3))
            }
        )
        == 9
    )
    assert sum(ans.values()) == 128
    return ans, panel


def smith(A):
    return [
        abs(int(x)) for x in smith_normal_form(Matrix(A), domain=ZZ).diagonal() if x
    ]


def order(rows):
    tables = [{(1, 1, 1)} for _ in range(2)]
    for v in rows:
        mode = kind(v)
        if mode == "constant":
            continue
        axis = int(mode == "structure")
        w = v[:3] if axis else v[::3]
        tables[axis].update(zip(*[fundamentals(t) for t in w]))
    D, A = tables
    assert all((x - y) % 4 == (x - z) % 4 == 0 for x, y, z in D)
    assert all((x - y) % 32 == (x - z) % 8 == 0 for x, y, z in A)
    assert smith(list(D)) == [1, 4, 4] and smith(list(A)) == [1, 8, 32]
    s = smith(
        [
            tuple(a * b for a, b in product(X, Y))
            for X, Y in product(sorted(D), sorted(A))
        ]
    )
    assert s == [1, 4, 4, 8, 32, 32, 32, 128, 128]
    return {"D": sorted(D), "A": sorted(A), "factors": s}


def marked():
    rows = []
    for k, i, j in product(range(3), d.LABELS, (0, 1)):
        z = d.image(d.E, 0, i, j)
        val = tuple(c(w) for w in orbit(coords(z)))
        assert val == (4, 8, 8)
        f = sum(d.marked(i, j))
        rows.append(4 * (10000 * k + f))
    assert len(set(rows)) == len(rows) == 24
    return rows


def run():
    T = systems()
    counts, panel = separate(T)
    return {
        "inversion": inversion(),
        "orbits": moves(),
        "one_place": counts,
        "patterns": len(T),
        "witnesses": panel,
        "spherical": order(T),
        "marked": marked(),
    }
