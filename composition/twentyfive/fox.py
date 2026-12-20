"""Two independently marked Fox factors, real witnesses and cone exclusions."""

from itertools import combinations
from math import gcd
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter
from ..twentyfour import fox as f

x = f.prev.x
A = 10**15
D = 10**65


def mv(coef, w):
    return [sum(a * b for a, b in zip(coef, t)) for t in zip(*w)]


def points(p):
    return (
        [[1, a, b] for a in range(p) for b in range(p)]
        + [[0, 1, b] for b in range(p)]
        + [[0, 0, 1]]
    )


def modular(planes):
    data = []
    for p in (11, 13, 17, 19):
        for h in planes:
            assert f.rank(h, p) == 3
        data.append(p)
        for h in planes:
            for v in h:
                for r in f.image(v):
                    data.extend(a % p for a in r)
    with TemporaryDirectory(prefix="xxv-math-") as tmp:
        exe = f.f.build(tmp, "fox", Path(__file__).parent)
        lines = check_output(
            [exe], input=" ".join(map(str, data)), text=True
        ).splitlines()
    out = []
    drops = []
    for line in lines:
        p, i, j, a, b, r = map(int, line.split())
        if a < 0:
            assert b == (p * p + p + 1) ** 2 and r == len(drops)
            out.append(
                dict(
                    p=p,
                    pair=[i, j],
                    tested=b,
                    span=f.rank(planes[i] + planes[j], p),
                    drops=drops,
                )
            )
            drops = []
            continue
        u, w = [
            [v % p for v in mv(points(p)[s], planes[k])] for k, s in [(i, a), (j, b)]
        ]
        rank = 11 if f.rank([u, w], p) == 2 else 6
        m = f.image(u) + [[-z for z in v] for v in f.image(w)]
        piv, kernel = f.kernel(list(zip(*m)), p)
        assert len(piv) == r <= rank
        # A nonzero quadratic difference survives modulo commutation.
        rep = []
        for q in kernel:
            v, z = q[:6], q[6:]
            for t in range(3):
                V = [(d + t * c) % p for d, c in zip(v, w)]
                Z = [(d + t * c) % p for d, c in zip(z, u)]
                if any(V) and any(Z):
                    break
            assert any(V) and any(Z)
            diff = x.forms(u + V + w + Z, x.panel()[0])[0]
            assert all(x.dot(row, diff) % p == 0 for row in x.panel()[1])
            if any(d % p for d in diff):
                rep = V + Z
                break
        assert bool(rep) == (r < rank)
        drops.append([a, b, r, rank, rep])
    return out


def system(h, k):
    blocks = [[f.image(v) for v in plane] for plane in (h, k)]
    return [
        [
            (i + d, j + 3 + d, t * sg)
            for d, w, sg in [(0, blocks[0], 1), (9, blocks[1], -1)]
            for i, b in enumerate(w)
            for j, t in enumerate([z[r] for z in b])
            if t
        ]
        for r in range(13)
    ]


def value(e, u):
    F = []
    J = []
    for row in e:
        a = 0
        r = [0] * 18
        for i, j, k in row:
            a += u[i] * u[j] * k
            r[i] += u[j] * k
            r[j] += u[i] * k
        F.append(a)
        J.append(r)
    return F, J


