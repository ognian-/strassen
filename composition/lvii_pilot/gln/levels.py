"""Two local level tests on exactly the same 128-element arithmetic quotient."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations, product

from . import descent as d
from . import fibres as f
from . import unramified as u
from . import whittaker as w

I = (1, 2, 3, 4)
W = tuple(
    tuple(s * x for x, s in zip(a, b, strict=True))
    for a in permutations(I)
    for b in product((1, -1), repeat=4)
    if f.prod4(b) == 1
)


def signed(w, x):
    return tuple((i // abs(i)) * x[abs(i) - 1] for i in w)


def stabilizes(w, t):
    return tuple((a - b) % 8 for a, b in zip(signed(w, t), t, strict=True)) in (
        (0,) * 4,
        (4,) * 4,
    )


@lru_cache(None)
def level(t):
    A = {w for w in W if stabilizes(w, t)}
    roots = []
    for i, j in combinations(range(4), 2):
        for s in (-1, 1):
            if (t[i] - s * t[j]) % 8 == 0:
                v = list(I)
                v[i], v[j] = s * v[j], s * v[i]
                roots.append(tuple(v))
    out = [I]
    B = {I}
    for x in out:
        for a in roots:
            y = signed(a, x)
            if y not in B:
                B.add(y)
                out.append(y)
    assert B <= A and len(A) % len(B) == 0
    return (len(A), len(B), len(A) // len(B))


def table():
    values = {}
    counts = Counter()
    for g, j in f.AR:
        a = []
        for i in f.COLUMNS:
            v = f.coords(d.image(g, j, i))
            c = tuple(f.weyl(w) for w in f.orbit(v))
            for h in c:
                values["".join(map(str, h))] = level(h)
            assert len({level(w) for w in c}) == 1
            a.append(level(v)[2])
        counts[(j, *a)] += 1
    return values, sorted([*k, v] for k, v in counts.items())


def census():
    counts = Counter()
    ys = defaultdict(list)
    for v in u.F:
        ys[d.tp(v, 4)].append(v)
    # Places at 0 and infinity, and the place over ±D.
    A = d.tp((216 * 6 % 17, -216 * 7 % 17), 216)
    B = d.tp((4, 0), 72)
    assert A == B == (1, 0)
    counts["b0"] += 3
    # T in the rational subfield, and all nonzero square T in the quadratic field.
    for t in u.F:
        if t == u.ZERO or t in (u.D, (0, 16)):
            continue
        if d.tp(t, 144) != u.ONE:
            continue
        n = sum(y[1] != 0 or t[1] != 0 for y in ys[u.polynomial(t)])
        if t[1] == 0:
            assert n % 2 == 0
            counts["reflection"] += n // 2
        elif t[1] <= 8:
            counts["reflection"] += n
    # The nonsquare T have unique z modulo sign with T=D*z².
    visited = set()
    for z in u.F:
        t = d.tm(u.D, d.tm(z, z))
        if not (1 <= t[1] <= 8) or t == u.D or t in visited:
            continue
        visited.add(t)
        i, j = (d.quartic(z, v) for v in (1, 13))
        if (i + j) % 2:
            key = "diagram"
        elif i % 2:
            key = "b2"
        elif i == j:
            key = "b0" if i == 0 else "b1"
        else:
            key = "sign"
        n = len(ys[u.polynomial(t)])
        counts[key] += n
        typ = tuple(level(f.coords(d.image((i, j, 1), 2, c)))[2] for c in f.COLUMNS)
        if key == "sign":
            assert typ == (2, 2, 2)
    assert sum(counts.values()) == 128
    return dict(counts)


def sextic():
    # Coordinates in F_(17^3) + D F_(17^3), with D²=3.
    a, b = (12, 3, 0), (0, 0, 0)

    def const(x):
        return (x % 17, 0, 0), b

    def add(x, y, t=1):
        return tuple((i + t * j) % 17 for i, j in zip(x, y, strict=True))

    def diff(x, y):
        return add(x[0], y[0], -1), add(x[1], y[1], -1)

    def mul(x, y):
        p, q = x
        v, h = y
        return add(w.cmul(p, v), w.cmul(q, h), 3), add(w.cmul(p, h), w.cmul(q, v))

    def power(x, n):
        c = const(1)
        while n:
            if n & 1:
                c = mul(c, x)
            x = mul(x, x)
            n >>= 1
        return c

    m = 17**6 - 1
    z = (a, b)
    t = (b, w.cmul(a, a))
    assert power(t, 17**2) != t != power(t, 17**3)
    v = mul(t, t)
    g = mul(
        mul(const(3), v),
        mul(diff(v, const(3)), diff(diff(v, const(-3)), mul(const(7), t))),
    )
    assert power(g, m // 4) == const(1)
    for i in [1, 13]:
        assert power(
            mul(diff(z, const(i)), power(diff(z, const(-i)), m - 1)), m // 4
        ) == const(-1)
    return {"z": z, "T": t, "f": g}


def run():
    T, M = table()
    Q = census()
    assert u.polynomial((4, 0)) == (11, 0) and pow(11, 8, 17) == 16
    ys = {
        k: [level(tuple(i * int(z) % 8 for z in k))[2] for i in range(1, 5)] for k in T
    }
    assert Q == {
        "b0": 12,
        "reflection": 44,
        "diagram": 48,
        "b1": 0,
        "b2": 24,
        "sign": 0,
    }
    assert ys["0222"] == [1, 2, 1, 1] and ys["0022"] == [1, 4, 1, 1]
    return {
        "weyl": T,
        "columns": M,
        "degree_two": Q,
        "common_quartic": [4, 11],
        "powers": ys,
        "sextic": sextic(),
    }