def real(h, k, free, seed):
    e = system(h, k)
    u = [z * (D // 10**13) for z in seed]
    for _ in range(4):
        F, J = value(e, u)
        den, adj = x.eliminate(J, free)
        for j, r in zip(free, adj):
            u[j] -= (x.dot(r, F) + den // 2) // den
    F, J = value(e, u)
    den, adj = x.eliminate(J, free)
    assert [[x.dot(r, [row[j] for row in J]) for j in free] for r in adj] == [
        [int(i == j) * den for j in free] for i in free
    ]
    beta = max(abs(x.dot(a, F)) for a in adj)
    mass = [sum(abs(t) for i, j, t in row if i in free and j in free) for row in e]
    C = max(x.dot([abs(z) for z in row], mass) for row in adj)
    r = 2 + 2 * beta // den
    assert beta + C * r * r < den * r and 2 * C * r < den
    # Embed the box in the physical factor coordinates. A commutative
    # shift in the partners leaves the entire product difference unchanged.
    a, b = mv(u, h), mv(u[9:], k)
    v, z = [[A * t for t in row] for row in [u[3:9], u[12:]]]
    err = r * max(A, max(map(sum, zip(*h))), max(map(sum, zip(*k))))
    y = a + v + b + z
    vals, jac = x.forms(y, x.panel()[0])
    assert [x.dot(w, vals) for w in x.panel()[1]] == [A * s for s in F]
    gaps = [abs(t) - err * sum(map(abs, s)) - 4 * err**2 for t, s in zip(vals, jac)]
    j = gaps.index(max(gaps))
    assert gaps[j] > 0
    shift = 0

    def lower(t):
        return min(
            min(a + b) - err,
            min(d + t * c for d, c in zip(v + z, b + a)) - (1 + t) * err,
        )

    if min(a + b) > err:
        while lower(shift) <= 0:
            shift += 1
    return dict(
        seed=seed,
        free=free,
        centre=u,
        r=r,
        den=den,
        beta=beta,
        quadratic=C,
        index=j,
        gap=gaps[j],
        scale=D * A,
        err=err,
        shift=shift,
        lower=lower(shift),
    )


def extremes(h):
    c = list(zip(*h))
    v = []
    for i, j in combinations(range(6), 2):
        p, q = c[i], c[j]
        u = [p[a] * q[b] - p[b] * q[a] for a, b in [(1, 2), (2, 0), (0, 1)]]
        v0 = mv(u, h)
        assert any(v0)
        if max(v0) == 0:
            v0 = [-x for x in v0]
        if min(v0) < 0:
            continue
        v.append([x // gcd(*v0) for x in v0])
    return v


def minors(u, w):
    # The alternating maximal minors of the 12x13 product map share a
    # universal row relation. Divide by the omitted coefficient, then
    # take complementary pairs with signs fixed by their two positions.
    j = next(i for i, v in enumerate(u) if v)
    z = f.image(w)
    r = f.image(u) + z[:j] + z[j + 1 :]
    d = 1
    s = (-1) ** j
    piv = []
    for c in range(13):
        i = len(piv)
        h = next((k for k in range(i, 11) if r[k][c]), None)
        if h is None:
            continue
        piv.append(c)
        r[h], r[i] = r[i], r[h]
        if h != i:
            s = -s
        a = r[i]
        v = a[c]
        for k, b in enumerate(r):
            if k != i:
                r[k] = [(v * x - b[c] * y) // d for x, y in zip(b, a)]
        d = v
    assert len(piv) == 11
    a, b = [j for j in range(13) if j not in piv]
    s *= (-1) ** (a + b)
    y = [0] * 13
    z = [0] * 13
    y[a] = z[b] = d
    for i, c in enumerate(piv):
        y[c] = -r[i][a]
        z[c] = -r[i][b]
    den = d * u[j]
    return [
        s * (y[i] * z[k] - y[k] * z[i]) // den for i, k in combinations(range(13), 2)
    ]


def grid():
    return [(i, j, 5 - i - j) for i in range(6) for j in range(6 - i)]


def choose(v, a):
    return (v[0] ** a[0]) * (v[1] ** a[1]) * (v[2] ** a[2])


def inverse():
    t = [[choose(v, a) for a in grid()] for v in grid()]
    d, m = x.eliminate(t, list(range(21)))
    g = gcd(*[v for r in m for v in r])
    assert comb(m, t) == [[d * int(i == j) for j in range(21)] for i in range(21)]
    return [[v // g for v in r] for r in m]


def comb(M, S):
    return [[sum(a * b for a, b in zip(row, col)) for col in zip(*S)] for row in M]


def separate(h, k, w):
    # The supplied integral functional is external to this verification.
    # Prove its sign by exact interpolation in both homogeneous triples.
    a = inverse()
    vals = [[x.dot(w, minors(u, v)) for v in comb(grid(), k)] for u in comb(grid(), h)]
    c = comb(a, list(zip(*comb(a, vals))))
    lo = min(map(min, c))
    assert lo > 0
    return [w, lo, max(map(max, c))]


def cones(planes, data):
    rays = [extremes(h) for h in planes]
    out = []
    # Consecutive rays share a unique facet. Triangulate by a fan.
    loops = [[0, 1, 5, 4, 3, 2], [0, 1, 4, 3, 2], [0, 1, 2]]
    for j, t in enumerate(loops):
        assert sorted(t) == list(range(len(rays[j])))
        for i, k in zip(t, t[1:] + t[:1]):
            assert sum(a == b == 0 for a, b in zip(rays[j][i], rays[j][k])) == 1
    for j, t in enumerate(loops[:2]):
        for k in range(1, len(t) - 1):
            ids = [t[0], t[k], t[k + 1]]
            w = next(data)
            assert len(w) == 78
            out.append([j, ids, *separate([rays[j][a] for a in ids], rays[2], w)])
    return dict(rays=rays, cycles=loops, faces=out)


def run(times, inputs):
    result = f.run(times, inputs)
    planes = [v["plane"] for v in result["planes"]]
    data = iter(
        list(map(int, r.split()))
        for r in Path(__file__).with_name("fox_data.txt").read_text().splitlines()
    )
    t = perf_counter()
    result["real"] = []
    for i, j in combinations(range(3), 2):
        assert f.f.rank(planes[i] + planes[j]) == 6
        result["real"].append(
            [i, j, real(planes[i], planes[j], next(data), next(data))]
        )
    times["real"] = perf_counter() - t
    t = perf_counter()
    result["cones"] = cones(planes, data)
    assert next(data, None) is None
    times["cones"] = perf_counter() - t
    t = perf_counter()
    result["modular"] = modular(planes)
    times["finite_fields"] = perf_counter() - t
    t = perf_counter()
    result["tube"] = f.prev.paths()
    times["chains"] = perf_counter() - t
    return result
